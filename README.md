![smart-telescope-scripts](docs/covers/collection.png)

# smart-telescope-scripts

*[Leggi in italiano](README.it.md)*

**32 small programs to get more out of a smart telescope.** Written for a Seestar S50, designed to be used with other telescopes as well.

A smart telescope is wonderful because it does everything by itself. After a few months, though, you start asking questions: can I waste less time between one frame and the next? How dark is my sky? Which filter is better? These scripts are my answers, collected in one season of nights and tidied up so that others can use them, read them and change them.

## Why you might like them

- **One tool, one job.** Every script works alone. Take only what you need.
- **Made to be read.** The comments explain above all *why* a thing is done that way, often because the simple way did not work.
- **They do not touch your originals.** Frames are only read; the results go somewhere else.
- **Not tied to one brand.** Capture speaks [ASCOM Alpaca](https://ascom-standards.org), an open standard. Everything else works on ordinary FITS files and photos.
- **Used for real.** They come from the scripts that run my nights: Seestar S50, N.I.N.A., Siril 1.4, a Windows computer and a Mac. While tidying them up I tested them again, and every page says how.
- **Made for your setup too.** Every page has a table, *Make it work with your setup*, and the [setup card](SETUP.md) collects the numbers you need.

## The tools

### 1. Capture

Command the telescope and use every minute of the night.

| | |
|---|---|
| [**find-telescope**](1-capture/find-telescope/) | Who is there? Finds the telescope on your network and shows what it can do. |
| [**fast-capture**](1-capture/fast-capture/) | Exposes the next frame while it is still downloading the last one. |
| [**star-focus**](1-capture/star-focus/) | Focus on real stars, with the filter you are really using. |
| [**exposure-test**](1-capture/exposure-test/) | 10, 20 or 30 seconds? Let the sky answer, not the forums. |
| [**night-session**](1-capture/night-session/) | A whole night on its own, from a small text file. |
| [**alpaca-bridge**](1-capture/alpaca-bridge/) | Control the telescope in the field from the sofa. |

### 2. Live

See and share the picture while it grows.

| | |
|---|---|
| [**live-stack**](2-live/live-stack/) | Watch the picture grow while the telescope is working. |
| [**publish-page**](2-live/publish-page/) | Your night online for friends, free and without a server. |

### 3. Prepare

Tidy up, choose the good frames, clean them.

| | |
|---|---|
| [**night-inventory**](3-prepare/night-inventory/) | How many hours do I really have on that nebula? |
| [**sort-frames**](3-prepare/sort-frames/) | Same names, same folders, same header for every program. |
| [**prepare-night**](3-prepare/prepare-night/) | Out the bad frames, off the defects of the sensor. Even without darks. |

### 4. Process

From the frames to the finished picture.

| | |
|---|---|
| [**siril-stack**](4-process/siril-stack/) | From a folder of frames to a finished picture, with one command. |
| [**siril-catalogs**](4-process/siril-catalogs/) | Star catalogues on your disk: Siril works even without internet. |
| [**cover-crop**](4-process/cover-crop/) | Cuts the ragged borders of the stack, and only those. |
| [**siril-starless**](4-process/siril-starless/) | Stars on one side, nebula on the other: each with its own stretch. |
| [**starless-finish**](4-process/starless-finish/) | The finishing touch, always done in the same way. |
| [**gentle-nebula**](4-process/gentle-nebula/) | Keep your natural photo. Add only the light of the nebula. |
| [**local-contrast**](4-process/local-contrast/) | More depth in the nebula, no black rings around the stars. |
| [**gimp-nebula**](4-process/gimp-nebula/) | An automatic GIMP retouch, that you can still open and change. |
| [**job-queue**](4-process/job-queue/) | Long jobs all night long, one after the other, without babysitting. |
| [**windows-autopilot**](4-process/windows-autopilot/) | Presses the buttons of the programs that only have buttons. |

### 5. Measure

Numbers to understand what to improve.

| | |
|---|---|
| [**night-report**](5-measure/night-report/) | The medical chart of a night, frame by frame. |
| [**stack-quality**](5-measure/stack-quality/) | Which stack is really better? Numbers instead of opinions. |
| [**sky-brightness**](5-measure/sky-brightness/) | How dark is my sky? The telescope itself is the meter. |
| [**sensor-gain**](5-measure/sensor-gain/) | How many electrons is one unit of my camera? |

### 6. Present

Compare and show the results.

| | |
|---|---|
| [**align-pictures**](6-present/align-pictures/) | Two photos of the same object, exactly one on top of the other. |
| [**caption-photo**](6-present/caption-photo/) | Name and technical data under the photo, not on top of it. |

### 7. Sky

Planets, eclipses, the Moon, the clouds.

| | |
|---|---|
| [**planet-planner**](7-sky/planet-planner/) | When is it worth pointing at a planet, and how big will it be. |
| [**eclipse-calculator**](7-sky/eclipse-calculator/) | The solar eclipse minute by minute, from your garden. |
| [**moon-sites**](7-sky/moon-sites/) | The Apollo landing sites on YOUR photo of the Moon. |
| [**allsky-timelapse**](7-sky/allsky-timelapse/) | A clean timelapse from the all-sky camera, without flashes. |
| [**cloud-map**](7-sky/cloud-map/) | The real clouds above your area, updated every ten minutes. |

## Start here

```bash
git clone https://github.com/dinobaldi/smart-telescope-scripts.git
cd smart-telescope-scripts
pip install -r requirements.txt
```

Python 3.9 or later. The capture scripts need no packages at all, so they also run on a small computer next to the telescope.

**No telescope at hand, or is it raining?** There is a pretend one:

```bash
python tests/fake_telescope.py --port 32323
# in another window
python 1-capture/fast-capture/fast_capture.py --host 127.0.0.1 --port 32323 --count 5 --exposure 2 --out test
```

### A typical evening

```bash
python 1-capture/find-telescope/find_telescope.py
python 1-capture/star-focus/star_focus.py --exposure 10
python 1-capture/fast-capture/fast_capture.py --object "M 42" --exposure 10 --minutes 90 --out frames
python 2-live/live-stack/live_stack.py frames --out live            # in another window, meanwhile
python 3-prepare/prepare-night/prepare_night.py frames --out clean
python 4-process/siril-stack/siril_stack.py clean --out result
```

## With which telescopes?

| You have | What works |
|---|---|
| Seestar, or any telescope with Alpaca | everything |
| DWARF | groups 2-7 on its FITS files; group 1 only through an Alpaca driver made by the community |
| Another smart telescope without Alpaca | groups 2-7, if it saves FITS files |
| A traditional telescope | groups 2-7; group 1 with Alpaca drivers, `night-session` with N.I.N.A. |
| Only a camera or a phone | `align-pictures`, `caption-photo`, `local-contrast`, `gimp-nebula` and group 7 |

Start from the [card of your setup](SETUP.md): ten minutes to write down focal length, pixels, filters and addresses, then every page tells you where to use them.

I only own a Seestar S50: if you try them with something else, let me know how it goes. When the header of your files lacks some data, `--focal`, `--pixel` and `--bayer` fill the gap.

## If you are learning Python

Read them in this order, from the easiest:

1. `night_inventory.py` - files, dictionaries, dates
2. `find_telescope.py` and `common/alpaca.py` - talking to a device over the network
3. `common/stars.py` - images as arrays of numbers: noise, stars, alignment
4. `live_stack.py` - putting the pieces together
5. `fast_capture.py` - doing two things at the same time

The shared parts are in [`common/`](common), the automatic tests in [`tests/`](tests).

## Good to know

- A FITS file often contains the **coordinates of your house**. Think about it before publishing raw frames.
- **Never point at the Sun** without a certified solar filter in front of the lens.
- An automatic night moves motors: the first time stay close, and check that nothing (dew shield, filter, cable) can get stuck.
- The software comes with no warranty, see [LICENSE](LICENSE).

---

Author: **Dino Baldi** · MIT license

Seestar, DWARF, N.I.N.A., Siril, StarNet, GraXpert and GIMP belong to their respective owners. This is an independent project.
