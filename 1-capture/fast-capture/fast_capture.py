#!/usr/bin/env python3
"""
fast_capture.py - expose while the previous frame is still downloading

Capture programs normally work like this:

    expose 20 s -> download 10 s -> save, measure -> expose again

On a smart telescope the download goes through Wi-Fi and is slow, so a good
part of the night is spent waiting. On my Seestar S50 a 20-second frame took
35 seconds from one start to the next: 43% of the clear sky thrown away.

This script starts the next exposure as soon as the FIRST bytes of the previous
image arrive. The telescope sends one picture and takes another at the same
time, and the cycle drops to about 22 seconds.

    python fast_capture.py --object "NGC 281" --exposure 20 --minutes 60 --out frames
    python fast_capture.py --object "M 31" --exposure 10 --until 02:30 --out frames
    python fast_capture.py --object test --exposure 5 --count 3 --mode safe --out test

Press Ctrl+C, or create a file called STOP in the output folder, to finish
cleanly after the current frame.

Author: Dino Baldi - MIT license
"""
import argparse
import datetime as dt
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from common import fits_lite
from common.alpaca import add_connection_options, connect


def log(message):
    print(f"{dt.datetime.now():%H:%M:%S} {message}", flush=True)


class Session:
    """Everything that does not change from one frame to the next."""

    def __init__(self, scope, folder, target, exposure, gain=None, filter_name=None,
                 ra=None, dec=None, focal=None, pixel=None, bayer=None):
        self.scope, self.folder, self.target = scope, folder, target
        self.exposure, self.gain = float(exposure), gain
        self.ra, self.dec = ra, dec
        ask = scope.try_get
        self.filter = filter_name or self._selected_filter()
        self.pixel = pixel or ask("camera/pixelsizex")
        focal_m = ask("telescope/focallength", 0)
        self.focal = focal or (focal_m * 1000 if focal_m else None)     # Alpaca uses metres
        self.camera = ask("camera/name", "Alpaca camera")
        self.scope_name = ask("telescope/name", self.camera)
        # Sensor type 2 means "RGGB mosaic": the two offsets say where it starts
        self.bayer = bayer or ("RGGB" if ask("camera/sensortype") == 2 else None)
        self.offsets = (ask("camera/bayeroffsetx", 0), ask("camera/bayeroffsety", 0)) if not bayer else (0, 0)

    def _selected_filter(self):
        names = self.scope.try_get("filterwheel/names", [])
        position = self.scope.try_get("filterwheel/position", -1)
        return names[position] if 0 <= position < len(names) else "none"

    def note_conditions(self, started):
        """Read temperature, position and focus during the exposure.

        They go in the header. Months later they answer questions such as "was
        the focus drifting because the night was getting colder?".
        """
        ask = self.scope.try_get
        ra, dec = self.ra, self.dec
        if ra is None:                              # Alpaca gives hours, FITS wants degrees
            hours = ask("telescope/rightascension")
            ra = hours * 15 if hours is not None else None
        if dec is None:
            dec = ask("telescope/declination")
        return dict(time=started, ra=ra, dec=dec, temperature=ask("camera/ccdtemperature"),
                    altitude=ask("telescope/altitude"), azimuth=ask("telescope/azimuth"),
                    focus=ask("focuser/position"), gain=ask("camera/gain"))

    def save(self, data, width, height, note):
        rows = fits_lite.alpaca_to_rows(data, width, height)
        local, utc = note["time"], note["time"].astimezone(dt.timezone.utc)
        stamp = "%Y-%m-%dT%H:%M:%S.%f"
        values = [("IMAGETYP", "LIGHT", ""), ("OBJECT", self.target, ""),
                  ("EXPTIME", self.exposure, "seconds"), ("DATE-OBS", utc.strftime(stamp), "UTC, start"),
                  ("DATE-LOC", local.strftime(stamp), "local time, start"),
                  ("FILTER", self.filter, ""), ("GAIN", note["gain"], ""),
                  ("CCD-TEMP", note["temperature"], "sensor, Celsius"),
                  ("INSTRUME", self.camera, ""), ("TELESCOP", self.scope_name, ""),
                  ("FOCALLEN", self.focal, "mm"), ("XPIXSZ", self.pixel, "micron"), ("YPIXSZ", self.pixel, "micron"),
                  ("RA", note["ra"], "degrees"), ("DEC", note["dec"], "degrees"),
                  ("CENTALT", note["altitude"], "degrees"), ("CENTAZ", note["azimuth"], "degrees"),
                  ("FOCPOS", note["focus"], "steps"), ("BAYERPAT", self.bayer, ""),
                  ("XBAYROFF", self.offsets[0] if self.bayer else None, ""),
                  ("YBAYROFF", self.offsets[1] if self.bayer else None, ""),
                  ("ROWORDER", "TOP-DOWN", ""), ("SWCREATE", "fast_capture.py", "")]
        # A value we could not read is left out: a missing number is honest, a
        # zero would be taken for a measurement.
        cards = [fits_lite.card(k, round(v, 6) if isinstance(v, float) else v, c)
                 for k, v, c in values if v is not None]
        # The site coordinates are left out on purpose: these files get shared.
        safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in self.target).strip()
        name = f"Light_{safe}_{self.exposure:.1f}s_{self.filter}_{local:%Y%m%d-%H%M%S}.fit"
        fits_lite.write_image(os.path.join(self.folder, name), rows, width, height, cards)


