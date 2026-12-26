![star-focus](../../docs/covers/star-focus.png)

# star-focus

*[Leggi in italiano](README.it.md)*

**Focus on real stars, with the filter you are really using.**

## Why it is useful

Built-in autofocus sometimes uses its own filter and a short exposure. If you add an external narrow filter in front of the lens, it finds few stars and gives up, or it focuses for another colour. This script takes frames exactly like those of your night, and looks for the smallest stars.

## How it works

1. **Take a frame** - with your exposure and your filter.
2. **Measure the stars** - radius containing half of the light: more solid than the width of the peak.
3. **Move and repeat** - always arriving from the same side, so the play of the gears does not count.
4. **Refine** - a second round with half steps around the best position.

## Quick start

Nothing to install.

```bash
python star_focus.py --exposure 10
python star_focus.py --measure-only     # how is my focus now?
```

<details>
<summary>All the options</summary>

```text
usage: star_focus.py [-h] [--host HOST] [--port PORT] [--exposure EXPOSURE] [--gain GAIN]
                     [--start START] [--step STEP] [--points POINTS] [--measure-only]

Focus on the brightest stars through Alpaca.

options:
  -h, --help           show this help message and exit
  --host HOST          address of the telescope (default: search the network)
  --port PORT          Alpaca port (default: the one found, or 32323)
  --exposure EXPOSURE  seconds per test frame (default 10)
  --gain GAIN          camera gain (default: leave it as it is)
  --start START        centre of the search (default: current position)
  --step STEP          distance between the tests (default 30, good for a Seestar S50: other
                       focusers need other numbers)
  --points POINTS      number of tests in the wide search (default 5)
  --measure-only       measure and do not move anything
```

</details>

## Make it work with your setup

**What you need.** An Alpaca camera and an Alpaca focuser, pointing at a field with many stars (the Milky Way is perfect).

| Your situation | What to do |
|---|---|
| The telescope is not found | write its address: `--host 192.168.1.40 --port 32323`. The port is in the app or in the driver settings |
| Your focuser is not the one of a Seestar S50 | the default `--step 30` is not for you. Read the maximum position with find-telescope and start with about 1% of it |
| All the measures are almost equal | the step is too small: double it |
| Only one position shows stars | the step is too large: halve it, and start from a position that is already nearly right with `--start` |
| You use a narrow filter or a slow telescope | raise `--exposure` until a frame shows at least twenty stars |
| You focus by hand | use `--measure-only`, turn the knob, repeat: the smallest number wins |

**How you know that it works.** The radii go down and then up again, like a valley. Repeat it: the two results should differ by less than one step.

Every Alpaca focuser. The right `--step` depends on the telescope: start with about 1% of the travel. It does not work with a Bahtinov mask on.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

The method has been working for days on my Seestar S50. This tidied version was tested with the pretend telescope of this collection (`tests/fake_telescope.py`), where the right position is known.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
