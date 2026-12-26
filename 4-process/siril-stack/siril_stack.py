#!/usr/bin/env python3
"""
siril_stack.py - from a folder of frames to a finished picture, with Siril

One command does the whole classic recipe: calibrate, align, stack, remove the
gradient, calibrate the colours on real stars, stretch, save. When a step fails
(no internet, a difficult field) the script tries the next best way instead of
stopping: in the morning there is always a picture.

    python siril_stack.py clean --out result
    python siril_stack.py night1 night2 night3 --out result --align sky
    python siril_stack.py panels --out result --mosaic
    python siril_stack.py clean --out result --dry-run      only write the Siril scripts

It needs Siril 1.4 (free). GraXpert is optional: if you have it, give its path
with --graxpert for a better gradient and noise removal.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cover-crop"))
from common.siril import Siril, add_siril_options, colour_methods, option, quote

ENDINGS = (".fit", ".fits", ".fts")


def gather(folders, destination):
    """Put all the frames in one folder, with a progressive number.

    Hard links and not copies: they take no space and no time. Where the disk
    does not allow them (another drive, a memory stick) they become copies.
    """
    os.makedirs(destination, exist_ok=True)
    count = 0
    for folder in folders:
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(ENDINGS) and not name.startswith("."):
                count += 1
                source = os.path.realpath(os.path.join(folder, name))
                target = os.path.join(destination, f"{count:05d}.fit")
                try:
                    os.link(source, target)
                except OSError:
                    shutil.copy2(source, target)
    return count


def stack_commands(args, frames, align, catalog, roundness=True):
    """The first script: from the raw frames to the linear stack."""
    masters = ""
    for kind in ("dark", "flat"):
        if getattr(args, kind):
            masters += " " + option(kind, getattr(args, kind))
    # Without a dark, the hot pixels are left to the rejection of the stacking:
    # it works because the sky moves a little from one frame to the next.
    prepare = [f"cd {quote(frames)}", f"convert light {option('out', args.work)}", f"cd {quote(args.work)}",
               f"calibrate light_ -debayer -cfa -equalize_cfa{masters}" if not args.mono
               else f"calibrate light_{masters}"]
    if align == "sky":
        # Each frame is solved on its own against the Gaia catalogue. Necessary
        # when the nights have different framings or rotations: aligning on the
        # stars of one reference frame, whole nights were thrown away.
        # The relaxed star detection matters: with the default one, on an
        # evening of mine 51 frames out of 73 were solved, like this all 73.
        prepare += ["setfindstar -relax=on -sigma=0.7 -roundness=0.3",
                    "seqplatesolve pp_light_ -force" + (" -catalog=localgaia" if catalog else ""),
                    "setfindstar reset"]
    else:
        prepare += ["register pp_light_ -2pass"]
    return prepare + align_and_stack(args, align, roundness)


def align_and_stack(args, align, roundness=True):
    keep = f"-filter-fwhm={args.keep}%" + (f" -filter-round={args.keep}%" if roundness else "")
    framing = "max" if args.mosaic else "cog"       # max = whole canvas, cog = centre of the frames
    blend = " -maximize -feather=60" if args.mosaic else ""     # soft joints between the panels
    lines = [f"seqapplyreg pp_light_ {keep} -framing={framing}",
             f"stack r_pp_light_ rej 3 3 -norm=addscale -output_norm -rgb_equal -32b -weight=wfwhm{blend} -out=stack",
             "load stack"]
    if align == "stars":
        # Aligned on the stars, the stack keeps the row order of the raw frames
        # and comes out mirrored; aligned on the sky it is already straight.
        lines.append("mirrorx -bottomup")
    return lines + ["save linear"]


def make_stack(siril, args, frames, align):
    if siril.run("1-stack", "\n".join(stack_commands(args, frames, align, siril.catalog))):
        return True
    # Two problems have a known remedy. The aligned frames are already on disk,
    # so the second attempt starts from there.
    log = siril.text("1-stack")
    if "No image selected" in log:
        print("The roundness filter rejected everything: trying without it")
        return siril.run("1-stack-again", "\n".join(align_and_stack(args, align, roundness=False)))
    if "Reference image was not platesolved" in log:
        solved = re.search(r"pp_light_0*(\d+)\D[^\n]*platesolved and updated", log)
        if solved:
            print(f"The reference frame could not be solved: using number {solved[1]}")
            return siril.run("1-stack-again", "\n".join([f"setref pp_light_ {solved[1]}"]
                                                       + align_and_stack(args, align, roundness=False)))
    return False


def crop_borders(siril, args, align):
    """Cut the borders covered by few frames: their noise would mislead both the
    gradient removal and the stretch."""
    limit = args.crop
    if limit is None:
        limit = 3.3 if args.mosaic else 2.5 if align == "sky" and len(args.frames) > 1 else 0
    if not limit:
        return
    from cover_crop import best_rectangle
    box = best_rectangle(siril.path("linear.fit"), limit)
    if box:
        print("Cropping the badly covered borders:", *box)
        siril.run("2-crop", "load linear\nsave linear_whole\ncrop {} {} {} {}\nsave linear".format(*box))


def graxpert(program, folder, gpu):
    """Artificial intelligence for gradient and noise, on the linear stack.

    On the graphics card it is much faster, but it wants about 3 GB free: if a
    game or another AI program is using it, the processor is slow but safe.
    """
    steps = [["linear.fit", "-cmd", "background-extraction", "-output", "gx_1",
              "-correction", "Subtraction", "-smoothing", "0.5"],
             ["gx_1.fits", "-cmd", "denoising", "-output", "gx_2", "-strength", "0.6"]]
    with open(os.path.join(folder, "3-graxpert.log"), "w", encoding="utf-8") as log:
        for step in steps:
            try:
                code = subprocess.run([program, step[0], "-cli", *step[1:], "-gpu", gpu], cwd=folder, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=3600).returncode
            except (OSError, subprocess.TimeoutExpired) as e:
                print("GraXpert:", e)
                return False
            if code or not os.path.exists(os.path.join(folder, step[4] + ".fits")):
                return False
    shutil.copy2(os.path.join(folder, "gx_2.fits"), os.path.join(folder, "cleaned.fit"))
    return True


def clean(siril, args):
    if args.graxpert and not args.dry_run and graxpert(args.graxpert, siril.folder, "false" if args.no_gpu else "true"):
        return "GraXpert"
    commands = "load linear\nsubsky -rbf -samples=20 -tolerance=1.0 -smooth=0.5\ndenoise -mod=1 -vst\nsave cleaned"
    if siril.run("3-clean", commands):
        return "Siril"
    # a field full of nebula leaves no sky for the samples: simpler surface
    if siril.run("3-clean-again", "load linear\nsubsky 1\nsave cleaned"):
        return "Siril, simple gradient"
    return None


def finish(siril, args):
    """Colour calibration and stretch, from the most precise method to none."""
    last = ["rmgreen", f"autostretch -linked -2.8 {args.brightness:g}", f"satu {args.saturation:g} 0",
            # The numbers are already stretched for the eye. If I do not say so, after
            # PCC Siril "converts" them once more, and the sky becomes grey.
            "icc_assign sRGB", "savetif final", "savejpg final 95"]
    if args.mono:
        last = last[1:2] + last[3:]
        return "mono" if siril.run("4-finish", "\n".join(["load cleaned", *last])) else None
    methods = colour_methods(siril, args) + [("not calibrated", [])]
    for number, (name, commands) in enumerate(methods, 1):
        if siril.run(f"4-finish-{number}", "\n".join(["load cleaned", *commands, "save coloured", *last])):
            return name
        print(f"Colour: {name} did not work, trying the next method")
    return None


def main():
    parser = argparse.ArgumentParser(description="Stack and process a folder of frames with Siril 1.4.")
    parser.add_argument("frames", nargs="+", help="one or more folders of light frames (one per night, for example)")
    parser.add_argument("--out", required=True, help="folder for the results")
    parser.add_argument("--dark", help="master dark (a FITS file, not a folder)")
    parser.add_argument("--flat", help="master flat")
    parser.add_argument("--align", choices=("auto", "stars", "sky"), default="auto",
                        help="stars = one night; sky = many nights or mosaics (default: auto)")
    parser.add_argument("--mosaic", action="store_true", help="keep the whole canvas")
    parser.add_argument("--mono", action="store_true", help="monochrome camera")
    parser.add_argument("--keep", type=int, default=90, help="best frames to keep, in %% (default 90)")
    parser.add_argument("--crop", type=float, help="noise limit for the borders, 0 = never (default: automatic)")
    parser.add_argument("--graxpert", help="path of GraXpert, if you want to use it")
    parser.add_argument("--no-gpu", action="store_true", help="GraXpert on the processor (graphics card busy or missing)")
    parser.add_argument("--brightness", type=float, default=0.12, help="brightness of the sky (default 0.12)")
    parser.add_argument("--saturation", type=float, default=0.5)
    parser.add_argument("--keep-work", action="store_true", help="do not delete the intermediate frames")
    parser.add_argument("--dry-run", action="store_true", help="write the Siril scripts without running them")
    add_siril_options(parser)
    args = parser.parse_args()

    began = time.time()
    # a new folder each time: a sequence left by a previous run would confuse Siril
    args.work = os.path.join(os.path.abspath(args.out), time.strftime("work_%Y%m%d-%H%M%S"))
    siril = Siril(args.work, args, args.dry_run)
    frames = os.path.join(args.work, "frames")
    count = gather(args.frames, frames)
    if count < 5:
        sys.exit(f"Only {count} frames: at least 5 are needed.")
    align = args.align
    if align == "auto":
        align = "sky" if args.mosaic or len(args.frames) > 1 else "stars"
    print(f"{count} frames, aligned on the {align}")

    if not make_stack(siril, args, frames, align):
        sys.exit(f"Stacking failed. The reason is in {siril.path('1-stack.log')}")
    print(f"Stack ready ({(time.time() - began) / 60:.0f} min)")
    if not args.keep_work and not args.dry_run:
        # our own intermediate files, several GB: never the original frames
        for name in os.listdir(args.work):
            if re.fullmatch(r"(r_)?(pp_)?light_\d+\.fit", name):
                os.remove(os.path.join(args.work, name))
        shutil.rmtree(frames)
    if not args.dry_run:
        crop_borders(siril, args, align)
    cleaned = clean(siril, args)
    colour = cleaned and finish(siril, args)
    if not colour:
        sys.exit(f"Finishing failed: look at the .log files in {args.work}")
    if args.dry_run:
        print(f"Dry run: the scripts are in {args.work}")
        return
    for name in ("final.jpg", "final.tif", "linear.fit"):
        shutil.copy2(siril.path(name), os.path.join(args.out, name))
    print(f"Done in {(time.time() - began) / 60:.0f} min. Gradient: {cleaned}. Colour: {colour}. "
          f"Look at {os.path.join(args.out, 'final.jpg')}")


if __name__ == "__main__":
    main()
