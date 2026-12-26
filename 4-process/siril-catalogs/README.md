![siril-catalogs](../../docs/covers/siril-catalogs.png)

# siril-catalogs

*[Leggi in italiano](README.it.md)*

**Star catalogues on your disk: Siril works even without internet.**

## Why it is useful

Plate solving and colour calibration ask remote servers for the stars. They are free services, sometimes slow or closed: the evening I wrote this page the main archive was down. With the official Siril catalogues on your disk the problem is gone.

## How it works

1. **Ask Zenodo for the list** - the public archive where the Siril team publishes them.
2. **Resume** - an interrupted download starts again from where it was.
3. **Check** - the fingerprint (SHA-256) of each file, before using it.

## Quick start

Nothing to install.

```bash
python siril_catalogs.py D:/Catalogs --list
python siril_catalogs.py D:/Catalogs --what stars
```

<details>
<summary>All the options</summary>

```text
usage: siril_catalogs.py [-h] [--what {stars,colour,all}] [--list] folder

Download the Gaia catalogues for Siril 1.4.

positional arguments:
  folder

options:
  -h, --help            show this help message and exit
  --what {stars,colour,all}
  --list                show names and sizes, download nothing
```

</details>

## Make it work with your setup

**What you need.** Free disk: a couple of GB for `stars`, much more for `colour`.

| Your situation | What to do |
|---|---|
| You only want offline plate solving | `--what stars` |
| You want SPCC colours without internet | `--what all` |
| The disk is on another computer | download once, copy the folder: the files are the same for every system |
| You use Siril by hand | write the two paths in the Siril preferences, where the local Gaia catalogues are asked for |

**How you know that it works.** Run siril-stack with `--catalog folder` and `--sensor`: with the `colour` catalogue the last line says "Colour: SPCC".

It does not depend on the telescope. `stars` is enough for almost everybody.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

I have used these catalogues for days, downloaded with the script from which this one comes. With this version I tested the list on the real archive, on macOS and Windows, but I did not repeat the complete download.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
