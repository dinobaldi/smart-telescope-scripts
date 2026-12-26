![night-session](../../docs/covers/night-session.png)

# night-session

*[Leggi in italiano](README.it.md)*

**A whole night on its own, from a small text file.**

## Why it is useful

You write what you want ("this nebula until 23:30, then that one") and go to bed. The script looks after the small disasters: a mount that points two degrees away, a target without stars to focus on, clouds, a Wi-Fi that disappears at three in the morning.

## How it works

1. **Centre by looking** - it takes a picture, has it solved, measures the error and points again shifted by the same amount. No need for the mount to accept corrections.
2. **Remember the error** - the next target starts almost centred.
3. **Focus somewhere else** - if the target has few stars, `focus_on` gives a rich field nearby.
4. **Use the clouds** - while waiting it takes the darks: they need no sky.
5. **Close in order** - also after an error. It does NOT park unless you ask: with a dew shield mounted, closing the arm can hit it.

## Quick start

Nothing to install.

```bash
python night_session.py example-plan.json --check    # read the plan, move nothing
python night_session.py example-plan.json
```

<details>
<summary>All the options</summary>

```text
usage: night_session.py [-h] [--check] plan

Run an imaging night from a JSON plan.

positional arguments:
  plan        the plan of the night (see example-plan.json)

options:
  -h, --help  show this help message and exit
  --check     only read the plan and print it
```

</details>

## Make it work with your setup

**What you need.** A Windows computer with N.I.N.A. and its Advanced API plugin, a mount connected to N.I.N.A., a plate solver already working inside N.I.N.A. (try it by hand first).

| Your situation | What to do |
|---|---|
| Your targets are different, of course | copy `example-plan.json` and change `targets`: RA and Dec in **degrees** (RA in hours x 15) |
| Your filters are in another order | `filter` is the position in the wheel starting from 0: read it with find-telescope. No wheel? Leave it out |
| Your camera has no Alpaca | `"capture": "nina"`: N.I.N.A. takes the frames, slower but with every camera |
| Your focuser is different | `"focus": {"step": ..., "points": 5}` with the step found with [star-focus](../star-focus); no motor: `"focus": {"enabled": false}` |
| No filter closes the light | leave `filter` out of `darks`: no darks at the end. Take them by hand with the cap on |
| Other gain or exposure | `gain` and `exposure` in the plan |
| Small field of view | lower `centre_within_arcmin` to about a tenth of the short side of your field |
| N.I.N.A. is on another computer | `"nina": "http://ADDRESS:1888"` |
| Your telescope can park safely | `"park_at_end": true`, only after having tried the movement by hand with all the accessories mounted |

**How you know that it works.** `--check` shows the timetable without moving anything. Then try a plan of twenty minutes while you are standing next to the telescope.

It uses [N.I.N.A.](https://nighttime-imaging.eu) with the *Advanced API* plugin for pointing and plate solving, so every mount supported by N.I.N.A. is fine. With `"capture": "nina"` the frames are taken by N.I.N.A. too, with any camera.

**The plan** is a JSON file. RA and Dec are in degrees. `filter` is the position in the wheel, counted from 0. In `darks`, `filter` is the position that closes the light: if you leave it out, no darks. Everything not written takes the values listed at the top of the script.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested with a pretend N.I.N.A. whose mount is 3 degrees off and whose first picture is cloudy. My real nights with the Seestar S50 and N.I.N.A. run with the scripts from which this one comes; this tidied version was tried only in simulation. Stay close to it the first time.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
