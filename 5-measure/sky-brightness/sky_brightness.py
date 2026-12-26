#!/usr/bin/env python3
"""
sky_brightness.py - how dark is my sky? Measured with the telescope itself

The stars in your frames are perfect rulers: the Gaia satellite measured their
brightness to a thousandth. The script recognises them, works out how much
signal one star of known magnitude gives with YOUR telescope, and from there how
bright the sky between the stars is, in magnitudes per square arcsecond (the
unit of the SQM meters: 22 = desert, 20 = countryside, 18 = town).

    python sky_brightness.py frame.fit --dark darks
    python sky_brightness.py frames --every 30 --dark darks --csv sky.csv

Without filters (or with a UV/IR cut) the result is close to the V band of the
meters. With a narrow filter it only compares one night with another.

Author: Dino Baldi - MIT license
"""
import argparse
import csv
import os
import sys
import urllib.parse

import cv2
import numpy as np
from astropy.io import fits

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.frames import (add_optics_options, arcsec_per_pixel, exposure, get_number, list_frames,
                           load_frame, start_time)
from common.stars import brightest_stars, mad, match_stars, remove_hot_pixels
from common.web import read_url

# The same catalogue in three archives: the official one of ESA, and the copies of
# Heidelberg and Strasbourg for the evenings when the first is closed.
# {0} RA, {1} Dec, {2} radius in degrees
GAIA_QUERY = ("SELECT TOP 6000 ra, dec, phot_g_mean_mag, bp_rp FROM gaiadr3.gaia_source WHERE "
              "phot_g_mean_mag < 14 AND bp_rp IS NOT NULL AND "
              "1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {0}, {1}, {2:.2f})) ORDER BY phot_g_mean_mag")
ARCHIVES = (
    ("https://gea.esac.esa.int/tap-server/tap/sync", GAIA_QUERY),
    ("https://gaia.ari.uni-heidelberg.de/tap/sync", GAIA_QUERY),
    ("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
     'SELECT TOP 6000 RA_ICRS, DE_ICRS, Gmag, "BP-RP" FROM "I/355/gaiadr3" WHERE Gmag < 14 AND "BP-RP" IS NOT NULL '
     "AND 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), CIRCLE('ICRS', {0}, {1}, {2:.2f})) ORDER BY Gmag"),
)
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "smart-telescope-scripts")


def gaia_stars(ra, dec, radius):
    """Stars of the area, from the ESA archive: columns ra, dec, G, colour.

    The answer is kept on disk: a whole night on the same object asks once, and
    we do not annoy a free public service.
    """
    ra, dec = round(ra, 1) % 360, round(dec, 1)
    path = os.path.join(CACHE, f"gaia_{ra}_{dec}_{radius:.1f}.npy")
    if os.path.exists(path):
        return np.load(path)
    for address, query in ARCHIVES:
        form = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv",
                                           QUERY=query.format(ra, dec, radius))).encode()
        try:
            lines = read_url(address, 60, form).decode().split("\n")[1:]
            stars = np.array([[float(v) for v in line.split(",")] for line in lines if line.strip()])
            break
        except (OSError, ValueError) as e:
            print(f"{urllib.parse.urlparse(address).hostname} does not answer ({e})", file=sys.stderr)
    else:
        raise SystemExit("No archive of the Gaia catalogue is available now: try again later.")
    os.makedirs(CACHE, exist_ok=True)
    np.save(path, stars)
    return stars


def johnson_v(g, colour):
    """From the magnitudes of Gaia to the classic V band (formula of the Gaia DR3 team)."""
    return g + 0.02704 - 0.01424 * colour + 0.2156 * colour ** 2 - 0.01426 * colour ** 3


def flat_sky(stars, ra, dec):
    """Project the sphere on a plane (gnomonic projection), in arcseconds."""
    a, d = np.radians(stars[:, 0] - ra), np.radians(stars[:, 1])
    d0 = np.radians(dec)
    bottom = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a)
    x = np.cos(d) * np.sin(a) / bottom
    y = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a)) / bottom
    return np.degrees(np.column_stack([x, y])) * 3600


def recognise(green, catalogue, ra, dec, scale):
    """Position in the picture of every catalogue star, or None.

    I try both mirror images (every telescope has its own) and small errors of
    the declared focal length.
    """
    height, width = green.shape
    found = brightest_stars(green, 60)
    if len(found) < 12:
        return None
    flat = flat_sky(catalogue, ra, dec) / scale
    # the brightest stars of the catalogue are probably the brightest here too
    near = np.hypot(*flat.T) < 0.62 * np.hypot(width, height)
    best, count = None, 0
    for error in (1, 0.99, 1.01, 0.98, 1.02):
        for mirror in (-1, 1):
            points = np.column_stack([mirror * flat[:, 0], -flat[:, 1]]) / error + (width / 2, height / 2)
            matrix, n = match_stars(points[near][:60].astype(np.float32), found, tolerance=2.5)
            if matrix is not None and n > count:
                best, count = np.column_stack([points, np.ones(len(points))]) @ np.asarray(matrix).T, n
        if count >= 15:
            break
    return best


