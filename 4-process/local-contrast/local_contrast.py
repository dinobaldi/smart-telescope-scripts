#!/usr/bin/env python3
"""
local_contrast.py - more depth in the nebula, no halo around the stars

The "clarity" slider of photo programs draws a dark ring around every star. This
script first makes a copy without stars (morphological opening), measures the
contrast on that copy, and applies it only where there is nebula. The sky
becomes a little softer.

    python local_contrast.py photo.tif
    python local_contrast.py photo.tif --amount 0.6 --compare

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.pictures import read_picture, soft_limit, write_picture
from common.stars import blur, mad


def enhance(image, amount=1.0, star_size=11):
    light = image.mean(2)
    # "Opening" erases everything bright that is smaller than the disc: the
    # stars disappear, the nebula stays.
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (star_size, star_size))
    opened = cv2.morphologyEx(light, cv2.MORPH_OPEN, disc)
    smooth = blur(opened, 8)

    dark = smooth[smooth < np.percentile(smooth, 50)]
    sky, noise = np.median(dark), mad(dark)
    mask = (smooth - sky - 1.5 * noise) / max(np.percentile(smooth, 99.3) - sky, 1e-3) / 0.35
    mask = blur(np.clip(mask, 0, 1).astype(np.float32), 6)

    # contrast measured without stars, at two scales; less in the bright zones
    calm = np.minimum(light, blur(opened, 3) + 0.12)
    bright = np.clip((blur(opened, 4) - 0.3) / 0.3, 0, 1)
    detail = ((1 - 0.6 * bright) * 0.9 * (blur(calm, 2.5) - blur(calm, 30))
              + 0.5 * (blur(calm, 1.2) - blur(calm, 6)))
    faint = np.clip((0.55 - blur(opened, 4)) / 0.3, 0, 1)
    y = light + amount * mask * detail
    y += amount * mask * faint * 0.6 * (y - sky) * (1 - y) ** 2             # lift the faint parts
    y -= amount * mask * (1 - faint) * 0.35 * np.clip(blur(opened, 14) - 0.3, 0, None)  # hold the bright ones
    y = np.clip(y, 0, 1)

    # soften the grain of the sky, but leave alone the small stars
    star = light - blur(light, 3) > 4 * noise + 0.02
    soft = 0.45 * y + 0.55 * np.where(star, y, blur(y, 1.5))
    y = (1 - mask) * soft + mask * y

    ratio = np.clip(image / np.maximum(light, 1e-4)[..., None], 0, 4)
    ratio = 1 + (ratio - 1) * (1 + amount * (0.3 * mask - 0.2 * (1 - mask)))[..., None]
    return np.clip(soft_limit(y[..., None] * ratio, 0.8), 0, 1)


def main():
    parser = argparse.ArgumentParser(description="Local contrast for nebulae and galaxies, safe for the stars.")
    parser.add_argument("photos", nargs="+")
    parser.add_argument("--amount", type=float, default=1.0, help="0 = nothing, 1 = normal, 1.5 = a lot")
    parser.add_argument("--star-size", type=int, default=11,
                        help="diameter in pixels of the stars to protect (default 11, more for long focal lengths)")
    parser.add_argument("--compare", action="store_true", help="also save a before/after picture")
    args = parser.parse_args()
    for path in args.photos:
        name = os.path.splitext(path)[0]
        before = read_picture(path)
        after = enhance(before, args.amount, args.star_size)
        write_picture(name + "_contrast.tif", after)
        if args.compare:
            scale = min(1, 1000 / before.shape[0])
            small = [cv2.resize(i, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) for i in (before, after)]
            line = np.ones((small[0].shape[0], 8, 3), np.float32)
            write_picture(name + "_compare.jpg", np.hstack([small[0], line, small[1]]))
        print(name + "_contrast.tif")


if __name__ == "__main__":
    main()
