#!/usr/bin/env python3
"""
night_inventory.py - what do I really have on that disk?

After a few months the folders are full of frames and nobody remembers how many
hours there are on each object. This script reads only the headers (it is
quick) and prints a table: object, night, filter, exposure, number of frames,
total time and how much of the night was actually used.

    python night_inventory.py "E:/Astronomy"
    python night_inventory.py frames --by object
    python night_inventory.py frames --csv inventory.csv

It writes nothing in your folders.

Author: Dino Baldi - MIT license
"""
import argparse
import collections
import csv
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.fits_lite import number, read_header

ENDINGS = (".fit", ".fits", ".fts")


def frame_info(path):
    """The useful data of a light frame, or None for everything else."""
    header = read_header(path)
    if header.get("NAXIS") != "2" or number(header, "BITPIX", default=0) < 0:
        return None                             # stacks: colour cubes or floating point
    if "LIGHT" not in header.get("IMAGETYP", "LIGHT").upper():
        return None                             # darks, flats, bias
    local = header.get("DATE-LOC") or header.get("DATE-OBS", "")
    match = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", local)
    if match:
        time = dt.datetime.fromisoformat(match[1])
    else:
        match = re.search(r"(\d{4})-?(\d\d)-?(\d\d)[-_T](\d\d)-?(\d\d)-?(\d\d)", os.path.basename(path))
        if not match:
            return None
        time = dt.datetime(*map(int, match.groups()))
    return dict(object=header.get("OBJECT") or "?", time=time,
                # A night belongs to the evening it starts in. Taking away twelve
                # hours moves the frames taken after midnight to the day before.
                night=(time - dt.timedelta(hours=12)).date().isoformat(),
                filter=header.get("FILTER") or "-", exposure=number(header, "EXPTIME", "EXPOSURE", default=0))


def scan(folders):
    frames, skipped = {}, 0
    for folder in folders:
        for base, _, names in os.walk(folder):
            for name in names:
                if not name.lower().endswith(ENDINGS) or name.startswith("."):
                    continue
                try:
                    info = frame_info(os.path.join(base, name))
                except (OSError, ValueError):
                    info = None
                if info is None:
                    skipped += 1
                    continue
                # the same frame copied in two folders must count once
                frames[info["object"], info["time"], info["exposure"], info["filter"]] = info
    return list(frames.values()), skipped


def summarise(frames, by):
    keys = {"night": ("object", "night", "filter", "exposure"),
            "object": ("object", "filter", "exposure"), "total": ("object",)}[by]
    groups = collections.defaultdict(list)
    for f in frames:
        groups[tuple(f[k] for k in keys)].append(f)
    rows = []
    for key, group in sorted(groups.items()):
        light = sum(f["exposure"] for f in group)
        # time from the first to the last frame, night by night
        clock = 0
        for night in {f["night"] for f in group}:
            times = sorted((f["time"], f["exposure"]) for f in group if f["night"] == night)
            clock += (times[-1][0] - times[0][0]).total_seconds() + times[-1][1]
        rows.append({**dict(zip(keys, key)), "nights": len({f["night"] for f in group}), "frames": len(group),
                     "hours": round(light / 3600, 2), "used_percent": round(100 * light / clock) if clock else 0})
    return rows


def main():
    parser = argparse.ArgumentParser(description="List nights, frames and hours in folders of FITS files.")
    parser.add_argument("folders", nargs="+")
    parser.add_argument("--by", choices=("night", "object", "total"), default="night", help="level of detail")
    parser.add_argument("--csv", help="write the table also in this file")
    args = parser.parse_args()
    frames, skipped = scan(args.folders)
    if not frames:
        sys.exit("No light frames found.")
    rows = summarise(frames, args.by)
    widths = {k: max(len(k), *(len(str(r[k])) for r in rows)) for k in rows[0]}
    print("  ".join(k.ljust(w) for k, w in widths.items()))
    for r in rows:
        print("  ".join(str(r[k]).ljust(w) for k, w in widths.items()))
    print(f"\n{len(frames)} frames, {sum(f['exposure'] for f in frames) / 3600:.1f} hours of light"
          + (f" ({skipped} other files ignored)" if skipped else ""))
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
