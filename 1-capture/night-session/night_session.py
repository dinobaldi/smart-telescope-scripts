#!/usr/bin/env python3
"""
night_session.py - a whole night on its own, from a small text file

You write WHAT you want (targets, filters, times) in a JSON plan; the script
takes care of HOW: points, solves the picture to see where it really is,
corrects, focuses, takes the frames, refocuses every now and then, waits if
clouds arrive, and takes the darks at the end.

    python night_session.py my-plan.json --check      read the plan, move nothing
    python night_session.py my-plan.json

It works together with N.I.N.A. (free, for Windows) and its Advanced API
plugin: N.I.N.A. does the plate solving and commands the mount, so any mount
and camera supported by N.I.N.A. will do.

To stop: create a file called STOP next to the plan. The script finishes the
frame and closes the session in order.

Author: Dino Baldi - MIT license
"""
import argparse
import datetime as dt
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "fast-capture"))
sys.path.insert(0, os.path.join(HERE, "..", "star-focus"))
from common.alpaca import connect
from common.nina import Nina
from fast_capture import Session, run_series
from star_focus import find_focus

# Everything you do not write in the plan takes one of these values
DEFAULTS = {
    "nina": "http://localhost:1888",
    "capture": "alpaca",            # "alpaca" = fast capture, "nina" = let N.I.N.A. take the frames
    "alpaca_host": None,            # None = search the network
    "alpaca_port": None,
    "output": "frames",
    "exposure": 20,
    "gain": None,
    "refocus_minutes": 90,
    "focus": {"enabled": True, "exposure": 10, "step": 30, "points": 5, "start": None},
    "centre_within_arcmin": 7,      # good enough: stop correcting
    "accept_within_arcmin": 25,     # last attempt: better slightly off than nothing
    "darks": {"count": 20, "filter": None},
    "clouds_wait_minutes": 5,
    "park_at_end": False,           # see close_session()
    "devices": {},                  # ids for the reconnection, normally learnt alone
}


# ------------------------------------------------------------------ plan ---

def load_plan(path):
    with open(path, encoding="utf-8") as f:
        plan = json.load(f)
    unknown = set(plan) - set(DEFAULTS) - {"targets"}
    if unknown:                     # a typo must be found at sunset, not at 3 a.m.
        raise SystemExit(f"I do not know these words in the plan: {', '.join(sorted(unknown))}")
    for key, value in DEFAULTS.items():
        # nested groups (focus, darks) can be written only in part
        plan[key] = {**value, **plan.get(key, {})} if isinstance(value, dict) else plan.get(key, value)
    if not plan.get("targets"):
        raise SystemExit("The plan has no targets")
    for t in plan["targets"]:
        missing = {"name", "ra", "dec", "until"} - set(t)
        if missing:
            raise SystemExit(f"Target {t.get('name', '?')}: missing {', '.join(sorted(missing))}")
        if not (0 <= t["ra"] < 360 and -90 <= t["dec"] <= 90):
            raise SystemExit(f"Target {t['name']}: RA and Dec must be in degrees (RA from 0 to 360)")
        parse_clock(t["until"])
    return plan


def parse_clock(text):
    hour, minute = map(int, text.split(":"))
    return dt.time(hour, minute)


def end_of(target, now):
    """Convert "until 02:30" into a real date.

    A morning time refers to tomorrow if we are still in the evening; an evening
    time already gone means that the target is over, not that it is for tomorrow.
    """
    end = dt.datetime.combine(now.date(), parse_clock(target["until"]))
    if end <= now and end.hour < 12:
        end += dt.timedelta(days=1)
    return end


# --------------------------------------------------------------- the night ---

