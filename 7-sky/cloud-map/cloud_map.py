#!/usr/bin/env python3
"""
cloud_map.py - the latest satellite picture of the clouds above your area

Before taking the telescope outside, one look at the real clouds and not at a
forecast. The picture comes from the European satellite Meteosat (EUMETSAT, free
public service), is renewed every ten minutes and works at night too: low clouds
and fog appear in light blue above the lights of the cities.

    python cloud_map.py --lat 41.9 --lon 12.5 --out clouds.jpg
    python cloud_map.py --lat 41.9 --lon 12.5 --size 600 --out clouds.jpg --every 10

It covers Europe, Africa and the Atlantic: what Meteosat can see.

Author: Dino Baldi - MIT license
"""
import argparse
import io
import math
import os
import sys
import time
import urllib.parse

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.web import read_url

SERVER = "https://view.eumetsat.int/geoserver/ows"
CLOUDS = "mtg_fd:rgb_geocolour"
BORDERS = "backgrounds:ne_boundary_lines_land,backgrounds:ne_10m_coastline"


def area_around(latitude, longitude, kilometres):
    """(south, west, north, east) of a square centred on the site.

    A degree of latitude is always about 111 km; a degree of longitude shrinks
    towards the poles, hence the cosine.
    """
    half = kilometres / 2 / 111.2
    wide = half / math.cos(math.radians(latitude))
    return latitude - half, longitude - wide, latitude + half, longitude + wide


def fetch(layers, area, pixels, transparent=False):
    """Ask for a map with the WMS protocol, the same used by many public services."""
    question = dict(service="WMS", version="1.3.0", request="GetMap", styles="", crs="EPSG:4326",
                    bbox=",".join(f"{v:.4f}" for v in area), width=pixels, height=pixels,
                    format="image/png", layers=layers, transparent=str(transparent).lower())
    data = read_url(f"{SERVER}?{urllib.parse.urlencode(question)}", 60)
    if not data.startswith(b"\x89PNG"):         # errors arrive as text, with code 200
        raise OSError("the server answered: " + data[:200].decode(errors="replace"))
    return Image.open(io.BytesIO(data)).convert("RGBA")


def make_map(args):
    # The coordinates sent to the server are rounded to a tenth of a degree
    # (about 10 km): enough for the clouds, and my address stays mine.
    area = area_around(round(args.lat, 1), round(args.lon, 1), args.size)
    image = fetch(CLOUDS, area, args.pixels)
    if all(low == high for low, high in image.convert("RGB").getextrema()):
        raise OSError("empty picture: the product is not available now, or the area is outside the view")
    image.alpha_composite(fetch(BORDERS, area, args.pixels, transparent=True))
    draw, middle, r = ImageDraw.Draw(image), args.pixels / 2, max(6, args.pixels // 70)
    draw.ellipse((middle - r, middle - r, middle + r, middle + r), outline=(255, 220, 0), width=2)
    text = f"EUMETSAT MTG GeoColour - {time.strftime('%Y-%m-%d %H:%M')}"
    draw.text((8, args.pixels - 18), text, fill=(235, 235, 235), stroke_width=1, stroke_fill=(0, 0, 0))
    # write aside, then rename: a web page never finds half a file
    temporary = args.out + ".tmp.jpg"
    image.convert("RGB").save(temporary, quality=88)
    os.replace(temporary, args.out)


def main():
    parser = argparse.ArgumentParser(description="Latest Meteosat picture around your site.")
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True, help="east positive")
    parser.add_argument("--size", type=float, default=300, help="side of the area in km (default 300)")
    parser.add_argument("--pixels", type=int, default=700)
    parser.add_argument("--out", default="clouds.jpg")
    parser.add_argument("--every", type=float, help="refresh every N minutes (10 is enough: the satellite is no faster)")
    args = parser.parse_args()
    while True:
        try:
            make_map(args)
            print(time.strftime("%H:%M"), args.out, flush=True)
        except OSError as e:
            print("no picture:", e, file=sys.stderr, flush=True)
            if not args.every:
                sys.exit(1)
        if not args.every:
            break
        time.sleep(max(5, args.every) * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
