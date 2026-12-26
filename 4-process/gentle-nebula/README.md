![gentle-nebula](../../docs/covers/gentle-nebula.png)

# gentle-nebula

*[Leggi in italiano](README.it.md)*

**Keep your natural photo. Add only the light of the nebula.**

## Why it is useful

Sometimes the picture is already fine and you only want the nebula to be less shy. Stretching everything again would wake up the noise and swell the stars. Here you add light, and only where there is a signal.

## How it works

1. **Fill the holes** - left by StarNet where the stars were.
2. **Clean by scales** - details of 1, 2, 4, 8, 16 pixels, each compared with the local noise.
3. **Start gently** - below the noise nothing is added, then more and more.
4. **Respect the corners** - where there are few frames the effect fades.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python gentle_nebula.py final.tif starless_base.fit --out gentle
python gentle_nebula.py final.tif starless_base.fit --out gentle --amount 0.5
```

<details>
<summary>All the options</summary>

```text
usage: gentle_nebula.py [-h] --out OUT [--amount AMOUNT] [--threshold THRESHOLD] photo starless

Add the cleaned light of a starless nebula to a finished photo.

positional arguments:
  photo                 the finished picture (16 bit TIFF is best)
  starless              linear FITS without stars, from the same stack

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension
  --amount AMOUNT       how much light to add, 0-1 (default 0.35)
  --threshold THRESHOLD
                        severity of the noise cleaning (default 3)
```

</details>

## Make it work with your setup

**What you need.** A finished photo you like, and the linear starless file of the same stack.

| Your situation | What to do |
|---|---|
| The two sizes are different | use files from the same process, before any crop |
| Noisy stack | raise `--threshold` to 4 or 5 |
| Very faint nebula | raise `--amount` slowly, 0.1 at a time |
| Another telescope or camera | nothing to change: noise and scale are measured on your picture |

**How you know that it works.** Alternate the two pictures quickly: you must see the nebula light up, not the sky.

Photo and starless file must come from the same stack (same size). It works out by itself if one of the two is upside down.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on a real picture.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
