![starless-finish](../../docs/covers/starless-finish.png)

# starless-finish

*[Leggi in italiano](README.it.md)*

**The finishing touch, always done in the same way.**

## Why it is useful

It takes the two linear files of [siril-starless](../siril-starless) and does in a few seconds what takes an evening of masks and layers. The idea behind it is simple: decide where the nebula is, and treat sky and nebula in different ways.

## How it works

1. **Flatten** - a smooth surface fitted only on the sky.
2. **Map the nebula** - 0 = sky, 1 = nebula: every following step uses it.
3. **Denoise** - the colour a lot, the light little, the nebula hardly at all.
4. **Stretch** - the sky lands exactly at the brightness you ask for.
5. **Repair the stars** - the small rings left by StarNet are closed.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python starless_finish.py starless_base.fit starmask_base.fit --out final
python starless_finish.py starless_base.fit starmask_base.fit --out final --sky 0.10 --strength 1.3
```

<details>
<summary>All the options</summary>

```text
usage: starless_finish.py [-h] --out OUT [--sky SKY] [--strength STRENGTH]
                          [--trim TOP BOTTOM LEFT RIGHT]
                          starless stars

Combine a starless nebula and its stars into a finished picture.

positional arguments:
  starless              linear FITS without stars
  stars                 linear FITS with only the stars

options:
  -h, --help            show this help message and exit
  --out OUT             output name without extension (.tif and .jpg are written)
  --sky SKY             brightness of the sky, 0-1 (default 0.13)
  --strength STRENGTH   more than 1 = stronger stretch
  --trim TOP BOTTOM LEFT RIGHT
                        pixels to cut from the borders, where few frames overlap
```

</details>

## Make it work with your setup

**What you need.** Two linear FITS of the same size: one without stars, one with only the stars.

| Your situation | What to do |
|---|---|
| You use another star remover | fine, provided that the files are linear: not stretched |
| Your sky is brighter or darker | `--sky` is the brightness you want, not the one you have |
| Short total exposure (less than one hour) | the stretch softens by itself; if you still see grain, `--strength 0.8` |
| Long total exposure | `--strength 1.2` or more |
| Bad borders | `--trim top bottom left right`, in pixels |

**How you know that it works.** The sky must have the same colour everywhere, and around the bright stars there must be no rings.

Any starless/stars pair in linear FITS, also made by other programs.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real stacks, from four minutes to several hours of light. With little light the stretch becomes softer by itself: with four minutes the first version showed more grain than nebula.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
