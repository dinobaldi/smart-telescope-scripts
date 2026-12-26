![align-pictures](../../docs/covers/align-pictures.png)

# align-pictures

*[Leggi in italiano](README.it.md)*

**Two photos of the same object, exactly one on top of the other.**

## Why it is useful

To compare two processings, two telescopes or two years you must first overlap them. Here size, rotation and even mirroring do not matter: the triangles drawn by the stars are the same. The blinking GIF is also the way in which people look for supernovae.

## How it works

1. **Find the stars** - in the finished pictures: no FITS needed.
2. **Compare the triangles** - their shape does not change with rotation and size.
3. **Vote** - the right transformation is the one on which most stars agree.
4. **Refine** - with hundreds of stars, to a fraction of a pixel.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python align_pictures.py mine.jpg other.jpg --out compare.jpg
python align_pictures.py before.tif after.jpg --out blink.gif
```

<details>
<summary>All the options</summary>

```text
usage: align_pictures.py [-h] [--out OUT] [--aligned ALIGNED] [--height HEIGHT] first second

Align two photos of the same piece of sky on their stars.

positional arguments:
  first              this one stays still
  second             this one is moved, turned and resized

options:
  -h, --help         show this help message and exit
  --out OUT          side by side (.jpg, .png) or animation (.gif)
  --aligned ALIGNED  save the second photo in the geometry of the first
  --height HEIGHT    height of the comparison in pixels
```

</details>

## Make it work with your setup

**What you need.** Two photos with at least about thirty stars in common.

| Your situation | What to do |
|---|---|
| Different telescopes | nothing to do, but the narrower field must contain enough stars |
| Photo with a caption or a frame | crop it first: letters look like stars |
| Few stars in common | use versions with a stronger stretch |

**How you know that it works.** The number of stars in common is printed: above twenty you can trust it.

JPEG, PNG and TIFF from anywhere.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real pairs and on a rotated, reduced and mirrored picture. On the cover: M 27 processed with two programs.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
