#!/usr/bin/env python3
"""
sort_frames.py - same names, same folders, same header for every program

The Seestar app, N.I.N.A. and the other programs name their files in different
ways and describe the same colour mosaic with different words. Mixing them in
one stack is a recipe for trouble. This script COPIES the frames into a tidy
tree and gives them all the same dialect:

    sorted/NGC 281/LP/Light_NGC 281_20.0s_LP_20261222-225808.fit

    python sort_frames.py download --out sorted --dry-run     look first
    python sort_frames.py download --out sorted
    python sort_frames.py download --out sorted --rename-filter IR=IRCUT --bayer GRBG

The originals are never touched, and an existing file is never overwritten.

Author: Dino Baldi - MIT license
"""
import argparse
import collections
import os
import re
import sys

from astropy.io import fits

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import bayer_pattern, exposure, list_frames, start_time


def tidy_name(name):
    """ "ngc281", "NGC_281" and "NGC 281" are the same object: NGC 281."""
    name = re.sub(r"[\s_]+", " ", str(name)).strip()
    match = re.fullmatch(r"([A-Za-z]{1,4})\s?(\d+[A-Za-z]?)", name)
    if match:
        return f"{match[1].upper()} {match[2]}"
    return re.sub(r'[<>:"/\\|?*]', "-", name) or "unknown"     # forbidden in Windows names


def destination(header, path, filters):
    """(folder, file name) for a frame, or None if the date is missing."""
    # The name carries the LOCAL time, like the files of the Seestar app: at a
    # glance you know when the frame was taken. The header keeps the exact UTC.
    local = {"DATE-OBS": header["DATE-LOC"]} if "DATE-LOC" in header else header
    time = start_time(local, path)
    if time is None:
        return None
    seconds = exposure(header)
    stamp = f"{time:%Y%m%d-%H%M%S}"
    kind = str(header.get("IMAGETYP", "LIGHT")).upper()
    for word in ("DARK", "FLAT", "BIAS"):
        if word in kind:                    # calibration frames have no object
            return os.path.join("_calibration", f"{word}_{seconds:g}s"), f"{word}_{seconds:.1f}s_{stamp}.fit"
    target = tidy_name(header.get("OBJECT", "unknown"))
    colour = str(header.get("FILTER", "") or "nofilter").strip()
    colour = re.sub(r'[<>:"/\\|?*\s]', "-", filters.get(colour, colour))
    return os.path.join(target, colour), f"Light_{target}_{seconds:.1f}s_{colour}_{stamp}.fit"


def shift_to(pattern, wanted):
    """Offsets that describe `pattern` using the word `wanted`, e.g. GRBG as RGGB+1."""
    for y in (0, 1):
        for x in (0, 1):
            fake = {"BAYERPAT": wanted, "XBAYROFF": x, "YBAYROFF": y}
            if bayer_pattern(fake) == pattern:
                return x, y
    return None


def convert(source, target, filters, wanted):
    """Copy a frame, correcting the words of the header but not one pixel."""
    with fits.open(source, memmap=False, do_not_scale_image_data=True) as f:
        header = f[0].header
        real = bayer_pattern(header)
        if real:
            wanted = wanted or real
            x, y = shift_to(real, wanted)
            header["BAYERPAT"] = wanted
            for key, value in (("XBAYROFF", x), ("YBAYROFF", y)):
                if value:
                    header[key] = value
                else:
                    header.remove(key, ignore_missing=True)
        if "LIGHT" in str(header.get("IMAGETYP", "LIGHT")).upper():
            header["OBJECT"] = tidy_name(header.get("OBJECT", "unknown"))
        if header.get("FILTER") in filters:
            header["FILTER"] = filters[header["FILTER"]]
        os.makedirs(os.path.dirname(target), exist_ok=True)
        f.writeto(target + ".tmp", output_verify="silentfix", overwrite=True)
    os.replace(target + ".tmp", target)


def main():
    parser = argparse.ArgumentParser(description="Copy frames into a tidy tree with uniform names and headers.")
    parser.add_argument("folder")
    parser.add_argument("--out", required=True, help="where to put the tidy copies")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, write nothing")
    parser.add_argument("--rename-filter", action="append", default=[], metavar="OLD=NEW",
                        help="can be repeated, e.g. --rename-filter IR=IRCUT")
    parser.add_argument("--bayer", choices=("RGGB", "BGGR", "GRBG", "GBRG"),
                        help="write the mosaic in this form (default: the real one, without offsets)")
    args = parser.parse_args()
    filters = dict(x.split("=", 1) for x in args.rename_filter)

    count = collections.Counter()
    for path in list_frames(args.folder, recursive=True):
        if os.path.abspath(path).startswith(os.path.abspath(args.out) + os.sep):
            continue                        # the output may live inside the input folder
        try:
            place = destination(fits.getheader(path), path, filters)
            if place is None:
                raise ValueError("no date")
            target = os.path.join(args.out, *place)
            if os.path.exists(target):
                count["already there"] += 1
                continue
            if args.dry_run:
                print(f"{os.path.basename(path)}  ->  {os.path.join(*place)}")
            else:
                convert(path, target, filters, args.bayer)
            count[place[0]] += 1
        except Exception as e:
            count["skipped"] += 1
            print(f"skipped {os.path.basename(path)}: {e}", file=sys.stderr)
    for folder, n in sorted(count.items()):
        print(f"{n:6d}  {folder}")
    if args.dry_run:
        print("(dry run: nothing has been written)")


if __name__ == "__main__":
    main()
