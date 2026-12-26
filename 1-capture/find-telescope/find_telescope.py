#!/usr/bin/env python3
"""
find_telescope.py - who is on my network, and what can it do?

Searches the local network for ASCOM Alpaca devices and prints a small
identity card for each one: camera, sensor, pixel size, mount, filters.
It only reads: nothing moves, no exposure is started.

    python find_telescope.py
    python find_telescope.py --host 192.168.1.50 --port 32323

Author: Dino Baldi - MIT license
"""
import argparse
import json
import os
import sys
import urllib.request

# The shared modules live in the folder "common", two levels up. This line lets
# you run the script directly, without installing anything.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.alpaca import Telescope, add_connection_options, discover

# What to ask to each kind of device: (label, Alpaca property)
QUESTIONS = {
    "camera": [("sensor", "sensorname"), ("width", "cameraxsize"), ("height", "cameraysize"),
               ("pixel (micron)", "pixelsizex"), ("temperature", "ccdtemperature"), ("gain", "gain")],
    "telescope": [("altitude", "altitude"), ("azimuth", "azimuth"), ("tracking", "tracking"),
                  ("focal length (m)", "focallength")],
    "focuser": [("position", "position"), ("maximum", "maxstep")],
    "filterwheel": [("filters", "names"), ("selected", "position")],
}


def configured_devices(host, port):
    """The management API lists the devices without touching any of them."""
    url = f"http://{host}:{port}/management/v1/configureddevices"
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read())["Value"]


def describe(host, port):
    print(f"\n{host}:{port}")
    try:
        devices = configured_devices(host, port)
    except Exception as e:
        print(f"  it does not answer: {e}")
        return
    for d in devices:
        kind = d["DeviceType"].lower()
        print(f"  {d['DeviceType']} {d['DeviceNumber']}: {d['DeviceName']}")
        scope = Telescope(host, port, d["DeviceNumber"])
        for label, prop in QUESTIONS.get(kind, []):
            value = scope.try_get(f"{kind}/{prop}")
            if value is not None:           # not connected, or not supported
                print(f"      {label}: {value}")


def main():
    parser = argparse.ArgumentParser(description="Find Alpaca telescopes on the local network.")
    add_connection_options(parser)
    args = parser.parse_args()
    found = [(args.host, args.port or 32323)] if args.host else discover()
    if not found:
        sys.exit("Nobody answered. Check that the telescope is on the same network as this computer "
                 "(not on its own hotspot) and that Alpaca is enabled in its settings.")
    for host, port in found:
        describe(host, port)


if __name__ == "__main__":
    main()
