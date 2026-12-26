# The card of your setup

*[Leggi in italiano](SETUP.it.md)*

I wrote these scripts for my telescope: a Seestar S50, with N.I.N.A. for the automatic nights and Siril for the processing. Yours is different, and that is fine. Everything that changes from one setup to another is an **option** of the command line, or a line of the plan of [night-session](1-capture/night-session): you do not have to touch the code.

Spend ten minutes filling in this card, once. Then every page of the collection has a table, *Make it work with your setup*, that tells you where to write these numbers.

| What | My Seestar S50 | Yours | How to find it | Where it is used |
|---|---|---|---|---|
| Focal length (mm) | 250 | | written on the tube; multiply by the reducer or the Barlow | `--focal` |
| Pixel size (micron) | 2.9 | | data sheet of the sensor; double it in bin 2 | `--pixel` |
| Colour mosaic | GRBG in the app files | | header of a FITS (`BAYERPAT`), or try the four of them | `--bayer` |
| Name of the sensor in Siril | ZWO Seestar S50 | | `spcc_list oscsensor` in the Siril console | `--sensor` |
| Name of the filter in Siril | ZWO Seestar LP | | `spcc_list oscfilter` | `--filter` of siril-stack |
| Order of the filters | 0 = closed, 1 = IR-cut, 2 = LP | | [find-telescope](1-capture/find-telescope) | plan of night-session |
| Address and Alpaca port | found by itself, 32323 | | [find-telescope](1-capture/find-telescope), or the app | `--host`, `--port` |
| Focuser: usual position and step | about 1600, step 30 | | [star-focus](1-capture/star-focus): start with 1% of the travel | `--start`, `--step` |
| Mount | alt-az, or equatorial with a wedge | | | length of the exposures |
| Best exposure | 10-20 s | | [exposure-test](1-capture/exposure-test) | `--exposure` |
| Are the frames already dark-subtracted? | yes from the app, no from N.I.N.A. | | a raw dark has a level well above zero | `--dark` or `--no-calibration` |
| Latitude and longitude | | | any map; east is positive | `--lat`, `--lon` |

## Check the first number: the scale

    arcseconds per pixel = 206.265 x pixel size (micron) / focal length (mm)

For the Seestar S50: 206.265 x 2.9 / 250 = 2.39. Plate solve one of your frames in Siril and compare: if the two values differ by more than a few per cent, one of your numbers is wrong (often a forgotten reducer).

## Three kinds of setup

**Seestar.** Switch on Alpaca in the advanced settings of the app and start from `find-telescope`. All the default values are made for you.

**Another smart telescope.** If it speaks Alpaca, begin with `fast-capture --mode safe`. If it does not, take the frames with its app, copy the FITS files to the computer and start from group 3. Two things to check: the colour mosaic, and whether the frames are already calibrated.

**Traditional telescope with an astronomy camera.** Keep using your capture program. Group 1 is useful only if your devices have Alpaca drivers; `night-session` works with everything N.I.N.A. can command. From group 3 on you only need FITS files: give `--focal` and `--pixel` if your program does not write them.

## A safe way to begin

1. Copy ten frames to a test folder. Never experiment on the only copy.
2. Use `--dry-run`, `--check`, `--report-only` or `--list` where they exist: they show what would happen.
3. Change one option at a time, and write down the one that works.
4. Try everything that moves a motor in the daytime or while you are standing next to the telescope, with nothing that can get stuck.
