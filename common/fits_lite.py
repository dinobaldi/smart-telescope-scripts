"""
Read FITS headers and write simple FITS images with nothing but plain Python.

Why not astropy? Because the capture scripts often run on the old laptop that
sits next to the telescope. Mine has a bare Python on it: no numpy, no astropy.
The FITS format is so simple that for "one 16-bit image plus a header" we can
do it by hand in a few lines, and it is a nice way to learn how a FITS file is
made:

  * the header is plain text, in "cards" of exactly 80 characters;
  * header and data are both padded to multiples of 2880 bytes
    (a leftover from the days of magnetic tapes);
  * numbers are big-endian, that is with the most significant byte first.

For everything that needs real maths on the pixels, use common/frames.py.

Author: Dino Baldi - MIT license
"""
import array
import os
import re
import sys

BLOCK = 2880
CARD = 80


# ---------------------------------------------------------------- reading ---

def read_header(path):
    """Return the main header as a dictionary {keyword: text}.

    Values stay as text on purpose: the caller knows whether it wants a number.
    Only the first blocks of the file are read, so scanning thousands of
    frames is quick even on a slow external disk.
    """
    header = {}
    with open(path, "rb") as f:
        while True:
            block = f.read(BLOCK)
            if len(block) < BLOCK:
                raise ValueError(f"{path}: the header is truncated")
            for i in range(0, BLOCK, CARD):
                card = block[i:i + CARD].decode("latin1")
                key = card[:8].strip()
                if key == "END":
                    return header
                if card[8] != "=":          # COMMENT, HISTORY, blank cards
                    continue
                value = card[10:].strip()
                text = re.match(r"'((?:[^']|'')*)'", value)
                if text:                    # inside a text '' means one quote
                    value = text.group(1).replace("''", "'").strip()
                else:                       # number: a slash starts the comment
                    value = value.split("/")[0].strip()
                header.setdefault(key, value)


def number(header, *keys, default=None):
    """First of the given keywords that holds a valid number.

    Different programs use different names for the same thing (EXPTIME or
    EXPOSURE, for instance), so I always ask for a list of candidates.
    """
    for key in keys:
        try:
            return float(header[key])
        except (KeyError, ValueError, TypeError):
            continue
    return default


# ---------------------------------------------------------------- writing ---

def card(key, value, comment=""):
    """Build one 80-character header card."""
    if isinstance(value, bool):             # must come before int: True is an int!
        text = f"{'T' if value else 'F':>20}"
    elif isinstance(value, (int, float)):
        text = f"{value:>20}"
    else:
        # FITS wants quotes doubled inside a string: Bode's -> Bode''s
        text = f"'{str(value).replace(chr(39), chr(39) * 2):<8}'".ljust(20)
    line = f"{key:<8}= {text}" + (f" / {comment}" if comment else "")
    return line[:CARD].ljust(CARD)


def alpaca_to_rows(data, width, height):
    """Turn an Alpaca image (column after column) into rows, as FITS wants.

    `data` holds unsigned 16-bit little-endian pixels ordered as [x][y].
    Slicing with a step does the transposition at C speed: a plain double loop
    over two million pixels would take seconds on a slow laptop.
    """
    pixels = array.array("H")
    pixels.frombytes(data)
    if sys.byteorder == "big":
        pixels.byteswap()
    return array.array("H", b"".join(pixels[y::height].tobytes() for y in range(height)))


def write_image(path, rows, width, height, cards):
    """Write a 16-bit image. `rows` is an array('H') ordered row by row.

    The file is first written with a temporary name and then renamed. Renaming
    is instantaneous, so a program that is watching the folder (a live stacker,
    for example) can never pick up a half-written frame.
    """
    big_endian = array.array("H", rows)
    if sys.byteorder == "little":
        big_endian.byteswap()
    raw = big_endian.tobytes()

    # FITS has no unsigned 16-bit integers: by convention we store value-32768
    # and write BZERO=32768. Subtracting 32768 is the same as flipping the top
    # bit, so one single XOR on a gigantic integer converts the whole picture.
    # It looks like a trick, and it is, but it takes milliseconds.
    flip = int.from_bytes(b"\x80\x00" * (width * height), "big")
    raw = (int.from_bytes(raw, "big") ^ flip).to_bytes(len(raw), "big")
    raw += b"\0" * (-len(raw) % BLOCK)

    mandatory = [card("SIMPLE", True), card("BITPIX", 16), card("NAXIS", 2),
                 card("NAXIS1", width), card("NAXIS2", height),
                 card("BZERO", 32768), card("BSCALE", 1)]
    header = "".join(mandatory + list(cards)) + "END".ljust(CARD)
    header = header.ljust(-(-len(header) // BLOCK) * BLOCK).encode("ascii", "replace")

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + ".tmp", "wb") as f:
        f.write(header + raw)
    os.replace(path + ".tmp", path)
