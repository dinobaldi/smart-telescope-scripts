#!/usr/bin/env python3
"""
prepare_night.py - throw away the bad frames and clean the good ones

Before stacking, two things make the biggest difference:

  1. leaving out trailed, cloudy and out-of-focus frames;
  2. removing the fixed defects of the sensor (hot pixels, faint stripes).

For the second one you need darks. Forgot them? It happens to me too. With at
least 60 light frames the script can work out the pattern of the sensor from the
frames themselves (see fixed_pattern below).

    python prepare_night.py frames --dark darks --out clean
    python prepare_night.py frames --out clean
    python prepare_night.py frames --report-only

Warning: the frames saved by the Seestar app are ALREADY dark-subtracted by the
telescope. For those use --no-calibration, and you only get the selection.
Your original frames are only read. The report goes in report.csv.

Author: Dino Baldi - MIT license
"""
import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from astropy.io import fits

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import exposure, list_frames, load_frame
from common.stars import mad, remove_hot_pixels, summarise


def raw_pixels(path):
    with fits.open(path, memmap=False) as f:
        return f[0].data.astype(np.float32)


def examine(job):
    """Measure one frame. It runs in a separate process, one for each core."""
    path, bayer = job
    cv2.setNumThreads(1)                # the parallelism is already in the processes
    try:
        frame = load_frame(path, bayer)
        stars, elongation, radius = summarise(remove_hot_pixels(frame.rgb)[..., 1])
        return dict(path=path, stars=stars, elongation=elongation, radius=radius, sky=frame.background,
                    exposure=exposure(frame.header), object=str(frame.header.get("OBJECT", "")),
                    kind=str(frame.header.get("IMAGETYP", "LIGHT")).upper())
    except Exception as e:
        return dict(path=path, error=str(e))


def judge(rows, args):
    """Write the verdict in every row.

    Elongation and number of stars have absolute limits. The size of the stars
    does not: it depends on the telescope and on the seeing. So a frame is out
    of focus when it is much worse than the typical frame of the SAME night.
    """
    good = [r["radius"] for r in rows if "error" not in r and r["stars"] >= args.min_stars]
    limit = args.max_radius or (1.6 * float(np.median(good)) if good else 99)
    for r in rows:
        if "error" in r:
            r["verdict"] = "unreadable"
        elif "LIGHT" not in r["kind"]:
            r["verdict"] = "not a light"
        elif args.object and args.object.replace(" ", "").upper() not in r["object"].replace(" ", "").upper():
            r["verdict"] = "other object"
        elif r["stars"] < args.min_stars:
            r["verdict"] = "few stars"
        elif r["elongation"] > args.max_elongation:
            r["verdict"] = "trailed"
        elif r["radius"] > limit:
            r["verdict"] = "out of focus"
        else:
            r["verdict"] = "good"
    return limit


