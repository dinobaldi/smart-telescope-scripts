#!/usr/bin/env python3
"""
moon_sites.py - write the Apollo landing sites on your photo of the Moon

The Moon always shows us the same face, but not exactly: it nods and rocks (it
is called libration), and your camera is rotated by an unknown angle. The script
calculates the libration for the minute of the photo; you tell it where you see
at least three well known craters, and it finds the right rotation and scale by
itself.

    python moon_sites.py moon.jpg --utc "2025-11-05 17:42:46" --lat 41.9 --lon 12.5 \\
        --crater Tycho 540 1200 --crater Copernicus 270 930 --crater Plato 230 670

    python moon_sites.py --list        names of the craters I know

Any program that shows the coordinates of the pixels will do to read the
position of the craters. More craters = more precise.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

import astropy.units as u
import numpy as np
from astropy.coordinates import get_body
from astropy.time import Time
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.place import RADIUS, add_place_options, place

# Latitude and longitude on the Moon, in degrees
APOLLO = {"Apollo 11": (0.674, 23.473), "Apollo 12": (-3.013, -23.422), "Apollo 14": (-3.646, -17.472),
          "Apollo 15": (26.132, 3.633), "Apollo 16": (-8.973, 15.501), "Apollo 17": (20.191, 30.772)}
CRATERS = {"Tycho": (-43.3, -11.36), "Copernicus": (9.62, -20.08), "Plato": (51.62, -9.38),
           "Proclus": (16.1, 46.8), "Aristarchus": (23.7, -47.4), "Kepler": (8.1, -38.0),
           "Grimaldi": (-5.2, -68.6)}


def sin(degrees):
    return np.sin(np.radians(degrees))


def cos(degrees):
    return np.cos(np.radians(degrees))


def moon_axes(time):
    """Rotation matrix from the sky to the lunar coordinates.

    The formulas come from the report of the International Astronomical Union:
    direction of the axis of the Moon and its rotation, plus the small periodic
    terms (E1...E13) that make it wobble. Without them the error would be more
    than a hundred kilometres on the surface.
    """
    d = time.tdb.jd - 2451545
    t = d / 36525
    e = [0, 125.045 - 0.0529921 * d, 250.089 - 0.1059842 * d, 260.008 + 13.0120009 * d,
         176.625 + 13.3407154 * d, 357.529 + 0.9856003 * d, 311.589 + 26.4057084 * d,
         134.963 + 13.0649930 * d, 276.617 + 0.3287146 * d, 34.226 + 1.7484877 * d,
         15.134 - 0.1589763 * d, 119.743 + 0.0036096 * d, 239.961 + 0.1643573 * d, 25.053 + 12.9590088 * d]
    ra = 269.9949 + 0.0031 * t + sum(k * sin(e[i]) for i, k in (
        (1, -3.8787), (2, -0.1204), (3, 0.0700), (4, -0.0172), (6, 0.0072), (10, -0.0052), (13, 0.0043)))
    dec = 66.5392 + 0.0130 * t + sum(k * cos(e[i]) for i, k in (
        (1, 1.5419), (2, 0.0239), (3, -0.0278), (4, 0.0068), (6, -0.0029), (7, 0.0009), (10, 0.0008), (13, -0.0009)))
    spin = 38.3213 + 13.17635815 * d - 1.4e-12 * d * d + sum(k * sin(e[i]) for i, k in (
        (1, 3.5610), (2, 0.1208), (3, -0.0642), (4, 0.0158), (5, 0.0252), (6, -0.0066), (7, -0.0047),
        (8, -0.0046), (9, 0.0028), (10, 0.0052), (11, 0.0040), (12, 0.0019), (13, -0.0044)))

    def around_x(a):
        return np.array([[1, 0, 0], [0, cos(a), sin(a)], [0, -sin(a), cos(a)]])

    def around_z(a):
        return np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]])
    return around_z(spin) @ around_x(90 - dec) @ around_z(90 + ra)


class MoonView:
    """The Moon seen from a place at a given instant."""

    def __init__(self, time, site):
        observer = site.get_gcrs_posvel(time)[0].xyz.to_value(u.km)
        self.centre = get_body("moon", time).cartesian.xyz.to_value(u.km) - observer
        self.distance = np.linalg.norm(self.centre)
        self.axes = moon_axes(time)
        self.sight = self.centre / self.distance            # from my eye to the Moon
        north = np.array([0, 0, 1]) - self.sight[2] * self.sight
        self.north = north / np.linalg.norm(north)
        self.east = np.cross([0, 0, 1], self.sight)
        self.east /= np.linalg.norm(self.east)

    def libration(self):
        """The point of the Moon that is looking straight at us."""
        x, y, z = self.axes @ -self.sight
        return np.degrees(np.arcsin(z)), np.degrees(np.arctan2(y, x))

    def on_disc(self, latitude, longitude):
        """Position on the disc (radius = 1, east to the left as in the sky), or
        None if it is on the far side."""
        ground = self.axes.T @ np.array([cos(latitude) * cos(longitude), cos(latitude) * sin(longitude),
                                         sin(latitude)]) * RADIUS["moon"]
        if ground @ self.sight > -RADIUS["moon"] ** 2 / self.distance:
            return None
        # true perspective: the Moon is near, and we see a little less than half of it
        point = self.centre + ground
        edge = RADIUS["moon"] / np.sqrt(self.distance ** 2 - RADIUS["moon"] ** 2)
        depth = point @ self.sight
        return -(point @ self.east) / depth / edge, -(point @ self.north) / depth / edge


def fit(disc, pixels):
    """Rotation, scale and shift from the disc to the photo, by least squares.

    Written with a = scale*cos and b = scale*sin the problem is linear: it is
    solved in one step, with no initial guess to provide.
    X = a*x - b*y + X0        Y = b*x + a*y + Y0
    """
    rows, values = [], []
    for (x, y), (px, py) in zip(disc, pixels):
        rows += [[x, -y, 1, 0], [y, x, 0, 1]]
        values += [px, py]
    solution = np.linalg.lstsq(np.array(rows), np.array(values), rcond=None)[0]
    error = (np.array(rows) @ solution - values).reshape(-1, 2)
    return solution, np.hypot(*error.T)


def apply(solution, point):
    a, b, x0, y0 = solution
    return a * point[0] - b * point[1] + x0, b * point[0] + a * point[1] + y0


def main():
    parser = argparse.ArgumentParser(description="Mark the Apollo landing sites on a photo of the Moon.")
    parser.add_argument("photo", nargs="?")
    parser.add_argument("--utc", help='time of the photo in UTC, "YYYY-MM-DD HH:MM:SS"')
    parser.add_argument("--crater", nargs=3, action="append", default=[], metavar=("NAME", "X", "Y"),
                        help="where you see a crater in the photo, in pixels; at least three")
    parser.add_argument("--mirrored", action="store_true", help="the photo is mirrored (diagonal mirror)")
    parser.add_argument("--show-craters", action="store_true", help="also mark the craters, to check")
    parser.add_argument("--out", help="output picture (default: photo_apollo.jpg)")
    parser.add_argument("--list", action="store_true", help="list the known craters")
    add_place_options(parser)
    if "--list" in sys.argv:
        print("\n".join(f"{n:12s} lat {a:6.1f}  lon {o:6.1f}" for n, (a, o) in CRATERS.items()))
        return
    args = parser.parse_args()
    if not args.photo or not args.utc or len(args.crater) < 3:
        parser.error("I need the photo, --utc and at least three --crater")
    known = {n.lower(): n for n in CRATERS}
    for name, _, _ in args.crater:
        if name.lower() not in known:
            sys.exit(f"I do not know the crater {name}: see --list")

    view = MoonView(Time(args.utc), place(args))
    side = -1 if args.mirrored else 1
    disc, pixels, names = [], [], []
    for name, x, y in args.crater:
        point = view.on_disc(*CRATERS[known[name.lower()]])
        if point is None:
            sys.exit(f"{name} was on the far side at that moment: is the time right?")
        disc.append((side * point[0], point[1]))
        pixels.append((float(x), float(y)))
        names.append(known[name.lower()])
    solution, errors = fit(disc, pixels)
    radius = np.hypot(*solution[:2])
    print("libration: latitude {:+.1f}, longitude {:+.1f} degrees".format(*view.libration()))
    print(f"radius of the Moon {radius:.0f} px, rotation {np.degrees(np.arctan2(solution[1], solution[0])):.1f} degrees")
    for name, error in zip(names, errors):
        print(f"  {name:12s} error {error:4.1f} px" + ("   <- check this one" if error > 0.05 * radius else ""))
    if errors.max() > 0.12 * radius:
        sys.exit("The craters do not fit together: names swapped, wrong time, or mirrored photo (--mirrored)?")

    image = Image.open(args.photo).convert("RGB")
    draw = ImageDraw.Draw(image)
    size = max(5, int(radius / 45))
    letters = ImageFont.load_default(int(radius / 16) + 6)
    places = [(APOLLO, (255, 210, 0))] + ([(CRATERS, (0, 230, 230))] if args.show_craters else [])
    for group, colour in places:
        for name, position in group.items():
            point = view.on_disc(*position)
            if point is None:
                continue
            x, y = apply(solution, (side * point[0], point[1]))
            draw.ellipse((x - size, y - size, x + size, y + size), outline=colour, width=max(2, size // 4))
            draw.text((x + size * 1.4, y - size), name.replace("Apollo ", ""), font=letters, fill=colour,
                      anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
            print(f"{name}: x {x:.0f}, y {y:.0f}")
    out = args.out or os.path.splitext(args.photo)[0] + "_apollo.jpg"
    image.save(out, quality=93)
    print(out)


if __name__ == "__main__":
    main()
