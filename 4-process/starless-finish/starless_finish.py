#!/usr/bin/env python3
"""
starless_finish.py - the final picture from "nebula without stars" plus "stars"

After StarNet you have two linear files: the nebula and the stars. This script
flattens the sky, cleans the grain only where there is nothing but sky,
stretches the nebula strongly, repairs the cores of the stars and puts
everything together. It is what I would do by hand in Photoshop, but always the
same way.

    python starless_finish.py starless_base.fit starmask_base.fit --out final
    python starless_finish.py starless.fit stars.fit --out final --sky 0.10 --strength 1.3

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.background import flatten
from common.frames import load_stack, upright
from common.pictures import screen, soft_limit, write_picture
from common.stars import blur, mad


def midtones(x, middle):
    """The famous "midtones" curve: 0 stays 0, 1 stays 1, `middle` becomes 0.5."""
    return (middle - 1) * x / ((2 * middle - 1) * x - middle)


def where_is_the_nebula(light):
    """A map from 0 (only sky) to 1 (surely nebula), plus sky level and peak.

    Every following step uses it: heavy cleaning on the sky, hardly any on the
    nebula. So the background is smooth and the details stay.
    """
    smooth = blur(light, 9)
    dark = smooth[smooth < np.percentile(smooth, 45)]
    sky = np.median(dark)
    signal = np.clip((smooth - sky - mad(dark)) / (0.22 * (np.percentile(smooth, 99) - sky)), 0, 1)
    return signal, sky, np.percentile(smooth, 99.5) - sky


def finish_nebula(image, sky_level, strength):
    image = flatten(image)
    light = image.mean(2)
    signal, sky, peak = where_is_the_nebula(light)
    s = signal[..., None]

    # With few minutes of light the nebula is hardly above the grain, and a strong
    # stretch would only show the grain. My good stacks are 20 or more times above
    # it: below that, I pretend that the nebula is brighter, so the curve softens.
    grain = mad((blur(light, 1.2) - blur(light, 6))[signal < 0.1])
    height = peak / grain
    if height < 20:
        print(f"Little light (nebula {height:.0f} times the grain): softer stretch")
        peak *= (20 / height) ** 1.5

    # Noise. The eye forgives blurred colour much more than blurred light: so
    # the colour is smoothed a lot, the light only a little.
    colour = image - light[..., None]
    colour = s * blur(colour, 4) + (1 - s) * blur(colour, 14)
    light = (signal * (0.5 * light + 0.5 * blur(light, 0.9))
             + (1 - signal) * (0.35 * blur(light, 1.2) + 0.65 * blur(light, 3)))
    image = light[..., None] + colour

    # Stretch: the black point sits just below the sky, the curve is chosen so
    # that the sky lands exactly on the requested brightness.
    black = sky - 0.12 / strength * peak
    white = sky + 2.2 * peak
    x = np.clip((light - black) / (white - black), 0, 1)
    start = np.median(x[signal < 0.1])
    middle = start * (sky_level - 1) / (2 * start * sky_level - start - sky_level)
    y = midtones(x, middle)

    # local contrast at two scales (big clouds and thin filaments), nebula only
    y = np.clip(y + signal * (0.35 * (y - blur(y, 30)) + 0.35 * (blur(y, 1) - blur(y, 7))), 0, 1)

    # The colour comes back as a ratio with the light: this way the stretch
    # changes the brightness and not the hue.
    ratio = np.clip(image - black, 0, None) / np.clip(light - black, 1e-9, None)[..., None]
    ratio = np.clip(1 + (ratio - 1) * (0.9 + 0.25 * s), 0, 3)
    return soft_limit(y[..., None] * ratio), signal


def finish_stars(stars):
    """Gentle stretch, and round full cores.

    StarNet (and deconvolution) often leave a dark or coloured pixel in the
    middle of a star: when stretched it becomes a ring. A morphological
    "closing" fills the holes of one or two pixels; the colour is taken from
    the blurred star, and turns to white where the core is saturated.
    """
    stars = np.clip(stars - np.median(stars, axis=(0, 1)), 0, None)
    light = stars.max(2)
    if not (light > 0).any():
        return np.zeros_like(stars)
    peak = np.percentile(light[light > 0], 99.9)
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    light = np.maximum(light, cv2.morphologyEx(light, cv2.MORPH_CLOSE, disc) * (light > 0.02 * peak))
    light = np.where(light > 0.02 * peak, 0.5 * light + 0.5 * blur(light, 0.7), light)
    shine = np.clip(np.arcsinh(light / peak * 60) / np.arcsinh(360), 0, 1)
    colour = blur(stars, 1.5)
    colour = colour / np.maximum(colour.max(2), 1e-9)[..., None]
    white = np.clip((shine - 0.55) / 0.35, 0, 1)[..., None]
    return shine[..., None] * (colour * (1 - white) + white) * 0.95


def main():
    parser = argparse.ArgumentParser(description="Combine a starless nebula and its stars into a finished picture.")
    parser.add_argument("starless", help="linear FITS without stars")
    parser.add_argument("stars", help="linear FITS with only the stars")
    parser.add_argument("--out", required=True, help="output name without extension (.tif and .jpg are written)")
    parser.add_argument("--sky", type=float, default=0.13, help="brightness of the sky, 0-1 (default 0.13)")
    parser.add_argument("--strength", type=float, default=1.0, help="more than 1 = stronger stretch")
    parser.add_argument("--trim", type=int, nargs=4, default=(0, 0, 0, 0), metavar=("TOP", "BOTTOM", "LEFT", "RIGHT"),
                        help="pixels to cut from the borders, where few frames overlap")
    args = parser.parse_args()

    nebula, header = load_stack(args.starless)
    stars, star_header = load_stack(args.stars)
    if nebula.shape != stars.shape:
        sys.exit("The two files have different sizes: they are not from the same stack.")
    # the header of the starless file is the good one for both
    nebula, stars = upright(nebula, header), upright(stars, header, warn=lambda _: None)
    top, bottom, left, right = args.trim
    area = np.s_[top:nebula.shape[0] - bottom, left:nebula.shape[1] - right]

    picture, signal = finish_nebula(nebula[area], args.sky, args.strength)
    picture = screen(picture, finish_stars(stars[area]))
    write_picture(args.out + ".tif", picture)
    write_picture(args.out + ".jpg", picture)
    print(f"{args.out}.jpg  {picture.shape[1]}x{picture.shape[0]}, "
          f"sky at {np.median(picture[signal < 0.1]):.3f}")


if __name__ == "__main__":
    main()
