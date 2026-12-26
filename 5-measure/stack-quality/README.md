![stack-quality](../../docs/covers/stack-quality.png)

# stack-quality

*[Leggi in italiano](README.it.md)*

**Which stack is really better? Numbers instead of opinions.**

## Why it is useful

Is the new filter worth it? Is it better to take 10 or 20 second exposures? Finished pictures cannot answer, because the stretch hides everything. The signal-to-noise ratio on the linear stack can. The column "per hour" also removes the advantage of who simply collected more light.

## How it works

1. **Same patch of sky** - given in RA and Dec, so different framings do not matter.
2. **Signal** - nebula minus nearby sky.
3. **Noise** - measured on the empty sky, ignoring the stars.
4. **Bring back to one hour** - the ratio grows with the square root of the time.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python stack_quality.py lp.fit ir.fit --object 85.235 -2.40 --sky 85.447 -2.42
python stack_quality.py stack.fit --object 520 830 --sky 200 300 --pixels
```

<details>
<summary>All the options</summary>

```text
usage: stack_quality.py [-h] --object RA DEC --sky RA DEC [--pixels] [--size SIZE]
                        stacks [stacks ...]

Compare the signal-to-noise ratio of linear stacks.

positional arguments:
  stacks           linear FITS files (not stretched)

options:
  -h, --help       show this help message and exit
  --object RA DEC
  --sky RA DEC
  --pixels         the numbers are x y, not RA Dec
  --size SIZE      side of the patches in pixels (default 60)
```

</details>

## Make it work with your setup

**What you need.** Two or more LINEAR stacks of the same object, with the same orientation or plate solved.

| Your situation | What to do |
|---|---|
| Your object | in Siril put the mouse on a uniform part of the nebula and copy RA and Dec into `--object`; do the same on an empty patch for `--sky` |
| Stacks not plate solved | `--pixels` and x y coordinates, only if the pictures have the same framing |
| Two different telescopes | the patches cover different areas of sky: choose `--size` for the one with less pixels and read the result with prudence |
| Small object | lower `--size` |

**How you know that it works.** Repeat with another patch of sky: the order of the stacks must not change.

Any LINEAR stack, not stretched. For RA and Dec it must be plate solved.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested on three real stacks: it gives the same numbers as my previous measurements.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
