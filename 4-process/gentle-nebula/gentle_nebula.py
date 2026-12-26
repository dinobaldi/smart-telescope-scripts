#!/usr/bin/env python3
"""
gentle_nebula.py - keep the natural photo, add only the light of the nebula

Sometimes the ordinary picture is already beautiful, only the nebula is a bit
shy. Instead of stretching everything again (and waking up the noise) this
script takes the starless linear file, cleans it scale by scale, and lays a veil
of it over the photo. Stars and sky stay exactly as they were.

    python gentle_nebula.py final.tif starless_base.fit --out gentle
    python gentle_nebula.py final.tif starless_base.fit --out gentle --amount 0.5

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.background import flatten
from common.frames import load_stack
from common.pictures import read_picture, screen, write_picture
from common.stars import blur, mad


def coarse_median(plane):
    """Median over a wide area, done on a reduced copy: same result, much faster."""
    small = cv2.resize(plane, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.medianBlur(small, 5), plane.shape[::-1])


def fill_holes(image):
    """StarNet leaves small dark craters where the stars were: fill them with
    the colour of the surroundings."""
    light = blur(image.mean(2), 1)
    depth = light - coarse_median(light)
    holes = (depth < -4 * mad(depth)).astype(np.uint8)
    holes = blur(cv2.dilate(holes, np.ones((5, 5), np.uint8)).astype(np.float32), 1.5)[..., None]
    around = np.dstack([coarse_median(blur(image[..., c], 1)) for c in range(3)])
    return image * (1 - holes) + around * holes


def clean_by_scales(plane, threshold):
    """Remove the noise separately on details of 1, 2, 4, 8 and 16 pixels.

    Each scale is the difference between two blurs. In each one I compare the
    detail with the typical noise OF THAT ZONE: where it is stronger it stays,
    where it is not it goes. The local noise matters because in the corners,
    covered by fewer frames, the grain is heavier.
    """
    rest, result = plane, 0
    for scale, severity in ((1, 1.1), (2, 1.0), (4, 0.8), (8, 0.6), (16, 0.4)):
        smoother = blur(rest, scale)
        detail, rest = rest - smoother, smoother
        size = np.abs(detail)
        # cut the peaks first, otherwise a bright filament would count as noise
        noise = 1.25 * np.minimum(blur(np.minimum(size, 3 * np.median(size) * 1.48), 60), 9)
        excess = blur(size, scale * 1.5) / np.maximum(noise, 1e-12) - 0.36 * threshold * severity
        result = result + detail * np.clip(excess / 0.6, 0, 1)
    return result + rest


def nebula_veil(linear, amount, threshold):
    image = flatten(fill_holes(linear))
    raw = image.mean(2)
    light = clean_by_scales(raw, threshold)
    # the colour is noisier than the light, and tolerates a stricter cleaning
    colour = np.dstack([clean_by_scales(image[..., c] - raw, threshold * 1.6) for c in range(3)])

    sky = np.percentile(blur(light, 20), 35)
    above = blur(light, 4) - sky
    noise = mad(above[above < np.percentile(above, 50)])
    peak = np.percentile(above, 99.5)

    # A gradual start: below the noise nothing is added, then slowly more. With
    # a sharp threshold the nebula would have an edge, like a stain.
    z = np.clip((light - sky) / (3.5 * noise), 0, None) ** 2
    veil = np.clip((light - sky) / peak, 0, 1.6) * z / (1 + z)
    veil = amount * np.arcsinh(4 * veil) / np.arcsinh(4)

    # less strength where the frames are few and the grain is higher
    grain = blur(np.abs(raw - blur(raw, 2)), 40)
    veil *= np.clip(2.0 - 0.85 * grain / np.percentile(grain, 25), 0, 1)

    ratio = (light[..., None] + colour - sky) / np.maximum(light - sky, 0.15 * peak)[..., None]
    ratio = blur(np.clip(ratio, 0.15, 2.6).astype(np.float32), 3)
    ratio /= ratio.mean(2, keepdims=True)
    ratio = 1 + (ratio - 1) * 0.85 * (z / (1.5 + z))[..., None]
    return np.clip(veil[..., None] * ratio, 0, 0.85)


def same_side_up(photo, linear):
    """The linear FITS may be upside down compared with the photo. Instead of
    trusting the headers, compare the two pictures and keep the best match."""
    def small(image):
        plane = cv2.resize(blur(image.mean(2), 6), (100, 150), interpolation=cv2.INTER_AREA)
        ranks = plane.ravel().argsort().argsort().astype(float)     # ranks: no matter the stretch
        return (ranks - ranks.mean()) / ranks.std()
    target = small(photo)
    straight, flipped = (float((target * small(i)).mean()) for i in (linear, linear[::-1]))
    print(f"orientation: as it is {straight:.2f}, upside down {flipped:.2f}")
    return linear[::-1].copy() if flipped > straight else linear


def main():
    parser = argparse.ArgumentParser(description="Add the cleaned light of a starless nebula to a finished photo.")
    parser.add_argument("photo", help="the finished picture (16 bit TIFF is best)")
    parser.add_argument("starless", help="linear FITS without stars, from the same stack")
    parser.add_argument("--out", required=True, help="output name without extension")
    parser.add_argument("--amount", type=float, default=0.35, help="how much light to add, 0-1 (default 0.35)")
    parser.add_argument("--threshold", type=float, default=3, help="severity of the noise cleaning (default 3)")
    args = parser.parse_args()
    photo = read_picture(args.photo)
    linear, _ = load_stack(args.starless)
    if linear.shape != photo.shape:
        sys.exit(f"Different sizes, {linear.shape} and {photo.shape}: they must come from the same stack.")
    picture = screen(photo, nebula_veil(same_side_up(photo, linear), args.amount, args.threshold))
    write_picture(args.out + ".tif", picture)
    write_picture(args.out + ".jpg", picture)
    print(f"{args.out}.jpg  sky {np.median(photo):.3f} -> {np.median(picture):.3f}")


if __name__ == "__main__":
    main()
