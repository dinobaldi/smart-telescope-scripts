#!/usr/bin/env python3
"""
star_focus.py - find the focus using only the brightest stars

Autofocus routines average ALL the stars they find. With a narrowband filter
the sky is almost black, and many of those "stars" are just noise: the result
hardly changes when the focuser moves, and the routine gets lost.
Here I measure only a dozen of really bright stars, one by one.

    python star_focus.py                         search around the current position
    python star_focus.py --step 30 --points 5    how wide the search is
    python star_focus.py --measure-only          just tell me how the focus is

It is plain Python, with no numpy: it runs also on the old laptop outside.

Author: Dino Baldi - MIT license
"""
import argparse
import array
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.alpaca import add_connection_options, connect

SATURATED = 60000               # above this the core of the star is burnt
UNMEASURABLE = 99.0


def take_frame(scope, seconds, gain=None):
    scope.wait_idle()
    if gain is not None:
        scope.put("camera/gain", Gain=gain)
    started = time.time()
    scope.start_exposure(seconds)
    scope.wait_image(started, seconds)
    data, width, height = scope.download()
    pixels = array.array("H")
    pixels.frombytes(data)
    return pixels, width, height


def half_flux_radius(pixels, width, height, how_many=12):
    """Median half-flux radius of the brightest stars: (stars used, radius).

    The half-flux radius (HFR) is the radius of the circle that contains half
    of the light of the star. The smaller it is, the better the focus. Unlike
    the width of the peak, it also works with the "doughnuts" that you see when
    you are far from the focus.

    The pixels are in Alpaca order: pixel (x, y) is at index x*height + y.
    """
    def at(x, y):
        return pixels[x * height + y]

    # Sky level and noise from one pixel every 997 (a prime number: this way the
    # sample does not fall always on the same colour of the Bayer mosaic).
    sample = sorted(pixels[::997])
    sky = sample[len(sample) // 2]
    noise = 1.48 * sorted(abs(v - sky) for v in sample)[len(sample) // 2] or 1

    # 1. candidates: the brightest pixels, keeping one for each neighbourhood
    limit = sky + 5 * noise
    bright = sorted(((v, i) for i, v in enumerate(pixels) if v > limit), reverse=True)[:60000]
    visited, stars = [], []
    for value, index in bright:
        x, y = divmod(index, height)
        if not (20 < x < width - 20 and 20 < y < height - 20):
            continue
        if any(abs(x - px) < 30 and abs(y - py) < 30 for px, py in visited):
            continue
        visited.append((x, y))
        flux = sum(at(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3)) - 25 * sky
        # a hot pixel is alone: adding its neighbours does not increase the sum
        if flux > 3 * (value - sky) and flux > 25 * noise:
            stars.append((flux, x, y))
        if len(visited) >= 150:
            break

    # 2. measure the best ones
    radii = []
    for _, x, y in sorted(stars, reverse=True)[:how_many]:
        window = [(i, j, at(x + i, y + j)) for i in range(-18, 19) for j in range(-18, 19)]
        if max(v for i, j, v in window if abs(i) < 4 and abs(j) < 4) > SATURATED:
            continue
        # local background from a ring around the star: the middle half of the
        # sorted values, so that a second star in the ring does no harm
        ring = sorted(v for i, j, v in window if i * i + j * j > 196)
        quarter = len(ring) // 4
        local_sky = sum(ring[quarter:3 * quarter]) / (2 * quarter)

        core = [(i, j, v - local_sky) for i, j, v in window
                if i * i + j * j < 100 and v - local_sky > 2 * noise]
        total = sum(v for _, _, v in core)
        if total <= 0:
            continue
        cx = sum(i * v for i, _, v in core) / total
        cy = sum(j * v for _, j, v in core) / total

        # walk outwards from the centre until half of the light is inside
        by_distance = sorted((math.hypot(i - cx, j - cy), v - local_sky) for i, j, v in window
                             if math.hypot(i - cx, j - cy) < 12)
        half, collected = sum(v for _, v in by_distance) / 2, 0
        for distance, v in by_distance:
            collected += v
            if collected >= half:
                radii.append(distance)
                break
    radii.sort()
    return len(radii), radii[len(radii) // 2] if radii else 0.0


def move_focuser(scope, position):
    scope.put("focuser/move", Position=int(position))
    for _ in range(60):
        time.sleep(1)
        if not scope.get("focuser/ismoving"):
            return
    raise RuntimeError("the focuser is still moving after one minute")


def measure_at(scope, position, seconds, gain, log=print):
    """Radius at one position of the focuser. Three attempts, then we go on."""
    for _ in range(3):
        try:
            move_focuser(scope, position)
            stars, radius = half_flux_radius(*take_frame(scope, seconds, gain))
        except Exception as e:
            log(f"  position {position}: {e}, trying again")
            time.sleep(5)
            continue
        log(f"  position {position}: radius {radius:.2f} px on {stars} stars")
        return radius if stars >= 5 and radius > 0 else UNMEASURABLE
    return UNMEASURABLE


def find_focus(scope, centre, step, points, seconds, gain, log=print):
    """A wide search, then two extra measurements next to the best position.

    I do not fit a curve through the points. A parabola looks more elegant, but
    one single measurement spoiled by a cloud is enough to send its minimum in
    the wrong place; "take the best and look around it" fails more gently.
    """
    limit = scope.try_get("focuser/maxstep", 10 ** 9)
    half = points // 2
    wide = [centre + step * k for k in range(-half, half + 1)]
    results = {p: measure_at(scope, p, seconds, gain, log) for p in wide if 0 <= p <= limit}
    best = min(results, key=results.get)
    if results[best] < UNMEASURABLE:
        for p in (best - step // 2, best + step // 2):
            if 0 <= p <= limit and p not in results:
                results[p] = measure_at(scope, p, seconds, gain, log)
        best = min(results, key=results.get)
    if results[best] >= UNMEASURABLE:
        log("No measurable stars (clouds?): I go back where we started")
        move_focuser(scope, centre)
        return centre, None
    move_focuser(scope, best)
    if best in (min(results), max(results)):
        log("The best value is at the edge of the search: run me again, the focus may be further away")
    return best, results[best]


def main():
    parser = argparse.ArgumentParser(description="Focus on the brightest stars through Alpaca.")
    add_connection_options(parser)
    parser.add_argument("--exposure", type=float, default=10, help="seconds per test frame (default 10)")
    parser.add_argument("--gain", type=int, help="camera gain (default: leave it as it is)")
    parser.add_argument("--start", type=int, help="centre of the search (default: current position)")
    parser.add_argument("--step", type=int, default=30, help="distance between the tests (default 30, good for "
                                                             "a Seestar S50: other focusers need other numbers)")
    parser.add_argument("--points", type=int, default=5, help="number of tests in the wide search (default 5)")
    parser.add_argument("--measure-only", action="store_true", help="measure and do not move anything")
    args = parser.parse_args()

    scope = connect(args.host, args.port)
    if args.measure_only:
        stars, radius = half_flux_radius(*take_frame(scope, args.exposure, args.gain))
        print(f"radius {radius:.2f} px on {stars} stars" if stars else "no measurable stars")
        return
    centre = args.start if args.start is not None else scope.get("focuser/position")
    best, radius = find_focus(scope, centre, args.step, args.points, args.exposure, args.gain)
    if radius is None:
        sys.exit(1)
    print(f"focus at {best}, radius {radius:.2f} px")


if __name__ == "__main__":
    main()
