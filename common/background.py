"""
Model the sky background with a smooth surface, using only pixels of real sky.

Author: Dino Baldi - MIT license
"""
import numpy as np

from .stars import blur, mad


def smooth_terms(height, width, degree=3):
    """1, x, y, x2, xy, y2... for every pixel: the bricks of the surface."""
    y, x = np.mgrid[-1:1:height * 1j, -1:1:width * 1j].astype(np.float32)
    return np.stack([x ** i * y ** j for i in range(degree + 1) for j in range(degree + 1 - i)], -1)


def flatten(image, degree=3, sky_percent=45, step=12):
    """Subtract light pollution gradients from a linear RGB image.

    The surface is fitted only on the darkest part of the picture (the darkest
    `sky_percent` per cent, after having removed a first guess of the gradient)
    and then drawn everywhere. Under the nebula it is therefore an educated
    guess: that is why the degree must stay low. A more flexible surface would
    happily follow the nebula itself and delete it.
    """
    height, width = image.shape[:2]
    terms = smooth_terms(height, width, degree)
    small, small_terms = blur(image, step)[::step, ::step], terms[::step, ::step]
    grey = small.mean(2)

    # which pixels are sky? Repeat: guess the gradient, remove it, choose again
    residual = grey
    for _ in range(4):
        sky = residual <= np.percentile(residual, sky_percent)
        surface = np.linalg.lstsq(small_terms[sky], grey[sky], rcond=None)[0]
        residual = grey - small_terms @ surface

    result = image.copy()
    for c in range(3):                              # each colour has its own gradient
        plane, use = small[..., c], sky.copy()
        for _ in range(4):
            surface = np.linalg.lstsq(small_terms[use], plane[use], rcond=None)[0]
            error = plane - small_terms @ surface
            use = sky & (np.abs(error) < 2.5 * mad(error[use]) + 1e-12)
        result[..., c] -= terms @ surface
    return result
