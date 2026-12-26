![allsky-timelapse](../../docs/covers/allsky-timelapse.png)

# allsky-timelapse

*[Leggi in italiano](README.it.md)*

**A clean timelapse from the all-sky camera, without flashes.**

## Why it is useful

The automatic exposure of an all-sky camera makes mistakes at dawn and at dusk, and in a film every mistake is a flash in the eyes. The script recognises them, and does not confuse them with real changes of light.

## How it works

1. **Judge the colours** - burnt, unreadable or crazy frames go away.
2. **Look before and after** - a frame is wrong only if it differs from both: so a cloud that arrives and stays is kept.
3. **Cover the horizon** - outside the circle everything is black: roofs, and other people's windows.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python allsky_timelapse.py images --check-only
python allsky_timelapse.py images --out night.mp4 --circle 1036 778 400
```

<details>
<summary>All the options</summary>

```text
usage: allsky_timelapse.py [-h] [--out OUT] [--circle X Y RADIUS] [--fps FPS] [--jump JUMP]
                           [--check-only] [--jobs JOBS] [--ffmpeg FFMPEG]
                           folder

Timelapse of an all-sky camera without the wrong frames.

positional arguments:
  folder               pictures whose alphabetical order is the time order

options:
  -h, --help           show this help message and exit
  --out OUT
  --circle X Y RADIUS  show only the sky inside this circle (pixels)
  --fps FPS
  --jump JUMP          largest jump allowed between frames (default 0.22)
  --check-only         only list the frames that would be discarded
  --jobs JOBS
  --ffmpeg FFMPEG      path of ffmpeg
```

</details>

## Make it work with your setup

**What you need.** A folder of pictures in time order, and ffmpeg (or `pip install imageio-ffmpeg`).

| Your situation | What to do |
|---|---|
| Your camera has another circle | open a picture, read centre and radius in pixels, write them in `--circle` |
| Ordinary camera, no circle | leave `--circle` out |
| The names are not in time order | rename them with date and time first |
| It discards good frames | raise `--jump`; if flashes remain, lower it |
| Few pictures | `--fps 12` |

**How you know that it works.** `--check-only` lists what would be thrown away: open two or three of them.

Any series of pictures with names in time order, also from an ordinary camera. It needs ffmpeg.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on 60 invented pictures with two wrong frames, film included. The method is the one that runs every night on my camera.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
