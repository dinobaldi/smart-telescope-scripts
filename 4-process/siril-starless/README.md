![siril-starless](../../docs/covers/siril-starless.png)

# siril-starless

*[Leggi in italiano](README.it.md)*

**Stars on one side, nebula on the other: each with its own stretch.**

## Why it is useful

A faint nebula wants a strong stretch, but then the stars become snowballs. By separating them you no longer have to choose. For dual-band filters there is also the HOO palette, with hydrogen in red and oxygen in blue-green.

## How it works

1. **Separate** - with StarNet, called by Siril.
2. **Stretch** - the two pictures with different curves.
3. **Recombine** - with the "screen" formula, that never burns the whites.

## Quick start

Nothing to install.

```bash
python siril_starless.py cleaned.fit --out variants --starnet /path/to/starnet2
python siril_starless.py cleaned.fit --out variants --versions nebula hoo
```

<details>
<summary>All the options</summary>

```text
usage: siril_starless.py [-h] --out OUT
                         [--versions {natural,nebula,hoo} [{natural,nebula,hoo} ...]]
                         [--starnet STARNET] [--calibrate] [--sky SKY] [--dry-run] [--siril SIRIL]
                         [--catalog CATALOG] [--sensor SENSOR] [--filter FILTER] [--memory MEMORY]
                         [--cpu CPU]
                         stack

Starless versions of a linear stack, with Siril and StarNet.

positional arguments:
  stack                 linear stack, gradient already removed (cleaned.fit of siril_stack.py)

options:
  -h, --help            show this help message and exit
  --out OUT
  --versions {natural,nebula,hoo} [{natural,nebula,hoo} ...]
  --starnet STARNET     path of the StarNet program, if not already set in Siril
  --calibrate           also calibrate the colours (best with --catalog, --sensor and --filter)
  --sky SKY             brightness of the sky (default 0.20)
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

**What you need.** Siril 1.4, StarNet, and the linear stack without gradient (`cleaned.fit` of siril-stack is perfect).

| Your situation | What to do |
|---|---|
| StarNet not yet known to Siril | `--starnet path/of/starnet2`, or set it once in the Siril preferences |
| Dual-band filter (LP, L-eXtreme, SV220...) | add `hoo` to `--versions` |
| Normal or IR-cut filter | use only `natural` and `nebula`: without the oxygen line HOO would be invented |
| The colours are not calibrated yet | `--calibrate --catalog folder --sensor "..." --filter "..."`, with the same names used in siril-stack |
| Light-polluted sky | lower `--sky` (0.12-0.15): a dark background hides the gradient that is left |
| Galaxies and clusters | there is little to gain: here the stars are part of the subject |

**How you know that it works.** Open `starless_base.fit`: no stars, and no dark holes in their place.

Any linear stack. `hoo` makes sense only with a dual-band filter (H-alpha + OIII).

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

With Siril 1.4.5 and StarNet 2 on Windows, all the three versions, on a real stack of NGC 281. With the internet archive of the colours closed, it went on by itself.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
