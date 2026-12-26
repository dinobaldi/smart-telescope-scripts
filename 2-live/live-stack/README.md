![live-stack](../../docs/covers/live-stack.png)

# live-stack

*[Leggi in italiano](README.it.md)*

**Watch the picture grow while the telescope is working.**

## Why it is useful

Half the fun of a smart telescope is seeing the nebula appear. When you capture with your own scripts you lose that: this gives it back, and better. At the first glance you also know whether the framing, the focus and the filter are right, when there is still time to change them.

## How it works

1. **Judge** - trailed and cloudy frames do not enter the sum.
2. **Recognise the stars** - and work out rotation and shift, without catalogues.
3. **Add up** - with a map of how many frames cover each pixel.
4. **Make it nice** - gradient away, colours balanced on the stars, gentle stretch.
5. **Show it** - `live.jpg` and a web page that refreshes by itself.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python live_stack.py frames --out live
python -m http.server --directory live     # then open http://localhost:8000
```

<details>
<summary>All the options</summary>

```text
usage: live_stack.py [-h] [--out OUT] [--object OBJECT] [--fetch FETCH] [--every EVERY] [--once]
                     [--fits FITS] [--max-elongation MAX_ELONGATION] [--min-stars MIN_STARS]
                     [--bayer BAYER]
                     frames

Live stacking of the frames that arrive in a folder.

positional arguments:
  frames                folder where the sub-frames arrive

options:
  -h, --help            show this help message and exit
  --out OUT             output folder (default: live)
  --object OBJECT       title (default: the name written in the frames)
  --fetch FETCH         command to run before every look, e.g. an rsync from another computer
  --every EVERY         seconds between two looks (default 30)
  --once                stack the frames already there, then stop
  --fits FITS           when finished, save also the linear stack here
  --max-elongation MAX_ELONGATION
                        above this a frame is trailed
  --min-stars MIN_STARS
  --bayer BAYER         colour mosaic, if missing or wrong in the files
```

</details>

## Make it work with your setup

**What you need.** A folder in which new FITS frames arrive, whoever writes them.

| Your situation | What to do |
|---|---|
| Your program saves somewhere else | write that folder as the first word. It looks at the files of that folder only, not in its subfolders |
| The frames are on another computer | `--fetch "rsync -a user@other:frames/ frames/"`: the command is executed before every look |
| Your FITS files do not say the colour mosaic, or the colours are crazy | try `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: one of the four is right, and the choice is the same for ever |
| Long focal length, few stars | lower `--min-stars` |
| Every frame is called trailed | your stars are elongated by nature (tilt, coma): raise `--max-elongation` |
| Monochrome camera | nothing to do: one filter at a time, one folder each |

**How you know that it works.** The number of good frames grows, and the noise goes down before your eyes.

Any FITS, colour or monochrome. If the colours look crazy the mosaic in the header is wrong: try `--bayer GRBG`, `RGGB`, `GBRG`, `BGGR`. If your frames are elongated by nature, raise `--max-elongation`.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real frames: the picture on the cover comes from 75 frames of 20 seconds of my Seestar S50 (10 more were rejected), stacked in 17 seconds.

The picture is for looking, not for the competition: for the final one use the tools of group 4.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
