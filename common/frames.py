"""
Load the pictures of any telescope in one common form.

The other scripts never ask "is this a Seestar?". They ask this module for a
frame and get the colours, the scale and the time, whatever program or
telescope wrote the file. If your telescope writes something unusual, this is
the only place to change.

Author: Dino Baldi - MIT license
"""
import datetime as dt
import glob
import os
import re
from dataclasses import dataclass, field

import numpy as np
from astropy.io import fits

FITS_ENDINGS = (".fit", ".fits", ".fts")
ARCSEC_PER_RADIAN = 206264.8

# Only used when the header says nothing about the optics:
#   name in the header -> focal length (mm), pixel size (micron)
# The S50 value was measured on the stars; the others come from the data sheets.
KNOWN_OPTICS = {
    "S50 PRO": None,            # too new: better to ask than to guess
    "S30 PRO": (160.0, 2.9),
    "S50": (252.0, 2.9),
    "S30": (150.0, 2.9),
}


@dataclass
class Frame:
    path: str
    header: object
    rgb: np.ndarray             # height x width x 3, float32, half resolution
    background: float           # median of the raw pixels, in ADU
    mono: bool = False
    extra: dict = field(default_factory=dict)

    @property
    def green(self):
        """The channel to measure on: a Bayer sensor has twice as many greens."""
        return self.rgb[..., 1]


def list_frames(folder, recursive=False):
    """All the FITS files of a folder, in alphabetical (that is, time) order."""
    pattern = os.path.join(glob.escape(folder), "**" if recursive else "", "*")
    return sorted(p for p in glob.glob(pattern, recursive=recursive)
                  if p.lower().endswith(FITS_ENDINGS) and not os.path.basename(p).startswith("."))


def bayer_pattern(header, override=None):
    """The 2x2 colour mosaic as it really lies on the stored pixels.

    A trap that cost me an evening: N.I.N.A. writes RGGB plus "start one column
    to the right" (XBAYROFF=1), the Seestar app writes GRBG. They are the same
    mosaic! So the offsets must be applied before comparing anything.
    Returns something like "GRBG", or None for a monochrome sensor.
    """
    name = (override or str(header.get("BAYERPAT", ""))).strip().upper()
    if len(name) != 4 or set(name) != set("RGB"):
        return None
    if override:
        return name
    x, y = (int(float(header.get(k, 0) or 0)) for k in ("XBAYROFF", "YBAYROFF"))
    grid = [name[:2], name[2:]]
    return "".join(grid[(r + y) % 2][(c + x) % 2] for r in (0, 1) for c in (0, 1))


def split_bayer(raw, pattern):
    """Colour image at half resolution: each 2x2 cell becomes one pixel.

    There is no interpolation, so no invented detail: exactly what we want for
    measuring. The two greens are averaged, which also lowers their noise.
    """
    h, w = raw.shape[0] // 2 * 2, raw.shape[1] // 2 * 2
    planes = {"R": [], "G": [], "B": []}
    for i, colour in enumerate(pattern):
        planes[colour].append(raw[i // 2:h:2, i % 2:w:2])
    return np.dstack([np.mean(planes[c], axis=0) for c in "RGB"]).astype(np.float32)


def load_frame(path, bayer=None):
    """Read one sub-frame, colour or monochrome."""
    with fits.open(path, memmap=False) as f:
        hdu = next(h for h in f if h.data is not None)      # some programs use an extension
        header, data = hdu.header, hdu.data.astype(np.float32)
    background = float(np.median(data))
    if data.ndim == 3:                                      # already in colour
        rgb = np.moveaxis(data[:3], 0, 2)
        return Frame(path, header, rgb, background)
    pattern = bayer_pattern(header, bayer)
    if pattern:
        return Frame(path, header, split_bayer(data, pattern), background)
    h, w = data.shape[0] // 2 * 2, data.shape[1] // 2 * 2
    small = data[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    return Frame(path, header, np.dstack([small] * 3), background, mono=True)


def load_stack(path):
    """Read a finished linear stack: (height x width x 3 float32, header)."""
    with fits.open(path, memmap=False) as f:
        header, data = f[0].header, f[0].data.astype(np.float32)
    if data.ndim == 2:
        data = np.stack([data] * 3)
    return np.moveaxis(data[:3], 0, 2).copy(), header


def is_mirrored(header):
    """Does the picture need a flip to look like the sky?

    A FITS image normally starts from the bottom row, a TIFF or a JPEG from the
    top one. When a stack carries sky coordinates we can check instead of
    trusting: the sign of the determinant of the coordinate matrix tells
    whether, read top to bottom, the picture is already the right way round.
    Returns True (flip it), False (leave it) or None (no coordinates: unknown).
    """
    try:
        if "CD1_1" in header:
            det = header["CD1_1"] * header["CD2_2"] - header["CD1_2"] * header["CD2_1"]
        else:
            det = (header["CDELT1"] * header["CDELT2"]
                   * (header.get("PC1_1", 1) * header.get("PC2_2", 1)
                      - header.get("PC1_2", 0) * header.get("PC2_1", 0)))
    except KeyError:
        return None
    return det < 0


def upright(image, header, warn=print):
    """The stack the way we want to see it, never mirrored."""
    flip = is_mirrored(header)
    if flip is None:
        warn("Note: no sky coordinates in the header, I assume the usual bottom-up order. "
             "Compare the result with a photo of the same object: it could be mirrored.")
        flip = True
    return image[::-1].copy() if flip else image


# ----------------------------------------------------- useful header values ---

def get_number(header, *keys, default=None):
    for key in keys:
        try:
            return float(header[key])
        except (KeyError, ValueError, TypeError):
            continue
    return default


def exposure(header):
    return get_number(header, "EXPTIME", "EXPOSURE", default=0.0)


def start_time(header, path=""):
    """Start of the exposure (UTC) as a datetime without time zone."""
    text = str(header.get("DATE-OBS", "")).rstrip("Z")
    match = re.match(r"(\d{4}-\d\d-\d\d)T(\d\d:\d\d:\d\d)(\.\d{1,6})?", text)
    if match:
        return dt.datetime.fromisoformat(f"{match[1]}T{match[2]}{(match[3] or '.0').ljust(7, '0')}")
    # no date in the header: try the name of the file (Seestar and N.I.N.A. styles)
    match = re.search(r"(\d{4})-?(\d\d)-?(\d\d)[-_T](\d\d)-?(\d\d)-?(\d\d)", os.path.basename(path))
    return dt.datetime(*map(int, match.groups())) if match else None


def arcsec_per_pixel(header, focal=None, pixel=None):
    """Scale of the original pixels, or None if nobody knows.

    scale = pixel size / focal length, converted from radians to arcseconds.
    """
    focal = focal or get_number(header, "FOCALLEN")
    pixel = pixel or get_number(header, "XPIXSZ", "PIXSIZE1")
    if not (focal and pixel):
        name = f"{header.get('TELESCOP', '')} {header.get('INSTRUME', '')}".upper()
        optics = next((v for k, v in KNOWN_OPTICS.items() if k in name), None)
        if not optics:
            return None
        focal, pixel = focal or optics[0], pixel or optics[1]
    return ARCSEC_PER_RADIAN * pixel / 1000 / focal


def add_optics_options(parser):
    """--focal/--pixel/--bayer: for the telescopes that write short headers."""
    parser.add_argument("--focal", type=float, help="focal length in mm, if missing in the files")
    parser.add_argument("--pixel", type=float, help="pixel size in micron, if missing in the files")
    parser.add_argument("--bayer", help="colour mosaic (RGGB, GRBG...), if missing or wrong in the files")
