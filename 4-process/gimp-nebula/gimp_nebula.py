#!/usr/bin/env python3
"""
gimp_nebula.py - a GIMP retouch that you can still open and change

It drives GIMP 3 (free) without opening the window: it cleans the sky, gives
light, contrast and colour to the nebula through a mask, and saves an .xcf with
all the layers. The automatic part gives you 90% of the work; then you open the
file and move a slider where you do not agree.

    python gimp_nebula.py photo.tif
    python gimp_nebula.py photo.tif --lift 0.18 --saturation 1.8

Author: Dino Baldi - MIT license
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys

STEPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gimp_steps.py")


def find_gimp(given=None):
    names = ("gimp-console", "gimp-console-3.2", "gimp-console-3.0", "gimp-console-3")
    places = [given, os.environ.get("GIMP"), *(shutil.which(n) for n in names),
              "/Applications/GIMP.app/Contents/MacOS/gimp-console",
              *sorted(glob.glob(r"C:\Program Files\GIMP 3\bin\gimp-console-3*.exe"))]
    for place in places:
        if place and os.path.exists(place):
            return place
    raise SystemExit("I cannot find GIMP 3: install it from https://www.gimp.org, or use --gimp PATH")


def main():
    parser = argparse.ArgumentParser(description="Layered GIMP retouch of a nebula photo.")
    parser.add_argument("photo", help="finished picture, 16 bit TIFF if possible")
    parser.add_argument("--out", help="output name without extension (default: photo_gimp)")
    parser.add_argument("--lift", type=float, default=0.12, help="light added to the faint parts (default 0.12)")
    parser.add_argument("--contrast", type=float, default=0.9, help="local contrast (default 0.9)")
    parser.add_argument("--saturation", type=float, default=1.5)
    parser.add_argument("--denoise", type=float, default=6, help="grain removal (default 6, 0 = nearly none)")
    parser.add_argument("--mask", type=float, nargs=2, default=(0.6, 0.97), metavar=("FROM", "TO"),
                        help="part of the picture that is sky, and where the effect is full (default 0.6 0.97)")
    parser.add_argument("--gimp", help="path of gimp-console")
    args = parser.parse_args()
    photo = os.path.abspath(args.photo)
    if not os.path.isfile(photo):
        sys.exit(f"{args.photo} does not exist")
    out = os.path.abspath(args.out or os.path.splitext(photo)[0] + "_gimp")
    settings = dict(photo=photo, out=out, lift=args.lift, contrast=args.contrast, saturation=args.saturation,
                    denoise=args.denoise, mask_from=args.mask[0], mask_to=args.mask[1])
    with open(STEPS, encoding="utf-8") as f:
        steps = f.read()
    # settings travel as JSON in the environment, not pasted in the code: a
    # file name with an apostrophe cannot break the script
    process = subprocess.Popen([find_gimp(args.gimp), "-i", "--quit", "--batch-interpreter=python-fu-eval", "-b", steps],
                               env={**os.environ, "NEBULA": json.dumps(settings)}, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    messages = []
    for line in process.stdout:
        messages.append(line)
        if line.startswith("STEP"):
            print(line[5:].rstrip(), flush=True)
    process.wait()
    # GIMP leaves with code 0 also after an error in the script: so I look for
    # the last sentence of the steps
    if not any("FINISHED" in m for m in messages):
        sys.exit("GIMP did not finish:\n" + "".join(messages[-15:]))
    print(f"{out}.xcf (with layers) and {out}.tif")


if __name__ == "__main__":
    main()