class Night:
    def __init__(self, plan, folder):
        self.plan, self.folder = plan, folder
        self.stop_file = os.path.join(folder, "STOP")
        self.log_file = os.path.join(folder, "night.log")
        self.nina = Nina(plan["nina"], self.log)
        self.offset = [0.0, 0.0]        # where the mount thinks it is, minus the truth
        self.focus_at = plan["focus"]["start"]
        self.darks_done = False

    def log(self, message):
        line = f"{dt.datetime.now():%H:%M:%S} {message}"
        print(line, flush=True)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def stopped(self):
        return os.path.exists(self.stop_file)

    def pause(self, minutes):
        """Sleep in small steps, so that STOP is obeyed also while waiting."""
        end = time.time() + minutes * 60
        while time.time() < end and not self.stopped():
            time.sleep(5)

    # --- pointing -----------------------------------------------------------

    def solve(self):
        """Take a picture and ask N.I.N.A. what it is looking at: (ra, dec) or None."""
        asked = time.time()
        gain = {"gain": self.plan["gain"]} if self.plan["gain"] is not None else {}
        self.nina.safe("/equipment/camera/capture", 90, duration=self.plan["exposure"],
                       solve="true", omitImage="true", **gain)
        # The answer is ready later and has to be requested separately. The
        # time of the solution tells a fresh one from that of the last target.
        for _ in range(30):
            time.sleep(5)
            answer = self.nina.safe("/equipment/camera/capture", 30, getResult="true",
                                    omitImage="true").get("Response")
            result = (answer.get("PlateSolveResult") or {}) if isinstance(answer, dict) else {}
            stamp = result.get("SolveTime", "")
            if not stamp:
                continue
            try:                        # seven decimals: too many for Python, cut them
                solved = dt.datetime.fromisoformat(stamp[:19] + (stamp[-6:] if stamp[-6] in "+-" else ""))
            except (ValueError, IndexError):
                continue
            if solved.timestamp() <= asked - 1:
                continue
            place = result.get("Coordinates") or {}
            if result.get("Success") and "RADegrees" in place:
                return place["RADegrees"], place["Dec"]
            return None
        return None

    def centre(self, ra, dec, within=None):
        """Point, look, correct: up to four times.

        Some mounts do not accept a "sync", and in equatorial mode mine was
        wrong by several degrees. So I do not ask the mount to change its mind:
        I measure how wrong it is and I aim at a point shifted by the same
        amount. The error found is remembered for the next target.
        """
        within = (within or self.plan["centre_within_arcmin"]) / 60
        accept = max(within, self.plan["accept_within_arcmin"] / 60)
        for attempt in range(1, 5):
            self.nina.reconnect()
            ask_ra = (ra + self.offset[0]) % 360
            ask_dec = max(-89.9, min(89.9, dec + self.offset[1]))
            self.nina.slew(ask_ra, ask_dec)
            found = self.solve()
            if not found:
                self.log(f"centring {attempt}: the picture could not be solved")
                continue
            # compared with the coordinates I ASKED for, not with those declared
            # by the mount: it always stops slightly away from the request
            self.offset = [(ask_ra - found[0] + 180) % 360 - 180, ask_dec - found[1]]
            # a degree of right ascension shrinks towards the pole: hence the cosine
            east = ((found[0] - ra + 180) % 360 - 180) * math.cos(math.radians(dec))
            error = math.hypot(east, found[1] - dec)
            self.log(f"centring {attempt}: {error * 60:.1f} arcmin from the target")
            if error < within or (attempt == 4 and error < accept):
                return True
        return False

    # --- focus and filter ---------------------------------------------------

    def set_filter(self, number):
        """Plate solving and autofocus may leave their own filter in place:
        so I always check, instead of assuming."""
        if number is None:
            return
        for _ in range(3):
            self.nina.safe("/equipment/filterwheel/change-filter", filterId=number)
            time.sleep(5)
            if (self.nina.info("filterwheel").get("SelectedFilter") or {}).get("Id") == number:
                return
        self.log(f"WARNING: filter {number} is not confirmed")

    def scope(self):
        return connect(self.plan["alpaca_host"], self.plan["alpaca_port"])

    def focus(self):
        options = self.plan["focus"]
        if not options["enabled"]:
            return
        if self.plan["capture"] == "nina":      # no direct access: use its own routine
            self.nina.safe("/equipment/focuser/auto-focus", 60)
            time.sleep(180)
            return
        try:
            scope = self.scope()
            centre = self.focus_at if self.focus_at is not None else scope.get("focuser/position")
            # after the first time a finer search is enough
            step = options["step"] if self.focus_at is None else max(1, options["step"] // 2)
            best, radius = find_focus(scope, centre, step, options["points"],
                                      options["exposure"], self.plan["gain"], self.log)
            if radius is not None:
                self.focus_at = best
                self.log(f"focus at {best}, radius {radius:.2f}")
        except (Exception, SystemExit) as e:
            self.log(f"focus not possible: {e}")

    def prepare(self, target):
        """Focus and centre. If the target has few stars, focus somewhere else:
        "focus_on" gives the position of a rich field nearby."""
        self.set_filter(target.get("filter"))
        field = target.get("focus_on")
        if field:
            self.log("focusing on a richer star field nearby")
            if self.focus_at is None:
                # very out of focus nothing can be solved: first a rough focus
                self.nina.slew((field[0] + self.offset[0]) % 360, field[1] + self.offset[1])
                self.focus()
            if self.centre(*field, within=20):
                self.focus()
            ready = self.centre(target["ra"], target["dec"])
        else:
            ready = self.centre(target["ra"], target["dec"])
            if not ready and self.focus_at is None:
                self.focus()
                ready = self.centre(target["ra"], target["dec"])
            if ready:
                self.focus()
        self.set_filter(target.get("filter"))
        return ready

    # --- frames -------------------------------------------------------------

    def shoot(self, target, keep_going):
        """Take frames until keep_going() says stop. Returns (saved, error)."""
        seconds = target.get("exposure", self.plan["exposure"])
        if self.plan["capture"] == "alpaca":
            try:
                session = Session(self.scope(), os.path.join(self.plan["output"], target["name"]),
                                  target["name"], seconds, self.plan["gain"], target.get("filter_name"),
                                  target["ra"], target["dec"], bayer=self.plan.get("bayer"))
            except (Exception, SystemExit) as e:
                return 0, e
            return run_series(session, lambda n: keep_going(), log=self.log)
        saved = 0
        while keep_going():
            answer = self.nina_frame("LIGHT", target["name"], seconds)
            if not answer.get("Success", bool(answer)):
                return saved, answer.get("Error", "no answer from N.I.N.A.")
            saved += 1
        return saved, None

    def nina_frame(self, kind, name, seconds):
        gain = {"gain": self.plan["gain"]} if self.plan["gain"] is not None else {}
        return self.nina.safe("/equipment/camera/capture", seconds + 120, duration=seconds, save="true",
                              imageType=kind, targetName=name, waitForResult="true", omitImage="true", **gain)

    def take_darks(self):
        """Same exposure, no light: they record the defects of the sensor.

        They are taken during the same night because the pattern changes with
        the temperature, and most smart telescopes have no cooling.
        """
        options = self.plan["darks"]
        if self.darks_done or not options["count"]:
            return
        if options["filter"] is None:
            self.log("darks: no dark position in the plan, I skip them")
            return
        self.set_filter(options["filter"])
        for _ in range(options["count"]):
            if self.stopped():
                return
            self.nina_frame("DARK", "DARK", self.plan["exposure"])
        self.darks_done = True
        self.log(f"{options['count']} darks taken")

    def observe(self, target):
        end = end_of(target, dt.datetime.now())
        now = dt.datetime.now
        if now() >= end or self.stopped():
            return
        self.log(f"--- {target['name']} until {end:%H:%M}")
        ready = self.prepare(target)
        while not ready and now() < end and not self.stopped():
            # clouds are the perfect moment for the darks: they need no sky
            self.take_darks()
            self.log(f"clouds? trying again in {self.plan['clouds_wait_minutes']} minutes")
            self.pause(self.plan["clouds_wait_minutes"])
            ready = self.prepare(target)

        total = failures = 0
        while ready and now() < end and not self.stopped() and failures < 15:
            refocus = time.time() + self.plan["refocus_minutes"] * 60
            saved, error = self.shoot(
                target, lambda: now() < end and time.time() < refocus and not self.stopped())
            total += saved
            if error:
                failures = 1 if saved else failures + 1
                self.log(f"interrupted after {saved} frames: {error}")
                self.pause(1 / 6)
                self.nina.reconnect()
            else:
                failures = 0
                if now() < end and not self.stopped():
                    self.prepare(target)        # the night cools down: focus and centre again
        self.log(f"{target['name']}: {total} frames")

    def close_session(self):
        self.take_darks()
        self.nina.safe("/equipment/mount/tracking", mode=4)         # 4 = stopped
        if self.plan["park_at_end"]:
            self.nina.safe("/equipment/mount/park", 120)
            self.log("mount parked")
        else:
            # Parking closes the arm of a smart telescope. With a dew shield or
            # an external filter mounted it would hit something, so it happens
            # only if you ask for it in the plan.
            self.log("mount stopped, not parked")

    def run(self):
        if self.stopped():
            os.remove(self.stop_file)           # left over from last night
        self.nina.remember_devices(self.plan["devices"])
        if not self.nina.ids:
            raise SystemExit("N.I.N.A. does not answer or has no connected devices. Is the Advanced API "
                             "plugin enabled? Are camera and mount connected?")
        self.nina.safe("/equipment/mount/unpark", 120)
        self.nina.safe("/equipment/mount/tracking", mode=0)         # 0 = sidereal
        try:
            for target in self.plan["targets"]:
                self.observe(target)
        finally:                                # also after an error: never leave
            self.close_session()                # the motors running until morning


def main():
    parser = argparse.ArgumentParser(description="Run an imaging night from a JSON plan.")
    parser.add_argument("plan", help="the plan of the night (see example-plan.json)")
    parser.add_argument("--check", action="store_true", help="only read the plan and print it")
    args = parser.parse_args()
    plan = load_plan(args.plan)
    now = dt.datetime.now()
    for t in plan["targets"]:
        end = end_of(t, now)
        state = "already over" if end <= now else f"until {end:%d/%m %H:%M}"
        print(f"{t['name']:20s} RA {t['ra']:7.3f}  Dec {t['dec']:+7.3f}  "
              f"{t.get('exposure', plan['exposure'])} s  {state}")
    if not args.check:
        Night(plan, os.path.dirname(os.path.abspath(args.plan))).run()


if __name__ == "__main__":
    main()