def master_dark(folder, seconds):
    """Average of the darks with the same exposure of the lights."""
    paths = [p for p in list_frames(folder) if abs(exposure(fits.getheader(p)) - seconds) < 0.1]
    if len(paths) < 8:
        # with too few darks we would add more noise than we remove
        print(f"Only {len(paths)} darks of {seconds:g} s: at least 8 are needed, I do not use them.")
        return None
    # Average without the extremes: like a median it ignores a cosmic ray, but
    # it keeps the decimals. The defects are often smaller than one step of the
    # converter (16 ADU on a 12 bit sensor), and the median would lose them.
    cube = np.sort(np.stack([raw_pixels(p) for p in paths]), axis=0)
    cut = max(1, len(paths) // 10)
    dark = cube[cut:-cut].mean(axis=0)
    return dark - np.median(dark)       # keep only the defects, not the black level


def fixed_pattern(paths, how_many=240):
    """The defects of the sensor, worked out from the light frames.

    The trick: do NOT align the frames. The mount is never perfect and the sky
    drifts a little, while a hot pixel stays exactly where it is. In the median
    of many unaligned frames the stars disappear and the defects remain. What is
    left of the nebula and of the sky is smooth, and goes away by subtracting a
    blurred copy. Each colour of the Bayer mosaic is treated separately.
    """
    if len(paths) < 60:
        print(f"Only {len(paths)} good frames: not enough to work out the sensor pattern (60 needed).")
        return None
    sample = paths[::max(1, len(paths) // how_many)][:how_many]
    # Two million pixels times 240 frames is a lot of memory: work by strips
    height, width = raw_pixels(sample[0]).shape
    levels = [None] * len(sample)
    median = np.empty((height, width), np.float32)
    data = np.lib.format.open_memmap(_scratch_file(), mode="w+", dtype=np.float32,
                                     shape=(len(sample), height, width))
    try:
        for i, p in enumerate(sample):
            image = raw_pixels(p)
            levels[i] = np.median(image)
            data[i] = image - levels[i]
        for y in range(0, height, 128):
            median[y:y + 128] = np.median(np.asarray(data[:, y:y + 128]), axis=0)
    finally:
        name = data.filename
        del data
        os.remove(name)
    pattern = np.empty_like(median)
    for y in (0, 1):
        for x in (0, 1):
            plane = median[y::2, x::2].copy()
            pattern[y::2, x::2] = plane - cv2.GaussianBlur(cv2.medianBlur(plane, 5), (0, 0), 6)
    return pattern


def _scratch_file():
    import tempfile
    handle, name = tempfile.mkstemp(suffix=".npy")
    os.close(handle)
    return name


def write_clean(job):
    """Subtract the pattern and save, keeping the header and the 16 bits."""
    path, target, pattern_file = job
    pattern = np.load(pattern_file, mmap_mode="r")
    with fits.open(path, memmap=False) as f:
        header, data = f[0].header, f[0].data.astype(np.float32)
    clean = np.clip(np.rint(data - pattern), 0, 65535).astype(np.uint16)
    header.add_history("sensor pattern subtracted by prepare_night.py")
    fits.PrimaryHDU(clean, header).writeto(target + ".tmp", overwrite=True, output_verify="silentfix")
    os.replace(target + ".tmp", target)


def main():
    parser = argparse.ArgumentParser(description="Select the good frames and remove the defects of the sensor.")
    parser.add_argument("frames", help="folder with the light frames")
    parser.add_argument("--dark", help="folder with the darks (same exposure)")
    parser.add_argument("--out", help="folder for the good frames")
    parser.add_argument("--object", help="use only the frames of this object")
    parser.add_argument("--no-calibration", action="store_true",
                        help="only select: for frames already calibrated by the telescope")
    parser.add_argument("--report-only", action="store_true", help="only write the report")
    parser.add_argument("--min-stars", type=int, default=15)
    parser.add_argument("--max-elongation", type=float, default=1.8)
    parser.add_argument("--max-radius", type=float, help="default: 1.6 times the median of the night")
    parser.add_argument("--bayer", help="colour mosaic, if missing or wrong in the files")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2),
                        help="parallel processes (default: all the cores but two)")
    args = parser.parse_args()
    if not args.out and not args.report_only:
        parser.error("give me --out, or --report-only")
    if args.out and os.path.abspath(args.out) == os.path.abspath(args.frames):
        parser.error("--out must be a different folder: I never overwrite the originals")

    paths = list_frames(args.frames)
    if not paths:
        sys.exit("No FITS frames in that folder.")
    with ProcessPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(examine, [(p, args.bayer) for p in paths], chunksize=8))
    limit = judge(rows, args)
    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"{len(rows)} files: " + ", ".join(f"{n} {v}" for v, n in sorted(counts.items(), key=lambda x: -x[1])))
    print(f"(a frame was 'out of focus' above a radius of {limit:.2f} px)")

    report = os.path.join(args.out or ".", "report.csv")
    os.makedirs(os.path.dirname(os.path.abspath(report)), exist_ok=True)
    with open(report, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "verdict", "stars", "elongation", "radius", "sky"])
        for r in rows:
            writer.writerow([os.path.basename(r["path"]), r["verdict"], r.get("stars", ""),
                             *(f"{r[k]:.2f}" if k in r else "" for k in ("elongation", "radius", "sky"))])
    if args.report_only:
        return

    good = [r for r in rows if r["verdict"] == "good"]
    if not good:
        sys.exit("No good frames: look at report.csv to understand why.")
    seconds = float(np.median([r["exposure"] for r in good]))
    pattern = None
    if not args.no_calibration:
        if args.dark:
            pattern = master_dark(args.dark, seconds)
        if pattern is None:
            pattern = fixed_pattern([r["path"] for r in good])
    if pattern is None:
        pattern = np.zeros(raw_pixels(good[0]["path"]).shape, np.float32)
        print("Frames selected but not calibrated.")
    else:
        print(f"Sensor pattern: {int((pattern > 500).sum())} hot pixels, fixed noise {mad(pattern):.1f} ADU")

    pattern_file = _scratch_file()
    np.save(pattern_file, pattern.astype(np.float32))       # shared by all the processes
    try:
        jobs = [(r["path"], os.path.join(args.out, os.path.basename(r["path"])), pattern_file) for r in good]
        with ProcessPoolExecutor(args.jobs) as pool:
            for _ in pool.map(write_clean, jobs, chunksize=4):
                pass
    finally:
        os.remove(pattern_file)
    print(f"{len(good)} clean frames in {args.out}")


if __name__ == "__main__":
    main()
