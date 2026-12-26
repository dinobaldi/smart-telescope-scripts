#!/usr/bin/env python3
"""
allsky_timelapse.py - a clean timelapse from an all-sky camera

Automatic exposure makes mistakes: a white frame at dawn, a pink one at dusk, a
sudden jump of brightness. In a video they become annoying flashes. The script
looks at all the frames, throws away the wrong ones and builds the film. It can
also hide everything outside a circle: roofs, trees, and the neighbours.

    python allsky_timelapse.py images/20261222/night --out night.mp4
    python allsky_timelapse.py images --out night.mp4 --circle 1036 778 400
    python allsky_timelapse.py images --check-only

It needs ffmpeg. The original frames are only read.

Author: Dino Baldi - MIT license
"""
import argparse
import collections
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

ENDINGS = (".jpg", ".jpeg", ".png")


def measure(job):
    """Brightness and colour of the sky inside the circle; None if unreadable."""
    path, circle = job
    image = cv2.imread(path)
    if image is None:
        return None
    height, width = image.shape[:2]
    x, y, r = circle or (width / 2, height / 2, min(width, height) / 2)
    # One pixel out of eight is enough. I SKIP pixels instead of shrinking the
    # picture: an average would mix the saturated colours and hide the defect.
    small = image[::8, ::8].astype(int)
    yy, xx = np.mgrid[:small.shape[0], :small.shape[1]] * 8
    inside = np.hypot(xx - x, yy - y) < 0.9 * r
    sky = small[inside]
    low, high = sky.min(1), sky.max(1)
    # one channel at zero (or at full scale) and the others not: crazy colours
    broken = ((low <= 3) & (high >= 60)) | ((high >= 253) & (low < 190))
    red_green = small[..., 2] - small[..., 1]
    patchy = np.abs(np.diff(red_green, axis=1))[inside[:, 1:]].mean()
    red = np.log(sky[:, 2].mean() + 5)
    return dict(mean=float(sky.mean()), broken=float(broken.mean()), patchy=float(patchy),
                # logarithms: a doubling counts the same in a dark and in a bright scene
                look=(float(np.log(sky.mean() + 5)), float(np.log(sky[:, 1].mean() + 5) - red),
                      float(np.log(sky[:, 0].mean() + 5) - red)))


def choose(measures, jump):
    """Reason for discarding each frame ("" = good)."""
    verdict = ["unreadable" if m is None else "burnt" if m["mean"] > 235 else
               "wrong colours" if m["broken"] > 0.10 else "colour noise" if m["patchy"] > 9 else ""
               for m in measures]
    look = np.array([m["look"] if m else (np.nan,) * 3 for m in measures])
    for _ in range(4):      # removing one frame changes the neighbours of the others
        good, bad = [i for i, v in enumerate(verdict) if not v], []
        for k, i in enumerate(good):
            # It must be different from those BEFORE and from those AFTER. A
            # change of light that stays (someone switches off a lamp, a cloud
            # arrives) is not an error and must remain in the film.
            gaps = [np.abs(look[i] - np.median(look[near], axis=0))
                    for near in (good[max(0, k - 5):k], good[k + 1:k + 6]) if len(near) >= 3]
            if gaps and (np.min(gaps, axis=0) > jump).any():
                bad.append(i)
        if not bad:
            break
        for i in bad:
            verdict[i] = "sudden jump"
    return verdict


def make_mask(path, width, height, circle):
    """A black picture with a transparent, softly blurred hole."""
    x, y, r = circle
    hole = np.zeros((height, width), np.uint8)
    cv2.circle(hole, (round(x), round(y)), round(r), 255, -1, cv2.LINE_AA)
    mask = np.zeros((height, width, 4), np.uint8)
    mask[..., 3] = 255 - cv2.GaussianBlur(hole, (0, 0), 4)
    cv2.imwrite(path, mask)


def even(value):
    """Video formats want even sizes."""
    return int(value) // 2 * 2


def make_film(paths, out, args):
    ffmpeg = args.ffmpeg or shutil.which("ffmpeg")
    if not ffmpeg:
        try:                    # this small package brings its own ffmpeg
            import imageio_ffmpeg
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            sys.exit("ffmpeg is missing: install it, or run: pip install imageio-ffmpeg")
    height, width = cv2.imread(paths[0]).shape[:2]
    # deflicker evens out the small oscillations of the automatic exposure
    steps = "deflicker=size=9:mode=am"
    with tempfile.TemporaryDirectory() as work:
        listing = os.path.join(work, "frames.txt")
        with open(listing, "w", encoding="utf-8") as f:
            f.write("ffconcat version 1.0\n")
            for p in paths:     # in this format an apostrophe is written '\''
                name = os.path.abspath(p).replace("\\", "/").replace("'", "'\\''")
                f.write(f"file '{name}'\nduration {1 / args.fps:.5f}\n")
        inputs = ["-f", "concat", "-safe", "0", "-i", listing]
        if args.circle:
            x, y, r = args.circle
            mask = os.path.join(work, "mask.png")
            make_mask(mask, width, height, args.circle)
            inputs += ["-i", mask]
            left, top = max(0, x - r), max(0, y - r)
            side_x, side_y = even(min(width - left, 2 * r)), even(min(height - top, 2 * r))
            steps = (f"[0:v]scale={width}:{height},{steps}[a];[a][1:v]overlay,"
                     f"crop={side_x}:{side_y}:{int(left)}:{int(top)},format=yuv420p")
        else:
            steps = f"[0:v]scale={even(width)}:{even(height)},{steps},format=yuv420p"
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", steps,
                        "-r", str(args.fps), "-c:v", "libx264", "-crf", "21", "-movflags", "+faststart",
                        "-an", out], check=True)


def main():
    parser = argparse.ArgumentParser(description="Timelapse of an all-sky camera without the wrong frames.")
    parser.add_argument("folder", help="pictures whose alphabetical order is the time order")
    parser.add_argument("--out", default="timelapse.mp4")
    parser.add_argument("--circle", type=float, nargs=3, metavar=("X", "Y", "RADIUS"),
                        help="show only the sky inside this circle (pixels)")
    parser.add_argument("--fps", type=int, default=25)
    parser.add_argument("--jump", type=float, default=0.22, help="largest jump allowed between frames (default 0.22)")
    parser.add_argument("--check-only", action="store_true", help="only list the frames that would be discarded")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--ffmpeg", help="path of ffmpeg")
    args = parser.parse_args()
    paths = sorted(os.path.join(base, n) for base, _, names in os.walk(args.folder)
                   for n in names if n.lower().endswith(ENDINGS) and not n.startswith("."))
    if len(paths) < 10:
        sys.exit("At least 10 pictures are needed.")
    with ProcessPoolExecutor(args.jobs) as pool:
        measures = list(pool.map(measure, [(p, args.circle) for p in paths], chunksize=8))
    verdict = choose(measures, args.jump)
    good = [p for p, v in zip(paths, verdict) if not v]
    counts = collections.Counter(v for v in verdict if v)
    print(f"{len(paths)} pictures, {len(good)} good" + "".join(f", {n} {v}" for v, n in counts.most_common()))
    if args.check_only:
        for p, v in zip(paths, verdict):
            if v:
                print(f"  {os.path.relpath(p, args.folder)}: {v}")
        return
    if len(good) < 10:
        sys.exit("Too few good pictures for a film.")
    make_film(good, args.out, args)
    print(f"{args.out}: {len(good) / args.fps:.0f} seconds")


if __name__ == "__main__":
    main()
