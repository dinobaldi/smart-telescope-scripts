#!/usr/bin/env python3
"""
planet_planner.py - when is it worth pointing at a planet?

For each planet: from what time to what time it is up in a dark sky, how high it
climbs, and above all how many PIXELS wide it will be on your sensor. With a
short telescope this number decides everything: under twenty pixels you will see
a little ball, and it is better to know it before going out in the cold.

    python planet_planner.py --lat 41.9 --lon 12.5 --focal 250 --pixel 2.9
    python planet_planner.py --lat 41.9 --lon 12.5 --date 2027-02-10 --nights 60 --step 10

Times are those of your computer's time zone.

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
from common.place import ARCSEC, add_place_options, altitude, place, radius_arcsec

PLANETS = ("mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune")


def clock(moment):
    return moment.to_datetime(timezone=dt.timezone.utc).astimezone().strftime("%H:%M")


def night_of(day, site, lowest):
    """Best moment of each planet, from noon to noon."""
    noon = dt.datetime.combine(day, dt.time(12)).astimezone()
    times = Time(noon) + np.arange(0, 24 * 60, 5) * u.min
    # -6 degrees: the end of civil twilight. Planets are bright, no need to wait
    # for full darkness as with nebulae.
    dark = altitude("sun", times, site) < -6
    for name in PLANETS:
        height = altitude(name, times, site)
        good = np.where(dark & (height > lowest))[0]
        if len(good):
            best = good[height[good].argmax()]
            diameter = 2 * radius_arcsec(name, get_body(name, times[best], site))
            yield name, clock(times[good[0]]), clock(times[good[-1]]), clock(times[best]), height[best], float(diameter)


def main():
    parser = argparse.ArgumentParser(description="When, how high and how large the planets are.")
    add_place_options(parser)
    parser.add_argument("--focal", type=float, default=250, help="focal length in mm (default 250)")
    parser.add_argument("--pixel", type=float, default=2.9, help="pixel size in micron (default 2.9)")
    parser.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(), help="YYYY-MM-DD, the evening")
    parser.add_argument("--nights", type=int, default=1)
    parser.add_argument("--step", type=int, default=1, help="look at one night out of N")
    parser.add_argument("--min-altitude", type=float, default=15,
                        help="lower than this the air ruins everything (default 15 degrees)")
    args = parser.parse_args()
    site = place(args)
    scale = ARCSEC * args.pixel / 1000 / args.focal
    print(f"One pixel sees {scale:.2f} arcseconds\n")
    print(f"{'night':10s}  {'planet':8s} {'from':>5s} {'to':>6s} {'best at':>8s} {'altitude':>9s} {'diameter':>9s} {'pixels':>7s}")
    for n in range(0, args.nights, args.step):
        day = args.date + dt.timedelta(days=n)
        for name, start, end, best, height, size in night_of(day, site, args.min_altitude):
            print(f"{day}  {name:8s} {start:>5s} {end:>6s} {best:>8s} {height:8.0f}° {size:8.1f}\" {size / scale:7.1f}")


if __name__ == "__main__":
    main()
