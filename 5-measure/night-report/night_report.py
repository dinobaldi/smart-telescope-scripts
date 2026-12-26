#!/usr/bin/env python3
"""
night_report.py - the medical chart of a night, frame by frame

Number of stars, shape, focus and sky brightness against time, in one picture.
At a glance you see when the clouds came, whether the focus drifted as the tube
cooled, whether the mount trails when the object is high.

    python night_report.py frames --out report.png

It also writes report.csv, to do your own charts.

Author: Dino Baldi - MIT license
"""
import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import get_number, list_frames, load_frame, start_time
from common.stars import remove_hot_pixels, summarise


def examine(job):
    path, bayer = job
    cv2.setNumThreads(1)
    try:
        frame = load_frame(path, bayer)
        time = start_time(frame.header, path)
        if time is None:
            return None
        stars, elongation, radius = summarise(remove_hot_pixels(frame.rgb)[..., 1])
        return dict(file=os.path.basename(path), time=time, stars=stars,
                    # with no stars, shape and focus do not exist: leave a hole in the chart
                    elongation=elongation if stars > 5 else np.nan, radius=radius if stars > 5 else np.nan,
                    sky=frame.background, altitude=get_number(frame.header, "CENTALT", "OBJCTALT", default=np.nan),
                    temperature=get_number(frame.header, "CCD-TEMP", default=np.nan))
    except (OSError, ValueError, StopIteration) as e:
        print(f"{os.path.basename(path)}: {e}", file=sys.stderr)
        return None


def running_median(values, width=9):
    """The trend without the jumps of the single frames."""
    padded = np.pad(np.asarray(values, float), width // 2, mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(padded, width)
    good = np.isfinite(windows).any(1)
    result = np.full(len(windows), np.nan)
    result[good] = np.nanmedian(windows[good], axis=1)
    return result


def draw(rows, out, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as dates
    import matplotlib.pyplot as plt
    panels = [("stars", "stars", None), ("elongation", "elongation\n(1 = round)", 1.8),
              ("radius", "star radius\n(pixels)", None), ("sky", "sky\n(ADU)", None),
              ("altitude", "altitude\n(degrees)", None), ("temperature", "sensor\n(°C)", None)]
    panels = [p for p in panels if np.isfinite([r[p[0]] for r in rows]).any()]
    times = [r["time"] for r in rows]
    fig, axes = plt.subplots(len(panels), 1, figsize=(10, 1.55 * len(panels) + 0.8), sharex=True, squeeze=False)
    for ax, (key, label, limit) in zip(axes[:, 0], panels):
        values = np.array([r[key] for r in rows], float)
        ax.plot(times, values, ".", ms=3, color="#8fb8de")
        ax.plot(times, running_median(values), color="#1f5f99", lw=1.6)
        if limit:
            ax.axhline(limit, color="#d9542b", lw=1, ls="--")
            top = np.nanpercentile(values, 98)
            ax.set_ylim(0.95, max(2.2, top))
        ax.set_ylabel(label, fontsize=9)
        ax.grid(alpha=0.25)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[-1, 0].xaxis.set_major_formatter(dates.DateFormatter("%H:%M"))
    axes[-1, 0].set_xlabel("time (UTC)")
    axes[0, 0].set_title(title, loc="left", fontsize=12)
    fig.savefig(out, dpi=130, bbox_inches="tight")


def main():
    parser = argparse.ArgumentParser(description="Charts of the quality of the frames during the night.")
    parser.add_argument("frames")
    parser.add_argument("--out", default="report.png")
    parser.add_argument("--title", default="")
    parser.add_argument("--every", type=int, default=1, help="use one frame out of N")
    parser.add_argument("--bayer", help="colour mosaic, if missing or wrong in the files")
    parser.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = parser.parse_args()
    paths = list_frames(args.frames)[::args.every]
    with ProcessPoolExecutor(args.jobs) as pool:
        rows = [r for r in pool.map(examine, [(p, args.bayer) for p in paths], chunksize=8) if r]
    if len(rows) < 2:
        sys.exit("Not enough frames with a date.")
    rows.sort(key=lambda r: r["time"])
    draw(rows, args.out, args.title or f"{len(rows)} frames, {rows[0]['time']:%Y-%m-%d}")
    table = os.path.splitext(args.out)[0] + ".csv"
    with open(table, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    good = [r for r in rows if r["stars"] >= 15 and r["elongation"] <= 1.8]
    print(f"{len(rows)} frames, {len(good)} good ({len(good) / len(rows):.0%}). Charts in {args.out}, numbers in {table}")


if __name__ == "__main__":
    main()
