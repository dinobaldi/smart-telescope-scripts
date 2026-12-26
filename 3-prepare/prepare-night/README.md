![prepare-night](../../docs/covers/prepare-night.png)

# prepare-night

*[Leggi in italiano](README.it.md)*

**Out the bad frames, off the defects of the sensor. Even without darks.**

## Why it is useful

The best stacking program in the world cannot do miracles with trailed frames. And if you forgot the darks, the sensor leaves its fingerprint: fine stripes that no amount of hours removes. This script chooses the frames and takes the fingerprint away.

## How it works

1. **Grade every frame** - number, roundness and size of the stars, in parallel on all the cores.
2. **Relative judgement** - "out of focus" means much worse than the typical frame of that night: so it is fine for every focal length.
3. **Darks, if there are** - an average without the extremes, so the decimals are not lost.
4. **Otherwise, a trick** - in the median of many frames NOT aligned the stars vanish and the defects of the sensor stay.
5. **Explain** - `report.csv` says why each frame was discarded.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python prepare_night.py frames --report-only
python prepare_night.py frames --dark darks --out clean
```

<details>
<summary>All the options</summary>

```text
usage: prepare_night.py [-h] [--dark DARK] [--out OUT] [--object OBJECT] [--no-calibration]
                        [--report-only] [--min-stars MIN_STARS] [--max-elongation MAX_ELONGATION]
                        [--max-radius MAX_RADIUS] [--bayer BAYER] [--jobs JOBS]
                        frames

Select the good frames and remove the defects of the sensor.

positional arguments:
  frames                folder with the light frames

options:
  -h, --help            show this help message and exit
  --dark DARK           folder with the darks (same exposure)
  --out OUT             folder for the good frames
  --object OBJECT       use only the frames of this object
  --no-calibration      only select: for frames already calibrated by the telescope
  --report-only         only write the report
  --min-stars MIN_STARS
  --max-elongation MAX_ELONGATION
  --max-radius MAX_RADIUS
                        default: 1.6 times the median of the night
  --bayer BAYER         colour mosaic, if missing or wrong in the files
  --jobs JOBS           parallel processes (default: all the cores but two)
```

</details>

## Make it work with your setup

**What you need.** The frames of one night with one filter and one exposure. Darks are welcome but not necessary.

| Your situation | What to do |
|---|---|
| Frames saved by the Seestar app | `--no-calibration`: they are already dark-subtracted |
| You have darks | `--dark folder`: same exposure, same gain, similar temperature |
| No darks | nothing to do, but the telescope must have moved a little between the frames (dithering, or a mount that drifts) |
| Very precise mount that does not drift | you do need darks: otherwise the nebula would end up in the sensor pattern |
| Long focal length or few stars | lower `--min-stars` |
| Everything is trailed | raise `--max-elongation` by 0.1 at a time |
| Your FITS files do not say the colour mosaic, or the colours are crazy | try `--bayer RGGB`, `GRBG`, `GBRG`, `BGGR`: one of the four is right, and the choice is the same for ever |

**How you know that it works.** Start with `--report-only`, open three rejected frames and check that you agree. Then let it work.

Any raw frame, colour or mono. **The frames saved by the Seestar app are already dark-subtracted: use `--no-calibration`.** With long focal lengths raise `--max-elongation` a little if everything is rejected.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on two real nights, with and without darks. In the second it rejected 59 frames out of 92: I looked at a sample, they were clouds.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
