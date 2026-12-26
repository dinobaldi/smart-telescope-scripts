![moon-sites](../../docs/covers/moon-sites.png)

# moon-sites

*[Leggi in italiano](README.it.md)*

**The Apollo landing sites on YOUR photo of the Moon.**

## Why it is useful

Nobody can see the flags from here, but showing a child the point where they walked, on a photo taken together the evening before, is worth more than a book. The Moon wobbles a little and your camera is rotated: the script takes care of both.

## How it works

1. **Work out the libration** - how the Moon was turned at that minute, seen from your place.
2. **Recognise three craters** - you give their position in pixels.
3. **Fit rotation and size** - with one step of least squares, explained in the code.
4. **Check** - the error of each crater tells you if you swapped two of them.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python moon_sites.py --list
python moon_sites.py moon.jpg --utc "2025-11-05 17:42:46" --lat 41.9 --lon 12.5 \
    --crater Tycho 540 1200 --crater Copernicus 270 930 --crater Plato 230 670
```

<details>
<summary>All the options</summary>

```text
usage: moon_sites.py [-h] [--utc UTC] [--crater NAME X Y] [--mirrored] [--show-craters]
                     [--out OUT] [--list] --lat LAT --lon LON [--height HEIGHT]
                     [photo]

Mark the Apollo landing sites on a photo of the Moon.

positional arguments:
  photo

options:
  -h, --help         show this help message and exit
  --utc UTC          time of the photo in UTC, "YYYY-MM-DD HH:MM:SS"
  --crater NAME X Y  where you see a crater in the photo, in pixels; at least three
  --mirrored         the photo is mirrored (diagonal mirror)
  --show-craters     also mark the craters, to check
  --out OUT          output picture (default: photo_apollo.jpg)
  --list             list the known craters
  --lat LAT          latitude in degrees, north positive
  --lon LON          longitude in degrees, EAST positive
  --height HEIGHT    height above sea level in metres
```

</details>

## Make it work with your setup

**What you need.** A photo of the Moon, the time at which it was taken, and three craters you can recognise.

| Your situation | What to do |
|---|---|
| Your site | `--lat`, `--lon`, `--height` |
| Your camera writes local time | convert to UTC: one hour of error moves the points a little, one day a lot |
| Diagonal mirror | `--mirrored` |
| You do not know the craters | `--list`, then look for Tycho, Copernicus and Plato on any map: they are the easiest |
| Long focal length, only a part of the Moon | fine, provided that three craters of the list are inside |

**How you know that it works.** `--show-craters` draws them: they must fall on the real ones. With more than three craters you also get the errors.

Any photo in which the craters are recognisable, even with a phone. The time is in UTC.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on a real photo: with five craters the errors are between 1 and 4 pixels, on a Moon of 427 pixels of radius. It is the picture on the cover.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
