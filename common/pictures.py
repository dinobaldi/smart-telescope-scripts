"""
Read and write finished pictures (TIFF, PNG, JPEG) as numbers between 0 and 1.

Author: Dino Baldi - MIT license
"""
import os

import cv2
import numpy as np


def read_picture(path):
    """(height x width x 3 float32 RGB between 0 and 1).

    OpenCV reads the colours in the order blue, green, red: I turn them round
    immediately, so in the rest of the code red is always number 0.
    """
    data = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if data is None:
        raise SystemExit(f"I cannot read {path}")
    top = {np.dtype("uint8"): 255.0, np.dtype("uint16"): 65535.0}.get(data.dtype, 1.0)
    if data.ndim == 2:
        data = np.dstack([data] * 3)
    return data[..., 2::-1].astype(np.float32) / top


def write_picture(path, image, quality=95):
    """16 bit for TIFF and PNG (you can still work on them), 8 bit for JPEG."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    image = np.clip(np.nan_to_num(image), 0, 1)[..., ::-1]
    if path.lower().endswith((".jpg", ".jpeg")):
        cv2.imwrite(path, (image * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, quality])
    else:
        cv2.imwrite(path, (image * 65535 + 0.5).astype(np.uint16))


def soft_limit(image, start=0.9):
    """Bend the highest values instead of cutting them: no burnt patches."""
    room = 1 - start
    return np.where(image > start, start + room * np.tanh((image - start) / room), image)


def screen(a, b):
    """Add two lights without going beyond white: 1-(1-a)(1-b)."""
    return 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1))
