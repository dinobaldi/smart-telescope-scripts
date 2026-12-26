![sky-brightness](../../docs/covers/sky-brightness.png)

# sky-brightness

*[Leggi in italiano](README.it.md)*

**How dark is my sky? The telescope itself is the meter.**

## Why it is useful

A sky quality meter costs money and looks at half of the sky. Your frames already contain the answer, exactly in the direction you were pointing. You can compare sites, seasons, nights with and without the Moon.

## How it works

1. **Download the reference stars** - from the Gaia satellite, and keep them on disk. If one archive is closed it tries two others.
2. **Recognise them** - even if the picture is rotated, mirrored or badly centred.
3. **Calibrate** - signal of the stars against their known magnitude.
4. **Measure the sky** - minus the black level of the sensor, given by the darks.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python sky_brightness.py frames --every 30 --dark darks --csv sky.csv
```

<details>
<summary>All the options</summary>

```text
usage: sky_brightness.py [-h] [--dark DARK] [--black BLACK] [--every EVERY] [--csv CSV]
                         [--focal FOCAL] [--pixel PIXEL] [--bayer BAYER]
                         frames

Sky brightness in magnitudes per square arcsecond.

positional arguments:
  frames         a raw frame, or a folder

options:
  -h, --help     show this help message and exit
  --dark DARK    darks with the same exposure: they give the black level
  --black BLACK  black level in ADU, if you know it (0 for frames already dark-subtracted)
  --every EVERY  in a folder, use one frame out of N
  --csv CSV      write the results also here
  --focal FOCAL  focal length in mm, if missing in the files
  --pixel PIXEL  pixel size in micron, if missing in the files
  --bayer BAYER  colour mosaic (RGGB, GRBG...), if missing or wrong in the files
```

</details>

## Make it work with your setup

**What you need.** Raw frames without a filter or with IR-cut, and internet for the first time in each area of the sky.

| Your situation | What to do |
|---|---|
| Seestar app frames | nothing else: they are already dark-subtracted |
| Any other camera | `--dark folder`, or `--black` with the level of a dark. Without it the sky seems brighter than it is |
| The header has no optics | `--focal 400 --pixel 3.76` with your numbers |
| Narrow filter | compare only with frames taken with the same filter |
| No RA and Dec in the files | plate solve one frame in Siril and save it: that one is enough |

**How you know that it works.** A town gives 18-19, the countryside 20-21, a real dark site almost 22. A number above 22 means that the black level is wrong.

Any raw frame with RA, Dec, focal length and pixel size (or `--focal` and `--pixel`). With a narrow filter the number is not comparable with the meters, but it is with your other nights.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on an invented sky of magnitude 20.00, measured within 0.1, and on seven real frames that I had already measured with my previous script: six agree within 0.1, one (narrow filter, 45 stars) differs by 0.4. So trust the average of several frames, not a single one. The Gaia archives are sometimes closed: try again later, the stars already downloaded stay on disk.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
