#!/usr/bin/env python3
"""
cover_crop.py - find the part of a stack that is really well covered

With an alt-az telescope the field rotates, and between one night and the other
the framing moves. At the borders of the stack only a few frames overlap: there
the noise is higher, and every automatic stretch goes crazy. This script finds
the largest rectangle with good coverage.

    python cover_crop.py stack.fit                    print x y width height
    python cover_crop.py stack.fit --save crop.fit    and cut it

The numbers are ready for the "crop" command of Siril (origin at the top left).

Author: Dino Baldi - MIT license
"""
import argparse
import sys

import numpy as np
from astropy.io import fits

BLOCK = 24          # the picture is judged in squares of 24 x 24 pixels


def blocks(image):
    """Rearrange an image as (rows of blocks, columns of blocks, pixels of the block)."""
    ny, nx = image.shape[0] // BLOCK, image.shape[1] // BLOCK
    return (image[:ny * BLOCK, :nx * BLOCK].reshape(ny, BLOCK, nx, BLOCK)
            .swapaxes(1, 2).reshape(ny, nx, -1))


def well_covered(green, limit):
    """True for the blocks whose noise is less than `limit` times the centre.

    The noise is measured on the difference between a pixel and the one two
    places away (same colour of the Bayer mosaic): nebulae and gradients cancel
    out, and only the grain is left.
    """
    difference = np.zeros_like(green)
    difference[:, 2:] = green[:, 2:] - green[:, :-2]
    noise = np.median(np.abs(blocks(difference)), axis=2)
    full = (blocks(green) != 0).mean(2) > 0.995                 # no empty corners
    ny, nx = noise.shape
    centre = noise[ny // 4:3 * ny // 4, nx // 4:3 * nx // 4]
    good = full & (noise < limit * np.median(centre[centre > 0]))
    # an isolated bad block follows the majority of its neighbours
    p = np.pad(good, 1, mode="edge").astype(int)
    votes = sum(p[1 + j:ny + 1 + j, 1 + k:nx + 1 + k] for j in (-1, 0, 1) for k in (-1, 0, 1))
    good = full & (votes >= 5)

    # A bad zone in the middle is a bright star with its halo, not a lack of
    # frames. Only the bad blocks connected to the border count: I "flood" from
    # outside and see how far the water gets.
    bad = np.pad(~good, 1, constant_values=True)
    water = np.zeros_like(bad)
    water[0] = water[-1] = water[:, 0] = water[:, -1] = True
    while True:
        wider = water.copy()
        wider[1:] |= water[:-1]
        wider[:-1] |= water[1:]
        wider[:, 1:] |= water[:, :-1]
        wider[:, :-1] |= water[:, 1:]
        wider &= bad
        if (wider == water).all():
            return ~water[1:-1, 1:-1] & full
        water = wider


def largest_rectangle(good):
    """The biggest rectangle made only of True: (x, y, width, height) in blocks.

    Classic trick: for each row, count how many good blocks there are above each
    column. It becomes a bar chart, and a stack finds its largest rectangle.
    """
    ny, nx = good.shape
    best, area = (0, 0, 0, 0), 0
    heights = np.zeros(nx, int)
    for y in range(ny):
        heights = np.where(good[y], heights + 1, 0)
        waiting = []                                # (first column, height), growing
        for x in range(nx + 1):
            height, start = (heights[x] if x < nx else 0), x
            while waiting and waiting[-1][1] >= height:
                start, tall = waiting.pop()
                if tall * (x - start) > area:
                    area, best = tall * (x - start), (start, y - tall + 1, x - start, tall)
            waiting.append((start, height))
    return tuple(int(v) for v in best)


def best_rectangle(path, limit=1.6):
    """(x, y, width, height) in pixels, or None if a crop is not worth it."""
    with fits.open(path, memmap=False) as f:
        data, header = f[0].data, f[0].header
    green = (data[1] if data.ndim == 3 else data).astype(np.float32)
    if header.get("ROWORDER", "BOTTOM-UP") != "TOP-DOWN":
        green = green[::-1]                         # Siril counts from the top
    good = well_covered(green, limit)
    x, y, w, h = largest_rectangle(good)
    part = w * h / good.size
    print(f"well covered: {w * BLOCK}x{h * BLOCK} of {green.shape[1]}x{green.shape[0]} ({part:.0%})",
          file=sys.stderr)
    # almost everything: useless. Less than a quarter: something is wrong, do not touch
    return (x * BLOCK, y * BLOCK, w * BLOCK, h * BLOCK) if 0.25 < part < 0.97 else None


def save_crop(source, target, box):
    x, y, w, h = box
    with fits.open(source, memmap=False) as f:
        data, header = f[0].data, f[0].header.copy()
    if header.get("ROWORDER", "BOTTOM-UP") != "TOP-DOWN":
        y = data.shape[-2] - y - h
    for key, shift in (("CRPIX1", x), ("CRPIX2", y)):       # keep the sky coordinates valid
        if key in header:
            header[key] -= shift
    fits.PrimaryHDU(data[..., y:y + h, x:x + w], header).writeto(target, output_verify="silentfix")


def main():
    parser = argparse.ArgumentParser(description="Find the well covered rectangle of a stack.")
    parser.add_argument("stack")
    parser.add_argument("--limit", type=float, default=1.6,
                        help="noise allowed, compared with the centre (default 1.6; 2.5-3.3 for many nights or mosaics)")
    parser.add_argument("--save", help="write the cropped stack in this new file")
    args = parser.parse_args()
    box = best_rectangle(args.stack, args.limit)
    if not box:
        print("No crop needed.", file=sys.stderr)
        return
    print(*box)
    if args.save:
        save_crop(args.stack, args.save, box)


if __name__ == "__main__":
    main()
