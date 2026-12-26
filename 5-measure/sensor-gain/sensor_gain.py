#!/usr/bin/env python3
"""
sensor_gain.py - how many electrons is one unit of my camera?

The numbers in a frame (ADU) are not photons. To know how many electrons one
unit is worth, professionals use the "photon transfer curve": light arrives in
grains, so the more light there is, the more it flickers, with a very precise
law (noise squared = signal). Measuring how the noise grows with the signal
gives the gain, without opening the telescope.

You only need ordinary frames with different sky levels: dusk, Moon, a rising
nebula, different exposures (with the SAME gain setting).

    python sensor_gain.py frames --dark darks
    python sensor_gain.py dusk frames moon --plot curve.png

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

import numpy as np
from astropy.io import fits

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import exposure, list_frames
from common.stars import mad


def centre(path):
    """One pixel out of four (so, one single colour) in the centre of the field."""
    data = fits.getdata(path).astype(np.float32)
    if data.ndim != 2:
        raise ValueError("I need raw frames, not finished pictures")
    data = data[::2, ::2]
    h, w = data.shape
    return data[h // 4:3 * h // 4, w // 4:3 * w // 4]


def noise_squared(first, second):
    """Variance of ONE frame, from the difference of two consecutive ones.

    Nebulae, gradients and hot pixels are the same in both: subtracting them
    leaves only the random part. The difference contains the noise of two
    frames, hence the division by 2.

    The stars that moved a little are cut off at 4 sigma. Here mad() alone would
    not be enough: the values of a 12 bit camera jump in steps of 16, a median
    can only land on a step, and the curve becomes a staircase. I saw it in the
    first plot. The standard deviation of what is left has no steps.
    """
    difference = first - second
    difference = difference - difference.mean()
    limit = 4 * max(mad(difference), 1)
    for _ in range(5):
        kept = difference[np.abs(difference - np.median(difference)) < limit]
        limit = 4 * kept.std()
    return float(kept.var()) / 2


def collect(paths, count):
    """(signal, variance) for pairs of consecutive frames."""
    pairs = [(a, b) for a, b in zip(paths, paths[1:])
             if abs(exposure(fits.getheader(a)) - exposure(fits.getheader(b))) < 0.01]
    points = []
    for a, b in pairs[::max(1, len(pairs) // count)][:count]:
        first, second = centre(a), centre(b)
        if first.shape == second.shape and abs(np.median(first) - np.median(second)) < 0.05 * np.median(first):
            points.append(((np.median(first) + np.median(second)) / 2, noise_squared(first, second)))
    return np.array(points)


def fit_line(points):
    """Straight line that ignores the points out of place (clouds, planes)."""
    x, y = points.T
    use = np.ones(len(x), bool)
    for _ in range(6):
        slope, start = np.polyfit(x[use], y[use], 1)
        error = y - (slope * x + start)
        use = np.abs(error) < 3 * max(mad(error[use]), 1e-9)
    return slope, start, use


def main():
    parser = argparse.ArgumentParser(description="Measure the gain of a camera from ordinary frames.")
    parser.add_argument("frames", nargs="+", help="folders with raw frames, all with the same gain setting")
    parser.add_argument("--dark", help="folder with darks: they add the black level and the readout noise")
    parser.add_argument("--pairs", type=int, default=60, help="pairs of frames to use (default 60)")
    parser.add_argument("--plot", help="save the curve as a picture")
    args = parser.parse_args()
    found = [collect(list_frames(f), args.pairs) for f in args.frames]
    found = [f for f in found if len(f)]
    if not found:
        sys.exit("No usable pairs of frames.")
    points = np.vstack(found)
    spread = np.percentile(points[:, 0], 95) - np.percentile(points[:, 0], 5)
    if len(points) < 6 or spread < 0.1 * np.median(points[:, 0]):
        sys.exit(f"The sky level is almost the same in all the {len(points)} pairs: the line would be a guess. "
                 "Add frames taken at dusk, or with a different exposure.")
    slope, start, use = fit_line(points)
    if slope <= 0:
        sys.exit("The noise does not grow with the signal: are these frames already processed?")
    # 16 bit files of a 12 bit camera move in steps of 16: useful to know
    sample = fits.getdata(list_frames(args.frames[0])[0]).astype(np.int64)
    step = int(np.median(np.diff(np.unique(sample)[:200])))
    print(f"{use.sum()} good pairs, sky from {points[:, 0].min():.0f} to {points[:, 0].max():.0f} ADU")
    print(f"gain: {1 / slope:.3f} electrons for each ADU (values change in steps of {step})")
    print(f"level with no light, extrapolated: {-start / slope:.0f} ADU")
    if args.dark:
        darks = list_frames(args.dark)
        a, b = centre(darks[0]), centre(darks[1])
        noise = np.sqrt(noise_squared(a, b))
        print(f"from the darks: black level {np.median(a):.0f} ADU, "
              f"noise without light {noise:.1f} ADU = {noise / slope:.1f} electrons")
    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(*points[use].T, "o", ms=5, color="#2f7ebc", label="pairs of frames")
        if (~use).any():
            ax.plot(*points[~use].T, "x", ms=5, color="#9aa0a6", label="ignored")
        x = np.array([points[:, 0].min(), points[:, 0].max()])
        ax.plot(x, slope * x + start, color="#d9542b", lw=2, label=f"gain {1 / slope:.3f} e-/ADU")
        ax.set(xlabel="signal (ADU)", ylabel="noise squared (ADU²)", title="Photon transfer curve")
        ax.grid(alpha=0.3)
        ax.legend()
        fig.savefig(args.plot, dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    main()
