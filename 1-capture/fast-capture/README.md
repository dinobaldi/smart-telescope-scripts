![fast-capture](../../docs/covers/fast-capture.png)

# fast-capture

*[Leggi in italiano](README.it.md)*

**Exposes the next frame while it is still downloading the last one.**

## Why it is useful

A smart telescope sends its frames over Wi-Fi, slowly. Normal programs wait for the end of the download before opening the shutter again: with short exposures a good part of the night is spent waiting. Here the two things overlap. It costs nothing and gives you more light on the same object, on the same night.

## How it works

1. **Start the exposure** - with a plain Alpaca command.
2. **Start the next one immediately** - as soon as the first bytes of the old picture arrive: by then the telescope has already copied it to its memory.
3. **Save without hurry** - the FITS file is written in parallel, under a temporary name, so other programs never read half a file.
4. **Survive the Wi-Fi** - a failed download costs one frame, not the night.

## Quick start

Nothing to install.

```bash
python fast_capture.py --object "M 42" --exposure 10 --minutes 60 --out frames
python fast_capture.py --mode safe --count 5          # for a camera that does not like it
```

<details>
<summary>All the options</summary>

```text
usage: fast_capture.py [-h] [--host HOST] [--port PORT] [--object OBJECT] [--exposure EXPOSURE]
                       [--gain GAIN] [--count COUNT] [--minutes MINUTES] [--until HH:MM]
                       [--out OUT] [--mode {fast,safe}] [--filter FILTER] [--ra RA] [--dec DEC]
                       [--focal FOCAL] [--pixel PIXEL] [--bayer BAYER]

Capture frames, exposing while the previous one downloads.

options:
  -h, --help           show this help message and exit
  --host HOST          address of the telescope (default: search the network)
  --port PORT          Alpaca port (default: the one found, or 32323)
  --object OBJECT      name of the target, written in the files
  --exposure EXPOSURE  seconds per frame (default 20)
  --gain GAIN          camera gain (default: leave it as it is)
  --count COUNT        stop after this number of frames
  --minutes MINUTES    stop after this time
  --until HH:MM        stop at this local time
  --out OUT            output folder
  --mode {fast,safe}   fast: expose while downloading. safe: one thing at a time, for cameras that
                       do not like it
  --filter FILTER      name of the filter (default: the one selected in the wheel)
  --ra RA              true centre in degrees, if you know it from plate solving
  --dec DEC
  --focal FOCAL        focal length in mm, if the telescope does not say it
  --pixel PIXEL        pixel size in micron, if the camera does not say it
  --bayer BAYER        colour mosaic, if the camera does not say it (RGGB, GRBG...)
```

</details>

## Make it work with your setup

**What you need.** An Alpaca camera. The mount must already be pointing and tracking: this script only takes frames.

| Your situation | What to do |
|---|---|
| The telescope is not found | write its address: `--host 192.168.1.40 --port 32323`. The port is in the app or in the driver settings |
| Your camera is not a Seestar | start with `--mode safe --count 5`, then `--mode fast --count 10`. If fast gives errors or repeated frames, stay with safe |
| You have an equatorial mount or a wedge | longer exposures are possible: find yours with [exposure-test](../exposure-test) and write it in `--exposure` |
| You have an alt-az mount | stay between 10 and 30 seconds: beyond that the field rotates inside the frame |
| Your telescope does not declare its optics | add `--focal 400 --pixel 3.76 --bayer RGGB` with your numbers: Siril and the other tools need them in the files |
| You have no filter wheel | ignore `--filter`; to have the name in the files write it in the folder name |

**How you know that it works.** The last line tells you how long the shutter was open. Then open one frame in Siril: stars must be round, and the header must contain your focal length.

Try `--mode fast` with ten frames first. If your camera refuses to expose during the download, `--mode safe` works in the classic way. `--focal` and `--pixel` fill the header when the telescope does not declare them. No package to install: only Python.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

The technique has been working for days on my Seestar S50. This tidied version was tested with the pretend telescope of this collection (`tests/fake_telescope.py`): the first time, start with a short series.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
