#!/usr/bin/env python3
"""
siril_starless.py - separate the stars and give the nebula its own stretch

A nebula wants a strong stretch, the stars a gentle one: together they fight.
StarNet (free) paints the stars away; this script stretches the two pictures
separately and puts them back together. From the same stack you get up to three
versions to choose from:

    natural   the ordinary stretch, with a slightly lighter sky
    nebula    strong stretch on the nebula only, stars kept small
    hoo       red = hydrogen, green and blue = oxygen (dual-band filters only)

    python siril_starless.py result/work_*/cleaned.fit --out variants --starnet /path/of/starnet2
    python siril_starless.py cleaned.fit --out variants --versions nebula hoo
    python siril_starless.py cleaned.fit --out variants --calibrate --catalog D:/Catalogs --sensor "ZWO Seestar S50"

It needs Siril 1.4 and StarNet. The linear files starless_base.fit and
starmask_base.fit stay in the folder: they are the ingredients of
starless_finish.py and gentle_nebula.py.

Author: Dino Baldi - MIT license
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common.siril import Siril, add_siril_options, colour_methods

# "Screen" blending: 1-(1-a)*(1-b). Two lights are added without ever going
# beyond white, as when two projectors shine on the same wall.
SCREEN = 'pm "1-(1-${}$)*(1-$stars$)"'

SEPARATE = """
set core.starnet_exe={starnet}
starnet -stretch
"""

STARS = """
load starmask_base
asinh -human 400 0
save stars
"""

# icc_assign: the numbers are already stretched for the eye. Without saying so,
# after PCC Siril would "convert" them again and the sky would become grey.
NATURAL = """
load base
autostretch -linked -2.8 {sky:g}
satu 0.6 0
icc_assign sRGB
savetif natural
savejpg natural 95
"""

NEBULA = """
load starless_base
denoise -mod=0.8
autostretch -linked -2.2 {sky:g}
satu 0.9 0
save nebula_only
""" + SCREEN.format("nebula_only") + """
icc_assign sRGB
savetif nebula
savejpg nebula 95
"""

# In a dual-band filter the hydrogen line (656 nm) falls on the red pixels and
# the oxygen one (501 nm) between green and blue: hence the average of the two.
HOO = """
load starless_base
denoise -mod=0.8
split raw_r raw_g raw_b
pm "0.5*$raw_g$+0.5*$raw_b$"
save raw_o
load raw_r
autostretch -2.2 {sky:g}
save ha
load raw_o
autostretch -2.2 {oxygen:g}
save oiii
pm "0.35*$ha$+0.65*$oiii$"
save mix
rgbcomp ha mix oiii -out=palette
load palette
satu 0.6 0
save palette
""" + SCREEN.format("palette") + """
icc_assign sRGB
savetif hoo
savejpg hoo 95
"""


def main():
    parser = argparse.ArgumentParser(description="Starless versions of a linear stack, with Siril and StarNet.")
    parser.add_argument("stack", help="linear stack, gradient already removed (cleaned.fit of siril_stack.py)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--versions", nargs="+", choices=("natural", "nebula", "hoo"), default=["natural", "nebula"])
    parser.add_argument("--starnet", help="path of the StarNet program, if not already set in Siril")
    parser.add_argument("--calibrate", action="store_true", help="also calibrate the colours (best with --catalog, --sensor and --filter)")
    parser.add_argument("--sky", type=float, default=0.20, help="brightness of the sky (default 0.20)")
    parser.add_argument("--dry-run", action="store_true", help="write the Siril scripts without running them")
    add_siril_options(parser)
    args = parser.parse_args()

    siril = Siril(args.out, args, args.dry_run)
    start = siril.path("start.fit")
    if os.path.abspath(args.stack) != start:
        shutil.copy2(args.stack, start)
    methods = colour_methods(siril, args) if args.calibrate else []
    for number, (name, commands) in enumerate(methods + [("original", [])], 1):
        if siril.run(f"1-base-{number}", "\n".join(["load start", *commands, "rmgreen", "save base"])):
            print("Colours:", name)
            break
    else:
        sys.exit(f"Siril cannot prepare the picture: see the 1-base logs in {siril.folder}")
    separation = SEPARATE.format(starnet=args.starnet.replace("\\", "/")) if args.starnet else "starnet -stretch"
    if not siril.run("2-separate", "load base\n" + separation.strip() + "\n" + STARS.strip()):
        sys.exit(f"StarNet did not work: see {siril.path('2-separate.log')}")
    recipes = {"natural": NATURAL, "nebula": NEBULA, "hoo": HOO}
    for name in args.versions:
        ok = siril.run("3-" + name, recipes[name].format(sky=args.sky, oxygen=args.sky * 0.9))
        print(f"{name}: {siril.path(name + '.jpg') if ok else 'failed, see 3-' + name + '.log'}")


if __name__ == "__main__":
    main()
