![gimp-nebula](../../docs/covers/gimp-nebula.png)

# gimp-nebula

*[Leggi in italiano](README.it.md)*

**An automatic GIMP retouch, that you can still open and change.**

## Why it is useful

An automatic process gives you a picture to take or leave. This one gives you a GIMP file with the layers in order: original, clean sky, nebula with its mask. Ninety per cent is done; the taste is yours.

## How it works

1. **Clean sky** - a layer with less grain.
2. **Nebula** - contrast at two scales, a curve anchored to the sky, more colour.
3. **Mask** - drawn by the nebula itself, without stars.
4. **Lighten only** - the nebula layer can add light, never take it away.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python gimp_nebula.py photo.tif
python gimp_nebula.py photo.tif --lift 0.18 --saturation 1.8
```

<details>
<summary>All the options</summary>

```text
usage: gimp_nebula.py [-h] [--out OUT] [--lift LIFT] [--contrast CONTRAST]
                      [--saturation SATURATION] [--denoise DENOISE] [--mask FROM TO] [--gimp GIMP]
                      photo

Layered GIMP retouch of a nebula photo.

positional arguments:
  photo                 finished picture, 16 bit TIFF if possible

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension (default: photo_gimp)
  --lift LIFT           light added to the faint parts (default 0.12)
  --contrast CONTRAST   local contrast (default 0.9)
  --saturation SATURATION
  --denoise DENOISE     grain removal (default 6, 0 = nearly none)
  --mask FROM TO        part of the picture that is sky, and where the effect is full (default 0.6
                        0.97)
  --gimp GIMP           path of gimp-console
```

</details>

## Make it work with your setup

**What you need.** GIMP 3 (not 2.10: the commands are different) and one finished picture.

| Your situation | What to do |
|---|---|
| GIMP is not found | `--gimp path/of/gimp-console` |
| The nebula fills the whole picture | lower the first number of `--mask`, for example `--mask 0.3 0.9`: it says how much of the picture is sky |
| Small object in a large field | raise it: `--mask 0.85 0.99` |
| Your photo is already contrasted | `--lift 0.06 --contrast 0.5` |
| You prefer to finish by hand | open the `.xcf` file and change the opacity of the layers |

**How you know that it works.** With the nebula layer switched off and on, the sky must not change.

Any finished picture. It needs [GIMP 3](https://www.gimp.org) (free). `gimp_steps.py` contains the steps: it is a good start for writing your own GIMP scripts.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real pictures with GIMP 3.2 on macOS. On the cover: before and after, NGC 281.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
