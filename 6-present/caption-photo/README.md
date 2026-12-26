![caption-photo](../../docs/covers/caption-photo.png)

# caption-photo

*[Leggi in italiano](README.it.md)*

**Name and technical data under the photo, not on top of it.**

## Why it is useful

Whoever looks at your picture wants to know what it is and how it was taken. The data are already in the stack: this script writes them on a band below the photo and in the properties of the file. And it does not tell the world where you live: the header of a stack often contains the exact position of your garden.

## How it works

1. **Read the stack** - object, filter, number of frames, date.
2. **Add a band** - without covering a single pixel of sky.
3. **Write the EXIF** - author and copyright.
4. **Protect the address** - position only with `--gps`, and the old metadata are dropped.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python caption_photo.py photo.jpg --stack stack.fit --author "Your Name"
python caption_photo.py photo.jpg --object "M 42" --details "80 mm, 2 h" --author "Your Name"
```

<details>
<summary>All the options</summary>

```text
usage: caption_photo.py [-h] --author AUTHOR [--stack STACK] [--object OBJECT] [--details DETAILS]
                        [--note NOTE] [--out OUT] [--gps]
                        photo

Caption and metadata for an astronomy photo.

positional arguments:
  photo

options:
  -h, --help         show this help message and exit
  --author AUTHOR
  --stack STACK      FITS file of the stack: object, exposure and date are read from here
  --object OBJECT    name to write, instead of the one in the stack
  --details DETAILS  technical data, instead of those in the stack
  --note NOTE        small text at the bottom right, e.g. the programs used
  --out OUT          output file (default: photo_caption.jpg)
  --gps              write the exact position of the site in the file
```

</details>

## Make it work with your setup

**What you need.** A photo, and if possible the FITS stack from which it was born.

| Your situation | What to do |
|---|---|
| Your name | `--author` |
| Your stacking program writes few data | write them yourself with `--details "80 mm refractor, 2 h, L-eXtreme"` |
| Programs used | `--note` |
| You want the position in the file | `--gps`, only for private copies |

**How you know that it works.** Read the band under the photo: hours and frames must be those of your night.

Any photo. Without a FITS write the data by hand.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on real pictures, checking that no position ends up in the file.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
