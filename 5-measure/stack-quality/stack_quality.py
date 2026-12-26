#!/usr/bin/env python3
"""
stack_quality.py - which stack is really better? Numbers instead of opinions

Two finished pictures can not be compared by eye: the stretch hides everything.
On the LINEAR stacks, instead, one number is enough: how many times the nebula
rises above the noise (signal-to-noise ratio). Choose a patch of nebula and a
patch of empty sky, and compare filters, exposures, nights, programs.

    python stack_quality.py lp.fit ir.fit --object 85.235 -2.40 --sky 85.447 -2.42
    python stack_quality.py stack.fit --object 520 830 --sky 200 300 --pixels

With RA and Dec (degrees) the patches are the same piece of sky in every file,
whatever the framing. The stacks must be plate solved; otherwise use --pixels.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys
import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import get_number
from common.stars import mad

warnings.simplefilter("ignore", FITSFixedWarning)


def patch(data, x, y, size):
    half = size // 2
    if not (half <= x < data.shape[2] - half and half <= y < data.shape[1] - half):
        return None
    return data[:, y - half:y + half, x - half:x + half]


def quality(path, target, sky, size, pixels):
    """Signal-to-noise for each colour, and the light collected."""
    with fits.open(path, memmap=False) as f:
        data, header = np.atleast_3d(f[0].data).astype(np.float32), f[0].header
    if f[0].header["NAXIS"] == 2:
        data = np.moveaxis(data, 2, 0)
    if pixels:
        places = [tuple(int(v) for v in p) for p in (target, sky)]
    else:
        wcs = WCS(header, naxis=2)
        if not wcs.has_celestial:
            raise ValueError("no sky coordinates: solve it first (Siril: platesolve), or use --pixels")
        places = [tuple(int(round(float(v))) for v in wcs.world_to_pixel_values(*p)) for p in (target, sky)]
    signal, background = (patch(data, x, y, size) for x, y in places)
    if signal is None or background is None:
        raise ValueError("one of the two patches is outside the picture")
    result = []
    for c in range(data.shape[0]):
        # Medians everywhere: a star inside the patch must not count as nebula.
        result.append(float((np.median(signal[c]) - np.median(background[c])) / mad(background[c])))
    minutes = get_number(header, "LIVETIME", "TOTALEXP", default=0) / 60
    return result, int(get_number(header, "STACKCNT", "NCOMBINE", default=0)), minutes


def main():
    parser = argparse.ArgumentParser(description="Compare the signal-to-noise ratio of linear stacks.")
    parser.add_argument("stacks", nargs="+", help="linear FITS files (not stretched)")
    parser.add_argument("--object", nargs=2, type=float, required=True, metavar=("RA", "DEC"))
    parser.add_argument("--sky", nargs=2, type=float, required=True, metavar=("RA", "DEC"))
    parser.add_argument("--pixels", action="store_true", help="the numbers are x y, not RA Dec")
    parser.add_argument("--size", type=int, default=60, help="side of the patches in pixels (default 60)")
    args = parser.parse_args()
    print(f"{'file':34s} {'frames':>6s} {'min':>6s} {'R':>7s} {'G':>7s} {'B':>7s} {'mean':>7s}  mean per hour")
    first = None
    for path in args.stacks:
        try:
            snr, frames, minutes = quality(path, args.object, args.sky, args.size, args.pixels)
        except (ValueError, OSError) as e:
            print(f"{os.path.basename(path)[:34]:34s} {e}")
            continue
        mean = float(np.mean(snr))
        # The ratio grows with the SQUARE ROOT of the time: to compare stacks of
        # different length I bring all of them back to one hour.
        hour = f"{mean / np.sqrt(minutes / 60):7.2f}" if minutes else "      -"
        first = first or mean
        print(f"{os.path.basename(path)[:34]:34s} {frames:6d} {minutes:6.0f} "
              + " ".join(f"{v:7.2f}" for v in (snr * 3)[:3]) + f" {mean:7.2f}  {hour}   {mean / first:5.2f}x")


if __name__ == "__main__":
    main()