def star_fluxes(green, places, radius=4):
    """Light of each star inside a small disc, minus the sky of the ring around it."""
    y, x = np.mgrid[-10:11, -10:11]
    distance = np.hypot(x, y)
    disc, ring = distance <= radius, (distance >= 7) & (distance <= 10)
    fluxes = np.full(len(places), np.nan)
    for i, (px, py) in enumerate(np.rint(places).astype(int)):
        if 12 <= px < green.shape[1] - 12 and 12 <= py < green.shape[0] - 12:
            window = green[py - 10:py + 11, px - 10:px + 11]
            # follow the star if it is one pixel away, discard it if saturated
            dy, dx = np.unravel_index(np.argmax(window[7:14, 7:14]), (7, 7))
            px, py = px + dx - 3, py + dy - 3
            window = green[py - 10:py + 11, px - 10:px + 11]
            if window.shape == (21, 21) and window.max() < 55000:
                sky = np.median(window[ring])
                flux = (window[disc] - sky).sum()
                if flux > 5 * mad(window[ring]) * np.sqrt(disc.sum()):
                    fluxes[i] = flux
    return fluxes


def measure(path, black, args):
    frame = load_frame(path, args.bayer)
    header, seconds = frame.header, exposure(frame.header)
    ra, dec = get_number(header, "RA", "OBJCTRA"), get_number(header, "DEC", "OBJCTDEC")
    scale = arcsec_per_pixel(header, args.focal, args.pixel)
    if ra is None or dec is None or not scale or not seconds:
        raise ValueError("the header needs RA, DEC (degrees), exposure, focal length and pixel size")
    # The pixels of load_frame() are twice as large as the real ones, but each
    # one is the AVERAGE of the real pixels: the light must be multiplied by 4.
    big = 2 * scale if frame.green.shape[0] * 2 <= header["NAXIS2"] + 1 else scale
    area = (big / scale) ** 2
    green = remove_hot_pixels(frame.rgb)[..., 1]
    height, width = green.shape
    catalogue = gaia_stars(ra, dec, max(0.8, 0.7 * np.hypot(height, width) * big / 3600))
    places = recognise(green, catalogue, ra, dec, big)
    if places is None:
        raise ValueError("stars not recognised (clouds, or wrong coordinates in the header)")

    # only the centre of the field: the corners of every telescope are darker
    centre = (np.abs(places[:, 0] - width / 2) < 0.3 * width) & (np.abs(places[:, 1] - height / 2) < 0.3 * height)
    fluxes = star_fluxes(green, places[centre]) * area
    good = np.isfinite(fluxes)
    stars, fluxes = catalogue[centre][good], fluxes[good]
    if len(fluxes) < 8:
        raise ValueError(f"only {len(fluxes)} good stars")
    # Zero point: the magnitude that gives 1 count per second. It depends a
    # little on the colour of the star, so I fit a line and read it at 0.8 (a
    # star like the Sun), throwing away the variable and double stars.
    difference = johnson_v(stars[:, 2], stars[:, 3]) + 2.5 * np.log10(fluxes / seconds)
    terms = np.column_stack([np.ones(len(stars)), stars[:, 3] - 0.8])
    use = np.abs(difference - np.median(difference)) < 0.6
    for _ in range(4):
        line = np.linalg.lstsq(terms[use], difference[use], rcond=None)[0]
        error = difference - terms @ line
        use = np.abs(error) < 3 * max(np.std(error[use]), 0.03)
    zero = line[0]

    middle = green[height // 4:3 * height // 4, width // 4:3 * width // 4]
    sky = float(np.median(middle)) - black
    if sky <= 0:
        raise ValueError("the sky is darker than the black level: wrong darks?")
    magnitude = zero - 2.5 * np.log10(sky / seconds / scale ** 2)
    return dict(file=os.path.basename(path), time=f"{start_time(header, path):%Y-%m-%d %H:%M}",
                filter=header.get("FILTER", ""), stars=int(use.sum()), zero_point=round(float(zero), 2),
                sky_adu=round(sky, 1), mag_arcsec2=round(float(magnitude), 2))


def black_level(args):
    """The value of a pixel that received no light."""
    if args.dark:
        files = list_frames(args.dark) if os.path.isdir(args.dark) else [args.dark]
        return float(np.median([np.median(fits.getdata(p)) for p in files[:10]]))
    return args.black


def main():
    parser = argparse.ArgumentParser(description="Sky brightness in magnitudes per square arcsecond.")
    parser.add_argument("frames", help="a raw frame, or a folder")
    parser.add_argument("--dark", help="darks with the same exposure: they give the black level")
    parser.add_argument("--black", type=float, default=0,
                        help="black level in ADU, if you know it (0 for frames already dark-subtracted)")
    parser.add_argument("--every", type=int, default=1, help="in a folder, use one frame out of N")
    parser.add_argument("--csv", help="write the results also here")
    add_optics_options(parser)
    args = parser.parse_args()
    paths = (list_frames(args.frames) if os.path.isdir(args.frames) else [args.frames])[::args.every]
    black = black_level(args)
    if not black:
        print("Note: black level 0. Right for the frames of the Seestar app; for all the others give me --dark, "
              "or the sky will look brighter than it is.")
    rows = []
    for path in paths:
        try:
            row = measure(path, black, args)
        except (ValueError, np.linalg.LinAlgError, cv2.error) as e:
            print(f"{os.path.basename(path)}: {e}")
            continue
        rows.append(row)
        print(f"{row['time']}  {row['mag_arcsec2']:.2f} mag/arcsec2  ({row['stars']} stars, sky {row['sky_adu']} ADU, "
              f"filter {row['filter'] or '-'})", flush=True)
    if not rows:
        sys.exit("No measure.")
    if len(rows) > 1:
        values = [r["mag_arcsec2"] for r in rows]
        print(f"median {np.median(values):.2f}, darkest {max(values):.2f}, brightest {min(values):.2f}")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
