![alpaca-bridge](../../docs/covers/alpaca-bridge.png)

# alpaca-bridge

*[Leggi in italiano](README.it.md)*

**Control the telescope in the field from the sofa.**

## Why it is useful

A telescope in Wi-Fi mode creates its own small network, and the computer in the house cannot see it. A small computer connected to both networks can pass the messages from one side to the other. The programs notice nothing: they think that the bridge is the telescope.

## How it works

1. **Pretend** - it answers the search messages in place of the telescope.
2. **Pass the bytes** - in both directions, without interpreting them: so it works with every model.
3. **Stay on** - it starts again by itself after every interruption.

## Quick start

Nothing to install.

```bash
python alpaca_bridge.py 10.0.0.1 --port 32323
```

<details>
<summary>All the options</summary>

```text
usage: alpaca_bridge.py [-h] [--port PORT] [--listen LISTEN] [--listen-port LISTEN_PORT]
                        [--no-discovery]
                        telescope

Forward Alpaca traffic to a telescope, with patience.

positional arguments:
  telescope             address of the real telescope

options:
  -h, --help            show this help message and exit
  --port PORT           its Alpaca port (default 32323, Seestar)
  --listen LISTEN       address to listen on (default: all of them)
  --listen-port LISTEN_PORT
  --no-discovery        do not answer the Alpaca discovery
```

</details>

## Make it work with your setup

**What you need.** A small computer (Raspberry Pi, old laptop) that can see both networks: that of the telescope and that of the house.

| Your situation | What to do |
|---|---|
| Your telescope is at another address | it is the first word after the name of the script |
| Its Alpaca port is not 32323 | `--port`, and if you want a different one towards the house `--listen-port` |
| The computer in the house must not find it by itself | `--no-discovery`, and write the address by hand in your program |
| You want it to start by itself | make it a service (systemd) or a scheduled task: the script needs nobody in front of it |

**How you know that it works.** From the computer in the house, `find_telescope.py --host ADDRESS-OF-THE-BRIDGE` shows your camera.

Any Alpaca device. **Safety:** Alpaca has no password. Whoever reaches the bridge can move the telescope: use it only on your home network, never open the port on the router.

First time here? Fill in the [card of your setup](../../SETUP.md): it collects in one place the numbers that all these scripts ask for.

## What has been tested

Tested with the pretend telescope of this collection (`tests/fake_telescope.py`) behind the bridge; the original has been working between my house and the telescope. The automatic search on two different networks was not tested in this version.

---

[Back to the collection](../../README.md) · Author: Dino Baldi · MIT license
