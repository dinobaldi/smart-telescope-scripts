![cloud-map](../../docs/covers/cloud-map.png)

# cloud-map

*[Leggi in italiano](README.it.md)*

**The real clouds above your area, updated every ten minutes.**

## Why it is useful

A forecast is an opinion, a satellite picture is a fact. One look and you know whether the clear area is coming or going. At night the low clouds and the fog, the great enemies, show up in light blue above the city lights.

## How it works

1. **Ask EUMETSAT** - for the picture of the Meteosat satellite, with a public standard (WMS).
2. **Add borders and coasts** - and a circle on your area.
3. **Protect the address** - the coordinates sent are rounded to about 10 km.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python cloud_map.py --lat 41.9 --lon 12.5 --out clouds.jpg
python cloud_map.py --lat 41.9 --lon 12.5 --out clouds.jpg --every 10
```

<details>
<summary>All the options</summary>

```text
usage: cloud_map.py [-h] --lat LAT --lon LON [--size SIZE] [--pixels PIXELS] [--out OUT]
                    [--every EVERY]

Latest Meteosat picture around your site.

options:
  -h, --help       show this help message and exit
  --lat LAT
  --lon LON        east positive
  --size SIZE      side of the area in km (default 300)
  --pixels PIXELS
  --out OUT
  --every EVERY    refresh every N minutes (10 is enough: the satellite is no faster)
```

</details>

## Make it work with your setup

**What you need.** Internet, and a site seen by Meteosat (Europe, Africa, Middle East, Atlantic).

| Your situation | What to do |
|---|---|
| Your site | `--lat`, `--lon`: east positive |
| You want to see the clouds arriving from far away | `--size 1000` (kilometres) |
| You live in America, Asia or Oceania | this satellite does not see you: the address of the service and the name of the layer are at the top of the script, to be changed with those of your region |
| You want it on a wall monitor | `--every 10` and any program that shows a picture that changes |

**How you know that it works.** Coast and borders are those of your area, and the time on the picture is recent.

No telescope needed. It covers Europe, Africa and the Atlantic.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on the real service. On the cover: central Italy, on a clear evening. Pictures © EUMETSAT.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
