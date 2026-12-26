![cover-crop](../../docs/covers/cover-crop.png)

# cover-crop

*[Leggi in italiano](README.it.md)*

**Cuts the ragged borders of the stack, and only those.**

## Why it is useful

With an alt-az telescope the field rotates during the night: the corners of the stack are made of few frames and are full of noise. If they stay, gradient removal and automatic stretch go wrong on the whole picture. Doing it by eye is easy for one picture, not for fifty.

## How it works

1. **Measure the grain** - in small squares, looking at the difference between neighbouring pixels.
2. **Compare with the centre** - which is always the best covered part.
3. **Do not be fooled by the stars** - a bad area surrounded by good ones is a bright star, not a hole.
4. **Find the largest rectangle** - with a classic algorithm, explained in the code.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python cover_crop.py stack.fit                      # x y width height, ready for Siril
python cover_crop.py stack.fit --save cropped.fit
```

<details>
<summary>All the options</summary>

```text
usage: cover_crop.py [-h] [--limit LIMIT] [--save SAVE] stack

Find the well covered rectangle of a stack.

positional arguments:
  stack

options:
  -h, --help     show this help message and exit
  --limit LIMIT  noise allowed, compared with the centre (default 1.6; 2.5-3.3 for many nights or
                 mosaics)
  --save SAVE    write the cropped stack in this new file
```

</details>

## Make it work with your setup

**What you need.** A linear stack in FITS, before removing the gradient.

| Your situation | What to do |
|---|---|
| Equatorial mount, always the same framing | you probably do not need it: the borders are already good |
| Alt-az mount, one night | the default is made for you |
| Many nights or mosaic | `--limit 2.5`, up to 3.3 |
| It cuts too much | raise `--limit` by 0.3 at a time; too little: lower it |

**How you know that it works.** Open the cropped picture with a strong stretch: the grain must be the same in the centre and in the corners.

Any linear stack in FITS. `--limit` decides how severe it is: 1.6 for one night, 2.5-3.3 for mosaics.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real stacks and on an invented one with a known answer. The yellow frame on the cover is its result.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
