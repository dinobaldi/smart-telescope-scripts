![siril-stack](../../docs/covers/siril-stack.png)

# siril-stack

*[Leggi in italiano](README.it.md)*

**From a folder of frames to a finished picture, with one command.**

## Why it is useful

[Siril](https://siril.org) is free and excellent, but doing the same twenty clicks for every object is boring, and you never remember the settings. Here the recipe is written once. When a step fails there is always a plan B, so you can leave it alone for the night.

## How it works

1. **Choose how to align** - on the stars for one night, on the sky coordinates for many nights or mosaics.
2. **Stack** - the best frames weigh more, satellites are rejected.
3. **Clean** - with GraXpert if you have it, otherwise with Siril.
4. **Calibrate the colours** - SPCC, then PCC, then nothing: the first that works.
5. **Leave the scripts** - the `.ssf` files stay in the work folder: open them, they are a good lesson.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python siril_stack.py clean --out result
python siril_stack.py night1 night2 --out result          # many nights
python siril_stack.py clean --out result --dry-run        # only write the Siril scripts
```

<details>
<summary>All the options</summary>

```text
usage: siril_stack.py [-h] --out OUT [--dark DARK] [--flat FLAT] [--align {auto,stars,sky}]
                      [--mosaic] [--mono] [--keep KEEP] [--crop CROP] [--graxpert GRAXPERT]
                      [--no-gpu] [--brightness BRIGHTNESS] [--saturation SATURATION] [--keep-work]
                      [--dry-run] [--siril SIRIL] [--catalog CATALOG] [--sensor SENSOR]
                      [--filter FILTER] [--memory MEMORY] [--cpu CPU]
                      frames [frames ...]

Stack and process a folder of frames with Siril 1.4.

positional arguments:
  frames                one or more folders of light frames (one per night, for example)

options:
  -h, --help            show this help message and exit
  --out OUT             folder for the results
  --dark DARK           master dark (a FITS file, not a folder)
  --flat FLAT           master flat
  --align {auto,stars,sky}
                        stars = one night; sky = many nights or mosaics (default: auto)
  --mosaic              keep the whole canvas
  --mono                monochrome camera
  --keep KEEP           best frames to keep, in % (default 90)
  --crop CROP           noise limit for the borders, 0 = never (default: automatic)
  --graxpert GRAXPERT   path of GraXpert, if you want to use it
  --no-gpu              GraXpert on the processor (graphics card busy or missing)
  --brightness BRIGHTNESS
                        brightness of the sky (default 0.12)
  --saturation SATURATION
  --keep-work           do not delete the intermediate frames
  --dry-run             write the Siril scripts without running them
  --siril SIRIL         path of siril-cli, if not in the usual place
  --catalog CATALOG     folder with the Gaia catalogues (see siril_catalogs.py)
  --sensor SENSOR       for SPCC, e.g. "ZWO Seestar S50" (names: command spcc_list in Siril)
  --filter FILTER       for SPCC, e.g. "UV/IR Block" or "ZWO Seestar LP"
  --memory MEMORY       part of the free memory for Siril (default 0.5)
  --cpu CPU             cores for Siril (default: all but two, so you can still use the computer)
```

</details>

## Make it work with your setup

**What you need.** Siril 1.4. For the best colours, also the catalogues of [siril-catalogs](../siril-catalogs).

| Your situation | What to do |
|---|---|
| Your camera is not a Seestar | write `spcc_list oscsensor` in the Siril console, find your sensor and copy the name exactly in `--sensor` |
| Your filter | `spcc_list oscfilter` gives the names for `--filter`. No filter: leave it out |
| Your camera is not in the list | leave `--sensor` out: the colours are calibrated with PCC, that needs no name. With `--catalog` it works offline too |
| Monochrome camera | `--mono`, one filter at a time |
| You have master dark and master flat | `--dark master_dark.fit --flat master_flat.fit` |
| Many nights, or framing that changes | give one folder per night: the alignment on the sky is chosen by itself. The frames need approximate coordinates, focal length and pixel size in the header |
| Mosaic | `--mosaic` |
| GraXpert installed | `--graxpert path`; add `--no-gpu` if the graphics card is small or busy |
| Weak computer | `--cpu 4 --memory 0.3`, and keep about 100 MB of free disk for every frame. Siril remembers the memory setting: change it back in its preferences if you want |
| Siril in an unusual place | `--siril path/of/siril-cli` |

**How you know that it works.** Try twenty frames first: it takes few minutes. At the end the script says which method calibrated the colours: SPCC is the best.

Every camera that Siril can read. For the best colours tell it your sensor and filter, e.g. `--sensor "ZWO Seestar S50" --filter "ZWO Seestar LP"` (the names are listed by the Siril command `spcc_list`), with the catalogues of [siril-catalogs](../siril-catalogs).

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

With Siril 1.4.5 on Windows, on real frames of my Seestar: one night (with GraXpert 3.1), two nights a year apart aligned on the sky, and a mosaic of M 42. The picture on the cover is the first of the three: 20 frames of 20 seconds, not even seven minutes of light. Colours calibrated with SPCC and with PCC from the local catalogue.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
