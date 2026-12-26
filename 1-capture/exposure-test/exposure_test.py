#!/usr/bin/env python3
"""
exposure_test.py - 10, 20, 30 or 60 seconds? Measure it, do not guess

Longer exposures waste less time in downloads, but if the mount jumps or the
field rotates the stars become little lines. Where is the best compromise? It
depends on YOUR telescope, YOUR network and YOUR mount: this script takes a few
frames for every duration and prints a table that answers the question.

    python exposure_test.py
    python exposure_test.py --exposures 10,20,30,60 --frames 5 --mode safe

If numpy, OpenCV and astropy are installed it also measures the shape of the
stars; without them you still get the times.

Author: Dino Baldi - MIT license
"""
import argparse
import glob
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "fast-capture"))
from common.alpaca import add_connection_options, connect
from fast_capture import Session, run_series        # same engine used for the real night

try:
    from common.frames import load_frame
    from common.stars import remove_hot_pixels, summarise
except ImportError:
    load_frame = None


def star_quality(folder, trailed_above):
    """(median stars, median elongation, trailed frames) of a folder."""
    results = [summarise(remove_hot_pixels(load_frame(p).rgb)[..., 1])
               for p in sorted(glob.glob(os.path.join(folder, "*.fit")))]
    if not results:
        return None
    middle = len(results) // 2
    return (sorted(r[0] for r in results)[middle], sorted(r[1] for r in results)[middle],
            sum(r[1] > trailed_above for r in results), len(results))


def main():
    parser = argparse.ArgumentParser(description="Compare exposure times on the real sky.")
    add_connection_options(parser)
    parser.add_argument("--exposures", default="10,20,30,60", help="durations to try, in seconds")
    parser.add_argument("--frames", type=int, default=4, help="frames for each duration (default 4)")
    parser.add_argument("--gain", type=int)
    parser.add_argument("--mode", choices=("fast", "safe"), default="fast")
    parser.add_argument("--trailed", type=float, default=1.8, help="elongation above which a frame is lost")
    parser.add_argument("--out", default="exposure-test", help="where to keep the test frames")
    args = parser.parse_args()

    scope = connect(args.host, args.port)
    print(f"{'exposure':>8} {'cycle':>8} {'shutter open':>13}   stars")
    for seconds in (float(x) for x in args.exposures.split(",")):
        folder = os.path.join(args.out, f"{seconds:g}s")
        session = Session(scope, folder, "exposure test", seconds, args.gain)
        begin = time.time()
        saved, error = run_series(session, lambda n: n < args.frames, args.mode == "fast", log=lambda m: None)
        if not saved:
            print(f"{seconds:7g}s   failed: {error}")
            continue
        cycle = (time.time() - begin) / saved
        line = f"{seconds:7g}s {cycle:7.1f}s {100 * seconds / cycle:12.0f}%"
        quality = star_quality(folder, args.trailed) if load_frame else None
        if quality:
            stars, elongation, lost, n = quality
            # The number that matters: seconds of GOOD light for each hour of night
            useful = 3600 * seconds / cycle * (1 - lost / n)
            line += (f"   {stars} stars, elongation {elongation:.2f}, {lost}/{n} trailed"
                     f" -> about {useful / 60:.0f} good minutes per hour")
        print(line + (f"   (stopped early: {error})" if error else ""), flush=True)
    print("\nWith few frames the count of the trailed ones is only a hint: "
          "use --frames 20 before taking a decision for the whole season.")


if __name__ == "__main__":
    main()
