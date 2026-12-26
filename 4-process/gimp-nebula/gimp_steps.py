"""
The steps executed INSIDE GIMP 3 by gimp_nebula.py. Do not run this file alone.

The settings arrive in the environment variable NEBULA (a small JSON text).

Author: Dino Baldi - MIT license
"""
import json
import os
import time

from gi.repository import Gimp, Gio

S = json.loads(os.environ["NEBULA"])
VALUE = Gimp.HistogramChannel.VALUE
QUIET = Gimp.RunMode.NONINTERACTIVE
began = time.time()


def step(text):
    print(f"STEP {time.time() - began:5.1f}s {text}", flush=True)


def apply(layer, operation, **options):
    """Run a GEGL operation (the image engine of GIMP) and merge it in the layer."""
    effect = Gimp.DrawableFilter.new(layer, operation, operation)
    config = effect.get_config()
    for name, value in options.items():
        config.set_property(name.replace("_", "-"), value)
    effect.update()
    layer.merge_filter(effect)
    step(operation)


def percentile(layer, wanted):
    """The brightness below which there is a fraction `wanted` of the pixels.

    GIMP only answers "how many pixels are below X", so I search by halving the
    interval, like guessing a number by asking "higher or lower?".
    """
    low, high = 0.0, 1.0
    for _ in range(16):
        middle = (low + high) / 2
        if layer.histogram(VALUE, 0, middle)[6] < wanted:
            low = middle
        else:
            high = middle
    return (low + high) / 2


image = Gimp.file_load(QUIET, Gio.File.new_for_path(S["photo"]))
original = image.get_layers()[0]
original.set_name("Original")

# Layer 1: the same picture with less grain
clean = original.copy()
clean.set_name("Clean sky")
image.insert_layer(clean, None, 0)
apply(clean, "gegl:denoise-dct", sigma=S["denoise"])

# Layer 2: contrast, light and colour, visible only on the nebula
nebula = clean.copy()
nebula.set_name("Nebula: light, contrast, colour")
image.insert_layer(nebula, None, 0)

# The mask is the nebula itself: median (removes the stars), then a blur
mask = nebula.create_mask(Gimp.AddMaskType.COPY)
nebula.add_mask(mask)
apply(mask, "gegl:median-blur", radius=9)
apply(mask, "gegl:gaussian-blur", std_dev_x=10.0, std_dev_y=10.0)
nebula.set_edit_mask(False)

apply(nebula, "gegl:gaussian-blur", std_dev_x=0.8, std_dev_y=0.8)
apply(nebula, "gegl:unsharp-mask", std_dev=25.0, scale=S["contrast"])      # large clouds
apply(nebula, "gegl:unsharp-mask", std_dev=4.0, scale=S["contrast"] / 3)   # filaments

# The curve is anchored to the measured sky: the background stays where it is
# and only what lies just above it is lifted. The same settings therefore work
# on dark and on bright pictures.
sky = nebula.histogram(VALUE, 0, 1)[3]
lift = S["lift"]
nebula.curves_spline(VALUE, [0, 0, sky * .85, sky * .8, sky * 1.35, sky * 1.35 + lift * .7,
                             sky * 2.4, sky * 2.4 + lift, .65, .65 + lift * .5, 1, 1])
apply(nebula, "gegl:saturation", scale=S["saturation"])

# Mask levels from percentiles: black where there is only sky, white on the
# brightest part of the nebula
black, white = percentile(mask, S["mask_from"]), percentile(mask, S["mask_to"])
mask.levels(VALUE, black, white, True, 1.0, 0.0, 1.0, True)
nebula.set_edit_mask(False)
nebula.set_mode(Gimp.LayerMode.LIGHTEN_ONLY)       # it can only add light: no dark rings
step(f"sky {sky:.3f}, mask from {black:.3f} to {white:.3f}")

# The .xcf keeps all the layers: open it and change what you like
Gimp.file_save(QUIET, image, Gio.File.new_for_path(S["out"] + ".xcf"), None)
flat = image.duplicate()
flat.flatten()
Gimp.file_save(QUIET, flat, Gio.File.new_for_path(S["out"] + ".tif"), None)
step("FINISHED")
