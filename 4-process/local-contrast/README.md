![local-contrast](../../docs/covers/local-contrast.png)

# local-contrast

*[Leggi in italiano](README.it.md)*

**More depth in the nebula, no black rings around the stars.**

## Why it is useful

The "clarity" slider of photo programs is not made for the sky: it draws a dark ring around each star and brings out the grain of the background. This one measures the contrast on a copy without stars and applies it only on the nebula.

## How it works

1. **Remove the stars** - from a working copy, with a morphological opening.
2. **Find the nebula** - and build a soft mask.
3. **Work at two scales** - large clouds and thin filaments.
4. **Calm the sky** - the grain becomes softer, the small stars stay.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python local_contrast.py photo.tif --compare
python local_contrast.py photo.tif --amount 0.6
```

<details>
<summary>All the options</summary>

```text
usage: local_contrast.py [-h] [--amount AMOUNT] [--star-size STAR_SIZE] [--compare]
                         photos [photos ...]

Local contrast for nebulae and galaxies, safe for the stars.

positional arguments:
  photos

options:
  -h, --help            show this help message and exit
  --amount AMOUNT       0 = nothing, 1 = normal, 1.5 = a lot
  --star-size STAR_SIZE
                        diameter in pixels of the stars to protect (default 11, more for long
                        focal lengths)
  --compare             also save a before/after picture
```

</details>

## Make it work with your setup

**What you need.** One finished picture, in TIFF if possible.

| Your situation | What to do |
|---|---|
| Long focal length or large stars | measure the diameter of a medium star in pixels and write it in `--star-size` (odd number) |
| Short focal length, tiny stars | lower it to 7 |
| Noisy picture | `--amount 0.6` |
| Galaxies | try `--amount 0.5`: the core burns easily |

**How you know that it works.** `--compare` puts before and after side by side: look for dark rings around the stars. If you see them, raise `--star-size`.

Any finished picture, also of galaxies. With long focal lengths the stars are larger: raise `--star-size`.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real pictures. On the cover: before and after, NGC 281.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