def run_series(session, keep_going, overlap=True, log=log):
    """Take frames as long as keep_going(n) is true, n being the frames taken.

    Returns (number of saved frames, error or None). It does not raise: what
    has been saved is saved, and the caller decides whether to try again.

    Three things happen in parallel:
      * this function commands the camera;
      * a "download" thread receives the pixels of the previous frame;
      * a "disk" worker writes the FITS file, so that a slow disk never makes
        the telescope wait.
    """
    scope, exposure = session.scope, session.exposure
    saved, errors = [0], []
    disk = ThreadPoolExecutor(max_workers=1)

    def write(data, width, height, note):
        try:
            session.save(data, width, height, note)
            saved[0] += 1
        except Exception as e:
            errors.append(e)

    def download(note, first_bytes):
        try:
            data, width, height = scope.download(first_bytes)
            disk.submit(write, data, width, height, note)
        except Exception as e:
            errors.append(e)
        finally:
            first_bytes.set()           # in any case, do not leave the others waiting

    thread, taken, error = None, 0, None
    begin = time.time()
    try:
        scope.wait_idle()
        if session.gain is not None:
            scope.put("camera/gain", Gain=session.gain)
        while keep_going(taken):
            started, clock = time.time(), dt.datetime.now().astimezone()
            scope.start_exposure(exposure)
            note = session.note_conditions(clock)
            scope.wait_image(started, exposure)
            if thread:
                thread.join(60)         # the previous download must be complete
            if errors:
                raise errors[0]

            first_bytes = threading.Event()
            thread = threading.Thread(target=download, args=(note, first_bytes))
            thread.start()
            # The heart of the script. Starting the new exposure BEFORE the
            # first bytes makes the Seestar cancel the download (I tried).
            # After the first bytes the image is already in its memory, and the
            # two things live together: I compared the files, byte by byte.
            first_bytes.wait(60)
            if not overlap:
                thread.join(60)         # "safe" mode: wait for all of it
            if errors:
                raise errors[0]

            taken += 1
            if taken % 10 == 0:
                cycle = (time.time() - begin) / taken
                log(f"{session.target}: {taken} frames, {cycle:.1f} s each, "
                    f"the shutter is open {100 * exposure / cycle:.0f}% of the time")
    except Exception as e:
        error = e
    if thread:
        thread.join(60)
    disk.shutdown(wait=True)            # also the last frame must reach the disk
    return saved[0], error or (errors[0] if errors else None)


def end_time(args):
    """When to stop, as a timestamp (or None: only --count decides)."""
    if args.minutes:
        return time.time() + args.minutes * 60
    if args.until:
        now = dt.datetime.now()
        hour, minute = map(int, args.until.split(":"))
        end = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if end <= now:                  # "until 02:30" said at 22:00 means tomorrow
            end += dt.timedelta(days=1)
        return end.timestamp()
    return None


def main():
    parser = argparse.ArgumentParser(description="Capture frames, exposing while the previous one downloads.")
    add_connection_options(parser)
    parser.add_argument("--object", default="unknown", help="name of the target, written in the files")
    parser.add_argument("--exposure", type=float, default=20, help="seconds per frame (default 20)")
    parser.add_argument("--gain", type=int, help="camera gain (default: leave it as it is)")
    parser.add_argument("--count", type=int, help="stop after this number of frames")
    parser.add_argument("--minutes", type=float, help="stop after this time")
    parser.add_argument("--until", metavar="HH:MM", help="stop at this local time")
    parser.add_argument("--out", default="frames", help="output folder")
    parser.add_argument("--mode", choices=("fast", "safe"), default="fast",
                        help="fast: expose while downloading. safe: one thing at a time, for cameras "
                             "that do not like it")
    parser.add_argument("--filter", help="name of the filter (default: the one selected in the wheel)")
    parser.add_argument("--ra", type=float, help="true centre in degrees, if you know it from plate solving")
    parser.add_argument("--dec", type=float)
    parser.add_argument("--focal", type=float, help="focal length in mm, if the telescope does not say it")
    parser.add_argument("--pixel", type=float, help="pixel size in micron, if the camera does not say it")
    parser.add_argument("--bayer", help="colour mosaic, if the camera does not say it (RGGB, GRBG...)")
    args = parser.parse_args()
    if not (args.count or args.minutes or args.until):
        parser.error("tell me when to stop: --count, --minutes or --until")

    end, stop_file = end_time(args), os.path.join(args.out, "STOP")
    total, failures = 0, 0

    def keep_going(taken):
        return ((not args.count or total + taken < args.count)
                and (not end or time.time() < end) and not os.path.exists(stop_file))

    try:
        while keep_going(0) and failures < 15:
            try:
                scope = connect(args.host, args.port)       # searched again after every
                session = Session(scope, args.out, args.object, args.exposure, args.gain,  # failure:
                                  args.filter, args.ra, args.dec,           # the address may change
                                  args.focal, args.pixel, args.bayer)
                saved, error = run_series(session, keep_going, args.mode == "fast")
            except (OSError, SystemExit) as e:
                saved, error = 0, e
            total += saved
            if error:
                # fifteen failures IN A ROW mean trouble, one every hour is just Wi-Fi
                failures = 1 if saved else failures + 1
                log(f"interrupted after {saved} frames: {error}. Trying again in 10 seconds")
                time.sleep(10)
    except KeyboardInterrupt:
        log("stopped by hand")
    log(f"done: {total} frames in {args.out}")
    if failures >= 15:
        sys.exit("Too many failures in a row, I gave up.")


if __name__ == "__main__":
    main()
