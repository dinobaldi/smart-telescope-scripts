#!/usr/bin/env python3
"""
caption_photo.py - your name and the technical data, under the photo and inside it

It reads the header of the stack (object, exposure, number of frames, telescope)
and writes a caption on a dark band BELOW the picture, so not one pixel of sky
is covered. The same data go into the file properties (EXIF), together with
author and copyright.

    python caption_photo.py photo.jpg --stack stack.fit --author "Your Name"
    python caption_photo.py photo.jpg --object "M 42" --details "80 mm, 2 h" --author "Your Name"

The coordinates of the observing site are NEVER written, unless you ask for it
with --gps: a stack header often contains the exact position of your house.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

FONTS = ("/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/segoeui.ttf", "arial.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf")


def font(size):
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def duration(seconds):
    if seconds >= 3600:
        return f"{int(seconds // 3600)} h {int(seconds % 3600 // 60):02d} min"
    return f"{round(seconds / 60)} min" if seconds >= 60 else f"{seconds:g} s"


def data_from_stack(path):
    from astropy.io import fits
    from common.frames import exposure, get_number
    header = fits.getheader(path)
    frames, single = int(get_number(header, "STACKCNT", "NCOMBINE", default=0)), exposure(header)
    total = get_number(header, "LIVETIME", "TOTALEXP", default=frames * single)
    # Some programs write in EXPTIME the time of ONE frame, others the total:
    # if "frame time" is as long as everything together, work it out
    if frames > 1 and single >= total > 0:
        single = total / frames
    light = f"{duration(total)} ({frames} x {single:g} s)" if frames and total else ""
    details = [str(header.get(k, "")).strip() for k in ("TELESCOP", "FILTER")]
    return dict(object=str(header.get("OBJECT", "")).strip(), details="   ".join(x for x in [*details, light] if x),
                date=str(header.get("DATE-OBS", ""))[:10],
                place=(get_number(header, "SITELAT"), get_number(header, "SITELONG")))


def degrees_minutes(value):
    """EXIF wants three numbers: degrees, minutes, seconds."""
    value = abs(value)
    minutes = value % 1 * 60
    return int(value), int(minutes), round(minutes % 1 * 60, 2)


def make_exif(args, info):
    exif = Image.Exif()
    plain = " - ".join(x for x in (info["object"], info["details"], info["date"]) if x)
    exif[0x010E] = plain.encode("ascii", "replace").decode()            # ImageDescription
    exif[0x013B] = args.author                                          # Artist
    exif[0x8298] = f"Copyright {info['date'][:4]} {args.author}".replace("  ", " ")
    if args.gps:
        if None in info["place"]:
            sys.exit("--gps: there is no position in the header of the stack")
        latitude, longitude = info["place"]
        gps = exif.get_ifd(0x8825)
        gps[1], gps[2] = "N" if latitude >= 0 else "S", degrees_minutes(latitude)
        gps[3], gps[4] = "E" if longitude >= 0 else "W", degrees_minutes(longitude)
    return exif


def add_band(image, args, info):
    """A dark band below the picture, with sizes proportional to its width."""
    width, height = image.size
    size = max(14, width // 55)
    first = (info["object"], info["details"])
    second = (" · ".join(x for x in (args.author, info["date"]) if x), args.note)
    big = font(size)
    # long texts on a narrow picture: reduce until left and right fit
    probe = ImageDraw.Draw(image)
    while size > 8 and probe.textlength("".join(first) + "    ", big) > width - 2 * size:
        size -= 1
        big = font(size)
    small, pad = font(max(8, int(size * 0.8))), size
    result = Image.new("RGB", (width, height + int(size * 2.6) + 2 * pad), (8, 8, 10))
    result.paste(image, (0, 0))
    draw = ImageDraw.Draw(result)
    for y, letters, (left, right), grey in ((height + pad, big, first, 225),
                                            (height + pad + int(size * 1.5), small, second, 160)):
        draw.text((pad, y), left, font=letters, fill=(grey,) * 3)
        draw.text((width - pad, y), right, font=letters, fill=(grey - 25,) * 3, anchor="ra")
    return result


def main():
    parser = argparse.ArgumentParser(description="Caption and metadata for an astronomy photo.")
    parser.add_argument("photo")
    parser.add_argument("--author", required=True)
    parser.add_argument("--stack", help="FITS file of the stack: object, exposure and date are read from here")
    parser.add_argument("--object", help="name to write, instead of the one in the stack")
    parser.add_argument("--details", help="technical data, instead of those in the stack")
    parser.add_argument("--note", default="", help="small text at the bottom right, e.g. the programs used")
    parser.add_argument("--out", help="output file (default: photo_caption.jpg)")
    parser.add_argument("--gps", action="store_true", help="write the exact position of the site in the file")
    args = parser.parse_args()
    info = data_from_stack(args.stack) if args.stack else dict(object="", details="", date="", place=(None, None))
    info["object"], info["details"] = args.object or info["object"], args.details or info["details"]
    if not info["object"]:
        sys.exit("I do not know the object: use --stack or --object")
    out = args.out or os.path.splitext(args.photo)[0] + "_caption.jpg"
    if os.path.abspath(out) == os.path.abspath(args.photo):
        sys.exit("--out must be a new file: I do not overwrite your photo")
    # convert() drops the old metadata: nothing travels that you did not choose
    image = Image.open(args.photo).convert("RGB")
    add_band(image, args, info).save(out, quality=95, subsampling=0, exif=make_exif(args, info))
    print(out)


if __name__ == "__main__":
    main()
