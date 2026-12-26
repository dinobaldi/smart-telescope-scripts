#!/usr/bin/env python3
"""
live_stack.py - watch the picture grow while the telescope is working

Point it at the folder where the frames arrive. For each new frame it throws
away the bad ones (trails, clouds), aligns the good ones on the stars, adds them
up and saves a picture ready to look at: balanced colours, no gradient, no
green cast.

    python live_stack.py frames --out live
    python live_stack.py frames --out live --once          stack what is there and stop
    python live_stack.py frames --fetch "rsync -a laptop:frames/ frames/"

In the output folder you find live.jpg, live.json (the numbers) and index.html,
a page that refreshes by itself. The original frames are only read.

Author: Dino Baldi - MIT license
"""
import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.background import flatten
from common.frames import exposure, list_frames, load_frame
from common.stars import blur, brightest_stars, mad, match_stars, remove_hot_pixels, summarise, warp_to_reference

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Live stack</title>
<style>body{background:#0b0d12;color:#dfe5ee;font:16px system-ui;text-align:center;margin:1rem}
img{max-width:100%;max-height:82vh;border-radius:8px}</style>
<h1 id="t">Live stack</h1><p id="n"></p><img id="i" alt="current stack">
<script>
// the number after "?" changes every time, so the browser cannot show an old copy
async function refresh(){
  const d = await (await fetch('live.json?' + Date.now())).json();
  t.textContent = d.object;
  n.textContent = `${d.frames} frames, ${d.minutes} minutes of light, ${d.rejected} rejected - updated ${d.updated}`;
  i.src = 'live.jpg?' + Date.now();
}
refresh(); setInterval(refresh, 30000);
</script>
"""


class LiveStack:
    def __init__(self, max_elongation=1.8, min_stars=15, bayer=None):
        self.max_elongation, self.min_stars, self.bayer = max_elongation, min_stars, bayer
        self.reference = None           # star positions of the first good frame
        self.total = self.weight = None
        self.frames = self.rejected = 0
        self.seconds = 0.0
        self.last = {}

    def add(self, path):
        """Add one frame. Returns None if it is good, or the reason why not."""
        frame = load_frame(path, self.bayer)
        rgb = remove_hot_pixels(frame.rgb)
        green = rgb[..., 1]
        stars, elongation, radius = summarise(green)
        self.last = dict(stars=stars, elongation=round(elongation, 2), radius=round(radius, 2),
                         sky=round(frame.background, 1), object=str(frame.header.get("OBJECT", "")))
        if stars < self.min_stars:
            return f"only {stars} stars (clouds?)"
        if elongation > self.max_elongation:
            return f"trailed stars ({elongation:.1f})"

        positions = brightest_stars(green)
        if self.reference is None:
            # everything will be aligned on this one: it has to be a decent frame
            if len(positions) < 20:
                return "not enough stars for the first frame"
            self.reference = positions
            self.total = np.zeros_like(rgb, np.float64)
            self.weight = np.zeros(green.shape, np.float64)
            matrix = np.float32([[1, 0, 0], [0, 1, 0]])
        else:
            if green.shape != self.weight.shape:
                return "different size: is it another telescope?"
            matrix, common = match_stars(self.reference, positions)
            if matrix is None:
                return f"cannot be aligned ({common} stars in common)"

        # The sky brightness changes during the night (the Moon rises, a lamp is
        # switched off). Subtracting the median of each frame keeps the borders
        # of the overlapping areas invisible.
        level = rgb - np.median(rgb, axis=(0, 1))
        self.total += warp_to_reference(level, matrix)
        # The weight says how many frames cover each pixel: in the corners,
        # with field rotation, they are fewer.
        self.weight += warp_to_reference(np.ones_like(green), matrix)
        self.frames += 1
        self.seconds += exposure(frame.header)
        return None

    def picture(self, zoom=2):
        """Turn the sum into a photo that can be looked at (8 bit, RGB)."""
        mean = (self.total / np.maximum(self.weight, 0.01)[..., None]).astype(np.float32)
        covered = self.weight > 0.5 * self.frames
        mean[~covered] = np.median(mean[covered], axis=0)
        image = flatten(mean, degree=1, sky_percent=60)     # a tilted plane is enough here

        # Colour balance on the stars: not on the brightest ones (saturated) nor
        # on the faint ones (noise). On average the stars of a field are white,
        # and a one-shot colour sensor gives everything a green cast.
        green = image[..., 1]
        stars = (green > np.percentile(green, 99.6)) & (green < np.percentile(green, 99.97))
        for c in (0, 2):
            image[..., c] *= np.median(green[stars]) / max(float(np.median(image[..., c][stars])), 1e-3)
        image -= np.median(image, axis=(0, 1))

        # asinh stretch: almost linear for the faint nebula, almost logarithmic
        # for the stars, which this way keep their colour
        noise = max(3 * mad(image - blur(image, 3)), 1e-6)
        image = blur(image, 0.7)
        white = max(float(np.percentile(image, 99.95)), 20 * noise)
        curve = np.arcsinh(np.clip(image + noise, 0, None) / (0.45 * noise)) / np.arcsinh(white / (0.45 * noise))
        eight_bit = (np.clip((curve - 0.12) / 0.88, 0, 1) * 255).astype(np.uint8)
        eight_bit[~covered] = 0                             # no light collected here: black
        return cv2.resize(eight_bit, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC) if zoom != 1 else eight_bit

    def save(self, folder, name):
        os.makedirs(folder, exist_ok=True)
        # write aside, then rename: whoever is reading never finds half a picture
        temporary = os.path.join(folder, "live.tmp.jpg")
        cv2.imwrite(temporary, self.picture()[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        os.replace(temporary, os.path.join(folder, "live.jpg"))
        data = dict(object=name or self.last.get("object") or "Live stack", frames=self.frames,
                    rejected=self.rejected, minutes=round(self.seconds / 60, 1), last_frame=self.last,
                    updated=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        with open(os.path.join(folder, "live.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        page = os.path.join(folder, "index.html")
        if not os.path.exists(page):        # do not overwrite a page you have customised
            with open(page, "w", encoding="utf-8") as f:
                f.write(PAGE)

    def save_linear(self, path, name=""):
        """The untouched sum as a FITS file, for whoever wants to process it."""
        from astropy.io import fits
        mean = (self.total / np.maximum(self.weight, 0.01)[..., None]).astype(np.float32)
        hdu = fits.PrimaryHDU(np.moveaxis(mean, 2, 0))
        hdu.header["OBJECT"] = name or self.last.get("object", "")
        hdu.header["STACKCNT"] = self.frames
        hdu.header["LIVETIME"] = self.seconds
        hdu.header["ROWORDER"] = "TOP-DOWN"
        hdu.writeto(path, overwrite=True)


def is_complete(path, sizes):
    """A file is ready when its size has stopped growing between two looks."""
    size = os.path.getsize(path)
    ready = sizes.get(path) == size and size > 0
    sizes[path] = size
    return ready


def main():
    parser = argparse.ArgumentParser(description="Live stacking of the frames that arrive in a folder.")
    parser.add_argument("frames", help="folder where the sub-frames arrive")
    parser.add_argument("--out", default="live", help="output folder (default: live)")
    parser.add_argument("--object", help="title (default: the name written in the frames)")
    parser.add_argument("--fetch", help="command to run before every look, e.g. an rsync from another computer")
    parser.add_argument("--every", type=float, default=30, help="seconds between two looks (default 30)")
    parser.add_argument("--once", action="store_true", help="stack the frames already there, then stop")
    parser.add_argument("--fits", help="when finished, save also the linear stack here")
    parser.add_argument("--max-elongation", type=float, default=1.8, help="above this a frame is trailed")
    parser.add_argument("--min-stars", type=int, default=15)
    parser.add_argument("--bayer", help="colour mosaic, if missing or wrong in the files")
    args = parser.parse_args()

    stack = LiveStack(args.max_elongation, args.min_stars, args.bayer)
    done, sizes = set(), {}
    try:
        while True:
            if args.fetch:
                # shlex and no shell: file names with spaces or strange characters
                # cannot turn into other commands
                try:
                    subprocess.run(shlex.split(args.fetch), timeout=300)
                except (OSError, subprocess.TimeoutExpired) as e:
                    print("fetch failed, I will try again:", e)
            waiting = [p for p in list_frames(args.frames) if p not in done]
            new = [p for p in waiting if args.once or is_complete(p, sizes)]
            for path in new:
                done.add(path)
                try:
                    problem = stack.add(path)
                except Exception as e:              # one broken file must not stop the night
                    problem = f"unreadable: {e}"
                if problem:
                    stack.rejected += 1
                    print(f"{os.path.basename(path)}: rejected, {problem}", flush=True)
            if new and stack.frames:
                stack.save(args.out, args.object)
                print(f"{dt.datetime.now():%H:%M:%S} {stack.frames} frames, {stack.seconds / 60:.0f} min, "
                      f"{stack.rejected} rejected", flush=True)
            if args.once or os.path.exists(os.path.join(args.out, "STOP")):
                break
            time.sleep(2 if waiting and not new else args.every)
    except KeyboardInterrupt:
        pass
    if not stack.frames:
        sys.exit("No good frames.")
    if args.fits:
        stack.save_linear(args.fits, args.object or "")


if __name__ == "__main__":
    main()
