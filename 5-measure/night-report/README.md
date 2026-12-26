![night-report](../../docs/covers/night-report.png)

# night-report

*[Leggi in italiano](README.it.md)*

**The medical chart of a night, frame by frame.**

## Why it is useful

"It was a so-so night" is not a diagnosis. Here you see the exact moment when the clouds arrived, the focus that drifts while the tube cools down, the mount that trails when the object is high. And next time you know what to change.

## How it works

1. **Measure each frame** - stars, roundness, size, sky, altitude, temperature.
2. **Draw the trend** - a running median, so one bad frame does not confuse the line.
3. **Give you the numbers** - also in CSV.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python night_report.py frames --out report.png
```

<details>
<summary>All the options</summary>

```text
usage: night_report.py [-h] [--out OUT] [--title TITLE] [--every EVERY] [--bayer BAYER]
                       [--jobs JOBS]
                       frames

Charts of the quality of the frames during the night.

positional arguments:
  frames

options:
  -h, --help     show this help message and exit
  --out OUT
  --title TITLE
  --every EVERY  use one frame out of N
  --bayer BAYER  colour mosaic, if missing or wrong in the files
  --jobs JOBS
```

</details>

## Make it work with your setup

**What you need.** The FITS frames of one night.

| Your situation | What to do |
|---|---|
| Your program does not write altitude or temperature | those two charts are left out, the others work |
| Hundreds of frames, slow computer | `--every 3`, `--jobs 2` |
| Your FITS files do not say the colour mosaic, or the colours are crazy | try `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: one of the four is right, and the choice is the same for ever |
| Two targets in the same night | one report each: the number of stars cannot be compared |

**How you know that it works.** You find on the chart something you remember: the cloud, the refocus, the meridian.

Any FITS with a date. Altitude and temperature appear only if your program writes them.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on 270 real frames: it is the picture on the cover.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
