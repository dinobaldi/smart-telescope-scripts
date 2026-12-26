![sensor-gain](../../docs/covers/sensor-gain.png)

# sensor-gain

*[Leggi in italiano](README.it.md)*

**How many electrons is one unit of my camera?**

## Why it is useful

Knowing the gain means knowing how many photons you are really collecting, and whether your exposure is long enough to cover the noise of the electronics. The manufacturers of smart telescopes do not write it, but the frames know it.

## How it works

1. **Take pairs of consecutive frames** - subtracting them removes nebula and defects: only the random noise remains.
2. **Plot noise against light** - physics says it must be a straight line.
3. **Read the slope** - that is the gain.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python sensor_gain.py frames --dark darks --plot curve.png
```

<details>
<summary>All the options</summary>

```text
usage: sensor_gain.py [-h] [--dark DARK] [--pairs PAIRS] [--plot PLOT] frames [frames ...]

Measure the gain of a camera from ordinary frames.

positional arguments:
  frames         folders with raw frames, all with the same gain setting

options:
  -h, --help     show this help message and exit
  --dark DARK    folder with darks: they add the black level and the readout noise
  --pairs PAIRS  pairs of frames to use (default 60)
  --plot PLOT    save the curve as a picture
```

</details>

## Make it work with your setup

**What you need.** Raw frames with the same gain, but with sky of different brightness.

| Your situation | What to do |
|---|---|
| Your sky never changes | take ten frames at dusk, while it gets dark: there lies the information |
| Frames already calibrated by the telescope | the slope is still right, the starting point is not |
| Several gain settings | one folder and one curve for each |
| You have flats | pairs of flats of different duration work even better |

**How you know that it works.** The points follow the line. If they bend at the top you are close to saturation; if they are all in one spot you need more variety.

Any raw frames taken with the same gain setting, but with different sky levels: include some taken at dusk. If the level is always the same, the script says so instead of inventing a number.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on a real night (the plot on the cover) and on an invented camera with a known gain.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
