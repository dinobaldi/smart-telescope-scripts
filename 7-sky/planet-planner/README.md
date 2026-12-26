![planet-planner](../../docs/covers/planet-planner.png)

# planet-planner

*[Leggi in italiano](README.it.md)*

**When is it worth pointing at a planet, and how big will it be.**

## Why it is useful

With a short telescope Jupiter is as large as a word on a page: about twenty pixels. Better to know it before getting cold, and to choose the week in which it is largest and highest. The column that counts is the last one.

## How it works

1. **Follow the night** - every five minutes from noon to noon.
2. **Keep the good hours** - dark sky and planet high enough.
3. **Convert into pixels** - with your focal length and your sensor.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python planet_planner.py --lat 41.9 --lon 12.5 --focal 250 --pixel 2.9
python planet_planner.py --lat 41.9 --lon 12.5 --nights 90 --step 10
```

<details>
<summary>All the options</summary>

```text
usage: planet_planner.py [-h] --lat LAT --lon LON [--height HEIGHT] [--focal FOCAL]
                         [--pixel PIXEL] [--date DATE] [--nights NIGHTS] [--step STEP]
                         [--min-altitude MIN_ALTITUDE]

When, how high and how large the planets are.

options:
  -h, --help            show this help message and exit
  --lat LAT             latitude in degrees, north positive
  --lon LON             longitude in degrees, EAST positive
  --height HEIGHT       height above sea level in metres
  --focal FOCAL         focal length in mm (default 250)
  --pixel PIXEL         pixel size in micron (default 2.9)
  --date DATE           YYYY-MM-DD, the evening
  --nights NIGHTS
  --step STEP           look at one night out of N
  --min-altitude MIN_ALTITUDE
                        lower than this the air ruins everything (default 15 degrees)
```

</details>

## Make it work with your setup

**What you need.** Your position, your focal length and the pixel size of your camera.

| Your situation | What to do |
|---|---|
| Your site | `--lat`, `--lon`: east is positive, west negative. One decimal is enough |
| Your optics | `--focal`, including Barlow or reducer: 1000 mm with a 2x Barlow is 2000 |
| Your camera | `--pixel`, multiplied by 2 if you use bin 2 |
| Trees or buildings | `--min-altitude 30` |
| Planning a trip | change `--lat`, `--lon` and `--date` |

**How you know that it works.** The line at the top says how many arcseconds a pixel sees: it must be equal to the scale given by your plate solver.

Any telescope: change `--focal` and `--pixel`. It works offline.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

The answer on the cover is real.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
