![night-inventory](../../docs/covers/night-inventory.png)

# night-inventory

*[Leggi in italiano](README.it.md)*

**How many hours do I really have on that nebula?**

## Why it is useful

After a season the frames are scattered over many folders. This table tells you which object deserves another night, and which column to be ashamed of: `used_percent` is the part of the time in which the shutter was really open.

## How it works

1. **Read only the headers** - hundreds of frames in a few seconds.
2. **Assign the right night** - the frames after midnight belong to the evening before.
3. **Ignore the duplicates** - the same frame in two folders counts once.

## Quick start

Nothing to install.

```bash
python night_inventory.py "E:/Astronomy"
python night_inventory.py frames --by object --csv inventory.csv
```

<details>
<summary>All the options</summary>

```text
usage: night_inventory.py [-h] [--by {night,object,total}] [--csv CSV] folders [folders ...]

List nights, frames and hours in folders of FITS files.

positional arguments:
  folders

options:
  -h, --help            show this help message and exit
  --by {night,object,total}
                        level of detail
  --csv CSV             write the table also in this file
```

</details>

## Make it work with your setup

**What you need.** Your folders of FITS frames, as they are.

| Your situation | What to do |
|---|---|
| Your archive is spread over several disks | write all the folders one after the other |
| The same object has two names | run [sort-frames](../sort-frames) first, or correct the name in your capture program |
| Your program does not write OBJECT in the header | those frames appear under `?`: keep one folder per object and launch it on one folder at a time |

**How you know that it works.** The number of frames of one night you remember well is right.

Any program that writes standard FITS. No package to install.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on 1364 real frames.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
