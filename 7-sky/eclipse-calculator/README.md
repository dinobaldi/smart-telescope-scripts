![eclipse-calculator](../../docs/covers/eclipse-calculator.png)

# eclipse-calculator

*[Leggi in italiano](README.it.md)*

**The solar eclipse minute by minute, from your garden.**

## Why it is useful

The times in the newspapers are those of the nearest city. To prepare a time lapse, or to choose where to go for totality, you need those of your exact place, and how high the Sun is at that moment.

## How it works

1. **Look from your place** - and not from the centre of the Earth: for the Moon it makes almost a degree of difference.
2. **Compare the two discs** - distance and apparent size, every five seconds.
3. **Tell the truth about the horizon** - if the Sun sets during the show, it says so.

## Quick start

```bash
pip install -r ../../requirements.txt     # only the first time
```

```bash
python eclipse_calculator.py --lat 41.9 --lon 12.5 --date 2027-08-02 --table 10
```

<details>
<summary>All the options</summary>

```text
usage: eclipse_calculator.py [-h] --lat LAT --lon LON [--height HEIGHT] --date DATE
                             [--table MINUTES]

Local circumstances of a solar eclipse.

options:
  -h, --help       show this help message and exit
  --lat LAT        latitude in degrees, north positive
  --lon LON        longitude in degrees, EAST positive
  --height HEIGHT  height above sea level in metres
  --date DATE
  --table MINUTES  also print a table every N minutes
```

</details>

## Make it work with your setup

**What you need.** Only position and date.

| Your situation | What to do |
|---|---|
| Your site | `--lat`, `--lon` (east positive) and, if you are in the mountains, `--height`. Near the edge of totality use three decimals |
| You are travelling | the times are in the time zone of the computer: set it to the place, or do the conversion |
| Mountains on the horizon | compare "Sun at" with the real height of your horizon in that direction |

**How you know that it works.** Compare the maximum with that published for the nearest city: a few minutes at most.

No telescope needed. **Never look at the Sun, or point a telescope at it, without a certified solar filter in front of the lens.**

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

For Luxor on 2 August 2027 it gives 6 minutes and 20 seconds of totality, in agreement with the published values.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
