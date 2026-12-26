#!/usr/bin/env python3
"""
eclipse_calculator.py - the solar eclipse minute by minute, from YOUR garden

Newspapers give the times of the nearest city. This script calculates them for
your coordinates: beginning, maximum and end, how much Sun is covered and how
high it is. It also knows if the Sun sets in the middle of the show.

    python eclipse_calculator.py --lat 41.9 --lon 12.5 --date 2027-08-02
    python eclipse_calculator.py --lat 41.9 --lon 12.5 --date 2027-08-02 --table 10

NEVER look at the Sun, or point a telescope at it, without a certified solar
filter in front of the lens.

Author: Dino Baldi - MIT license
"""
import argparse
import datetime as dt
import os
import sys

import astropy.units as u
import numpy as np
from astropy.coordinates import get_body
from astropy.time import Time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.place import add_place_options, altitude, place, radius_arcsec


def covered_area(distance, sun, moon):
    """Fraction of the solar disc hidden by the Moon (area of two crossed circles)."""
    if distance >= sun + moon:
        return 0.0
    if distance <= abs(sun - moon):
        return min(1.0, (moon / sun) ** 2)
    a = np.arccos((distance ** 2 + sun ** 2 - moon ** 2) / (2 * distance * sun))
    b = np.arccos((distance ** 2 + moon ** 2 - sun ** 2) / (2 * distance * moon))
    shared = sun ** 2 * (a - np.sin(2 * a) / 2) + moon ** 2 * (b - np.sin(2 * b) / 2)
    return float(shared / (np.pi * sun ** 2))


def follow(times, site):
    """For every instant: magnitude, covered area, altitude, and if it is central."""
    # Sun and Moon "seen from the site" and not from the centre of the Earth:
    # for the Moon the difference is almost one degree, twice its diameter
    sun, moon = get_body("sun", times, site), get_body("moon", times, site)
    distance = sun.separation(moon).to_value(u.arcsec)
    rs, rm = radius_arcsec("sun", sun), radius_arcsec("moon", moon)
    # magnitude: how much of the DIAMETER is covered (it is not the area!)
    magnitude = np.clip((rs + rm - distance) / (2 * rs), 0, None)
    area = np.array([covered_area(*v) for v in zip(distance, rs, rm)])
    return magnitude, area, altitude("sun", times, site), distance < np.abs(rs - rm), rm > rs


def local(moment):
    return moment.to_datetime(timezone=dt.timezone.utc).astimezone().strftime("%H:%M:%S")


def main():
    parser = argparse.ArgumentParser(description="Local circumstances of a solar eclipse.")
    add_place_options(parser)
    parser.add_argument("--date", type=dt.date.fromisoformat, required=True)
    parser.add_argument("--table", type=int, metavar="MINUTES", help="also print a table every N minutes")
    args = parser.parse_args()
    site = place(args)
    midnight = Time(dt.datetime.combine(args.date, dt.time(0)).astimezone())
    # first a look every two minutes, then every second only where needed
    coarse = midnight + np.arange(0, 24 * 60, 2) * u.min
    magnitude, _, height, _, _ = follow(coarse, site)
    during = np.where(magnitude > 0)[0]
    if not len(during):
        sys.exit("No solar eclipse here on that day.")
    span = (during[-1] - during[0] + 2) * 120
    times = coarse[during[0]] - 2 * u.min + np.arange(0, span + 121, 5) * u.s
    magnitude, area, height, central, larger = follow(times, site)
    inside = np.where(magnitude > 0)[0]
    # -0.8 degrees: the air bends the light, we still see the Sun when it is
    # already geometrically below the horizon
    up = height > -0.8
    if not up[inside].any():
        sys.exit("There is an eclipse, but here the Sun is below the horizon all the time.")

    top = magnitude.argmax()
    print("Local time (your computer's time zone), precision about 5 seconds")
    for label, i in (("begins", inside[0]), ("maximum", top), ("ends", inside[-1])):
        note = "" if up[i] else "   SUN BELOW THE HORIZON"
        print(f"  {label:8s} {local(times[i])}   magnitude {magnitude[i]:.3f}   area {area[i]:4.0%}   "
              f"Sun at {height[i]:5.1f}°{note}")
    middle = np.where(central & up)[0]
    if len(middle):
        kind = "TOTAL" if larger[top] else "ANNULAR"
        print(f"  {kind} from {local(times[middle[0]])} to {local(times[middle[-1]])} "
              f"({(middle[-1] - middle[0]) * 5} seconds)")
    if not up[top]:
        best = inside[up[inside]][magnitude[inside[up[inside]]].argmax()]
        print(f"  best visible moment {local(times[best])}, area {area[best]:.0%}, Sun at {height[best]:.1f}°")
    if args.table:
        print()
        for i in range(inside[0], inside[-1] + 1, args.table * 12):
            if up[i]:
                print(f"  {local(times[i])[:5]}  {'#' * round(area[i] * 40):40s} {area[i]:4.0%}  {height[i]:5.1f}°")


if __name__ == "__main__":
    main()
