"""
Find the stars, judge their shape, and match two star fields.

Everything here works on the half-resolution green channel given by
common/frames.py, so "one pixel" means two pixels of the sensor.

Author: Dino Baldi - MIT license
"""
import cv2
import numpy as np


def mad(values):
    """A standard deviation that does not get scared by the stars.

    The usual formula is ruined by a handful of very bright pixels. The median
    of the distances from the median ignores them; 1.4826 is the factor that
    makes the two agree on ordinary noise.
    """
    values = values[np.isfinite(values)]
    return float(1.4826 * np.median(np.abs(values - np.median(values)))) if values.size else 0.0


def blur(image, sigma):
    return cv2.GaussianBlur(image, (0, 0), sigma)


def remove_hot_pixels(rgb, limit=12):
    """Replace isolated crazy pixels with the median of their neighbours.

    A star is spread on several pixels, a hot pixel stands alone: so I only
    touch a pixel when it sticks out AND its neighbourhood is dark. Without the
    second condition the cores of the bright stars would be cut off.
    """
    clean = rgb.copy()
    for c in range(rgb.shape[2]):
        plane = rgb[..., c]
        around = cv2.medianBlur(plane, 3)
        excess = plane - around
        noise = mad(excess) or 1.0
        on_a_star = around > np.median(around) + 6 * noise
        clean[..., c] = np.where((np.abs(excess) > limit * noise) & ~on_a_star, around, plane)
    return clean


def star_shapes(green, sigma=8, min_area=6, max_area=400):
    """Measure every star: returns an array with columns (elongation, radius).

    For each blob above the noise I compute how the light is spread around its
    centre (the second moments). The two eigenvalues of that little matrix are
    the "length" and the "width" of the star:
      * elongation = length / width. 1 is a round star, 2 a clear trail;
      * radius     = twice the flux-weighted mean distance from the centre, in
        pixels. It grows when the focus is off. I use it to compare frames of
        the same telescope, not as an absolute measurement.
    """
    smooth = blur(green, 0.6) - np.median(green)
    noise = mad(smooth) or 1.0
    n, labels, boxes, _ = cv2.connectedComponentsWithStats((smooth > sigma * noise).astype(np.uint8))
    shapes = []
    for i in range(1, n):                           # 0 is the background
        x, y, w, h, area = boxes[i]
        if not min_area <= area <= max_area:        # noise, or a huge halo
            continue
        window = np.s_[y:y + h, x:x + w]
        light = np.where(labels[window] == i, smooth[window], 0)
        total = light.sum()
        yy, xx = np.indices(light.shape)
        dy, dx = yy - (light * yy).sum() / total, xx - (light * xx).sum() / total
        sxy = (light * dx * dy).sum() / total
        width2, length2 = np.linalg.eigvalsh([[(light * dx * dx).sum() / total, sxy],
                                              [sxy, (light * dy * dy).sum() / total]])
        shapes.append((np.sqrt(length2 / max(width2, 0.05)),
                       2 * (light * np.hypot(dx, dy)).sum() / total))
    return np.array(shapes).reshape(-1, 2)


def summarise(green):
    """(number of stars, median elongation, median radius) of a frame."""
    shapes = star_shapes(green)
    if not len(shapes):
        return 0, 9.0, 9.0                          # "no stars" must look bad
    elongation, radius = np.median(shapes, axis=0)
    return len(shapes), float(elongation), float(radius)


def brightest_stars(green, count=45):
    """Positions (x, y) of the brightest stars, brightest first."""
    # small blur minus large blur: keeps the stars, drops nebulae and gradients
    points = blur(green, 1.2) - blur(green, 15)
    noise = mad(points) or 1.0
    _, _, boxes, _ = cv2.connectedComponentsWithStats((points > 6 * noise).astype(np.uint8))
    height, width = green.shape
    found = []
    for x, y, w, h, area in boxes[1:]:
        if not 4 <= area <= 600 or x <= 3 or y <= 3 or x + w >= width - 3 or y + h >= height - 3:
            continue                                # near the border the centre is wrong
        light = np.clip(points[y:y + h, x:x + w], 0, None)
        yy, xx = np.indices(light.shape)
        total = light.sum()
        found.append((total, x + (light * xx).sum() / total, y + (light * yy).sum() / total))
    found.sort(reverse=True)
    return np.array(found[:count], np.float32).reshape(-1, 3)[:, 1:]


def match_stars(reference, stars, tolerance=2.0, minimum=8):
    """Rotation and shift that bring the reference stars onto the new ones.

    How it works, without catalogues or magic:
      1. take two stars of the reference and measure their distance;
      2. look in the new frame for pairs of stars at the same distance;
      3. each candidate pair suggests a rotation and a shift: try it on all the
         other stars and count how many fall in the right place;
      4. keep the suggestion with most votes and polish it with least squares.
    It copes with any rotation, so also with alt-azimuth field rotation and
    with a mount that has been moved between two sessions. The scale is taken
    as fixed: same telescope, same focal length.

    Positions are handled as complex numbers (x + iy): a rotation then becomes
    one multiplication, and the code stays short.
    Returns (2x3 matrix or None, number of stars in common).
    """
    if len(reference) < minimum or len(stars) < minimum:
        return None, 0
    a = reference[:, 0] + 1j * reference[:, 1]
    b = stars[:, 0] + 1j * stars[:, 1]
    distances = np.abs(b[:, None] - b[None])
    best, answer = 0, None
    bright = min(25, len(a))
    # brightest pairs first: they are the most likely to be in both frames
    pairs = sorted(((i, j) for i in range(bright) for j in range(i)), key=sum)
    for i, j in pairs:
        d = abs(a[i] - a[j])
        if d < 60:                                  # too close: the angle would be vague
            continue
        k, m = np.where(np.abs(distances - d) < tolerance)
        if not len(k):
            continue
        rotation = (b[k] - b[m]) / (a[i] - a[j])
        rotation /= np.abs(rotation)                # keep the angle, forget the scale
        shift = (b[k] + b[m]) / 2 - rotation * (a[i] + a[j]) / 2
        moved = rotation[:, None] * a[None] + shift[:, None]
        votes = (np.abs(moved[..., None] - b).min(-1) < tolerance).sum(1)
        winner = int(votes.argmax())
        if votes[winner] > best:
            best, answer = int(votes[winner]), (rotation[winner], shift[winner])
        if best >= max(minimum, 0.6 * min(len(a), len(b))):
            break                                   # convincing enough, stop here
    if best < minimum:
        return None, best

    rotation, shift = answer
    for _ in range(3):
        error = np.abs((rotation * a + shift)[:, None] - b)
        nearest, good = error.argmin(1), error.min(1) < tolerance
        x, y = a[good], b[nearest[good]]
        rotation = ((y - y.mean()) * np.conj(x - x.mean())).sum()
        rotation /= abs(rotation)
        shift = y.mean() - rotation * x.mean()
    matrix = np.float32([[rotation.real, -rotation.imag, shift.real],
                         [rotation.imag, rotation.real, shift.imag]])
    return matrix, int(good.sum())


def warp_to_reference(image, matrix, size=None):
    """Move a frame onto the reference, using the matrix of match_stars()."""
    height, width = size or image.shape[:2]
    return cv2.warpAffine(image, matrix, (width, height),
                          flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
