![find-telescope](../../docs/covers/find-telescope.png)

# find-telescope

*[Leggi in italiano](README.it.md)*

**Who is there? Finds the telescope on your network and shows what it can do.**

## Why it is useful

Before automating anything you need three pieces of information: the address of the telescope, the devices it offers and the names of its filters. Instead of looking for them in the router and in the manuals, ask the telescope. If this script works, all the capture scripts will.

## How it works

1. **Call out loud** - a small message goes to the whole network ("is there an Alpaca telescope?") and the telescopes answer with their port.
2. **Ask for the list** - camera, mount, focuser, filter wheel.
3. **Read the state** - size of the sensor, position, temperature, filters. Only questions: nothing moves.

## Quick start

Nothing to install.

```bash
python find_telescope.py
python find_telescope.py --host 192.168.1.40 --port 32323   # if the network blocks the search
```

<details>
<summary>All the options</summary>

```text
usage: find_telescope.py [-h] [--host HOST] [--port PORT]

Find Alpaca telescopes on the local network.

options:
  -h, --help   show this help message and exit
  --host HOST  address of the telescope (default: search the network)
  --port PORT  Alpaca port (default: the one found, or 32323)
```

</details>

## Make it work with your setup

**What you need.** A telescope that speaks Alpaca, on the same network as the computer.

| Your situation | What to do |
|---|---|
| You have a Seestar | switch on Alpaca in the advanced settings of the app |
| You have a DWARF 3 | start the community `dwarfalp` server, then use the address of the computer where it runs |
| You have a classic mount or camera | install the ASCOM/Alpaca driver of the maker, or ASCOM Remote to put an existing ASCOM driver on the network |
| The telescope is not found | write its address: `--host 192.168.1.40 --port 32323`. The port is in the app or in the driver settings |
| The computer has two networks (cable and Wi-Fi) | switch off the one not used by the telescope, or give `--host` |

**How you know that it works.** You see at least a camera. Write down size of the sensor, focuser position and order of the filters: the other scripts will ask you for them.

Any telescope or driver that speaks [ASCOM Alpaca](https://ascom-standards.org): it is an open standard, not a brand.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested with the pretend telescope of this collection (`tests/fake_telescope.py`).

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
