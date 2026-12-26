![sort-frames](../../docs/covers/sort-frames.png)

# sort-frames

*[Leggi in italiano](README.it.md)*

**Same names, same folders, same header for every program.**

## Why it is useful

Frames of the same nebula taken with two programs have different names, and sometimes describe the same colour mosaic in two ways. Stacked together they can give a green or purple picture. Here they become all alike.

## How it works

1. **Copy, never move** - the originals stay where they are, and nothing is overwritten.
2. **Tidy names** - `ngc281` and `NGC_281` become `NGC 281`.
3. **One colour dialect** - the mosaic is described in one way. The pixels do not change by one unit.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python sort_frames.py download --out sorted --dry-run      # look first
python sort_frames.py download --out sorted
```

<details>
<summary>All the options</summary>

```text
usage: sort_frames.py [-h] --out OUT [--dry-run] [--rename-filter OLD=NEW]
                      [--bayer {RGGB,BGGR,GRBG,GBRG}]
                      folder

Copy frames into a tidy tree with uniform names and headers.

positional arguments:
  folder

options:
  -h, --help            show this help message and exit
  --out OUT             where to put the tidy copies
  --dry-run             show what would happen, write nothing
  --rename-filter OLD=NEW
                        can be repeated, e.g. --rename-filter IR=IRCUT
  --bayer {RGGB,BGGR,GRBG,GBRG}
                        write the mosaic in this form (default: the real one, without offsets)
```

</details>

## Make it work with your setup

**What you need.** Frames from one or more programs, and free space for a copy.

| Your situation | What to do |
|---|---|
| Your filters have two different names | `--rename-filter "IR=IRCUT"`, also several times |
| Your old colour pictures came out green or purple | find the right mosaic with one frame, then `--bayer RGGB` (or another) for everything |
| Different names or folders | the function that builds the name is a few lines long and is commented: change it as you like |

**How you know that it works.** `--dry-run` prints the new names. After the copy, stack ten frames: the colours must be normal.

Any FITS with a date. `--rename-filter OLD=NEW` uses the names you like.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on 92 real frames, comparing the pixels before and after.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
