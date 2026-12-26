![exposure-test](../../docs/covers/exposure-test.png)

# exposure-test

*[Leggi in italiano](README.it.md)*

**10, 20 or 30 seconds? Let the sky answer, not the forums.**

## Why it is useful

Longer exposures waste less time but trail more often, above all with an alt-az mount. The right balance depends on your mount, on the wind and on where the object is. The script measures the only number that matters: how many GOOD minutes of light you bring home in an hour.

## How it works

1. **Shoot** - some frames for each exposure, one series after the other.
2. **Judge** - how round the stars are.
3. **Do the sums** - exposure x good frames / real time, dead times included.
4. **Compare** - one line for each exposure.

## Quick start

Nothing to install.

```bash
python exposure_test.py --exposures 10,20,30 --frames 20
```

<details>
<summary>All the options</summary>

```text
usage: exposure_test.py [-h] [--host HOST] [--port PORT] [--exposures EXPOSURES] [--frames FRAMES]
                        [--gain GAIN] [--mode {fast,safe}] [--trailed TRAILED] [--out OUT]

Compare exposure times on the real sky.

options:
  -h, --help            show this help message and exit
  --host HOST           address of the telescope (default: search the network)
  --port PORT           Alpaca port (default: the one found, or 32323)
  --exposures EXPOSURES
                        durations to try, in seconds
  --frames FRAMES       frames for each duration (default 4)
  --gain GAIN
  --mode {fast,safe}
  --trailed TRAILED     elongation above which a frame is lost
  --out OUT             where to keep the test frames
```

</details>

## Make it work with your setup

**What you need.** An Alpaca camera on a target with many stars, on an ordinary night (not the best of the year).

| Your situation | What to do |
|---|---|
| The telescope is not found | write its address: `--host 192.168.1.40 --port 32323`. The port is in the app or in the driver settings |
| Alt-az mount | `--exposures 10,20,30` |
| Equatorial mount without guiding | `--exposures 30,60,120` |
| Guided mount | `--exposures 60,180,300` |
| Your optics give slightly elongated stars everywhere | raise `--trailed` a little, or every frame will be called trailed |
| Camera that cannot expose while downloading | `--mode safe`: the dead time is part of the answer |

**How you know that it works.** One of the exposures wins on good minutes per hour. With fewer than 20 frames each it is only a hint, not a verdict.

Every Alpaca camera. Repeat the test in different areas of the sky: near the zenith an alt-az mount suffers more.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested with the pretend telescope of this collection (`tests/fake_telescope.py`).

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
