#!/usr/bin/env python3
"""
Tests of the collection. No telescope, no internet, no big files: the sky is
invented on the spot, so I know the right answers.

    python tests/test_tools.py              everything (about a minute)
    python tests/test_tools.py Night        only one group

Author: Dino Baldi - MIT license
"""
import argparse
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import cv2
import numpy as np
from astropy.io import fits

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TOOLS = [os.path.join(ROOT, g, t) for g in sorted(os.listdir(ROOT)) if g[0].isdigit()
         for t in sorted(os.listdir(os.path.join(ROOT, g)))]
sys.path[:0] = [ROOT, os.path.dirname(os.path.abspath(__file__)), *TOOLS]


def quiet(function, *args, **options):
    """Run a function and return what it printed."""
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        function(*args, **options)
    return text.getvalue()


def run_tool(module, *arguments):
    with mock.patch.object(sys, "argv", [module.__name__, *map(str, arguments)]):
        return quiet(module.main)


def draw_stars(image, places, fluxes, sigma=1.5, stretch=1.0):
    """Add stars (Gaussian spots); stretch > 1 makes them trailed."""
    for (x, y), flux in zip(places, fluxes):
        r = int(5 * sigma * stretch) + 1
        x0, y0 = int(round(x)), int(round(y))
        yy, xx = np.mgrid[y0 - r:y0 + r + 1, x0 - r:x0 + r + 1]
        good = (yy >= 0) & (yy < image.shape[0]) & (xx >= 0) & (xx < image.shape[1])
        spot = np.exp(-((xx - x) / stretch) ** 2 / 2 / sigma ** 2 - (yy - y) ** 2 / 2 / sigma ** 2)
        image[yy[good], xx[good]] += (flux / (2 * np.pi * sigma ** 2 * stretch) * spot)[good]


def write_frame(path, image, **header):
    hdu = fits.PrimaryHDU(np.clip(np.rint(image), 0, 65535).astype(np.uint16))
    values = {"IMAGETYP": "LIGHT", "OBJECT": "NGC 281", "EXPTIME": 20.0, "FILTER": "LP", "BAYERPAT": "RGGB",
              "XBAYROFF": 1, "YBAYROFF": 0, "FOCALLEN": 250.0, "XPIXSZ": 2.9, "RA": 13.2, "DEC": 56.6,
              "DATE-OBS": "2026-01-10T22:00:00", **header}
    for key, value in values.items():
        hdu.header[key] = value
    hdu.writeto(path)


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = temporary.name
        self.random = np.random.default_rng(7)

    def path(self, *names):
        full = os.path.join(self.folder, *names)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        return full

    def field(self, count=70, size=(1920, 1080)):
        places = np.column_stack([self.random.uniform(60, size[1] - 60, count), self.random.uniform(60, size[0] - 60, count)])
        return places, np.geomspace(4e5, 3e4, count)

    def frames(self, count, folder="frames", bad=()):
        """A small night with drift, one hot pixel, and trailed frames where asked."""
        places, fluxes = self.field()
        for i in range(count):
            image = self.random.normal(1000, 25, (1920, 1080))
            draw_stars(image, places + (3.0 * i, 1.7 * i), fluxes, 2.6, 3.5 if i in bad else 1)
            image[901, 501] += 9000
            when = dt.datetime(2026, 1, 10, 22) + dt.timedelta(seconds=25 * i)
            write_frame(self.path(folder, f"f{i:03d}.fit"), image, **{"DATE-OBS": when.isoformat()})
        return self.path(folder, "x")[:-2]


class Basics(Folder):
    def test_every_script_explains_itself(self):
        for folder in TOOLS:
            for name in os.listdir(folder):
                if name.endswith(".py") and name != "gimp_steps.py":
                    answer = subprocess.run([sys.executable, os.path.join(folder, name), "--help"],
                                            capture_output=True, text=True)
                    self.assertEqual(answer.returncode, 0, name + answer.stderr)
                    self.assertIn("usage", answer.stdout)

    def test_align_after_rotation_and_shift(self):
        from common.stars import match_stars
        stars, _ = self.field()
        angle = np.radians(3)
        turn = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        matrix, count = match_stars(stars[:45].astype(np.float32), (stars[:45] @ turn.T + (12, -30)).astype(np.float32))
        self.assertGreater(count, 40)
        np.testing.assert_allclose(matrix, np.c_[turn, (12, -30)], atol=0.05)

    def test_gradient_is_removed(self):
        from common.background import flatten
        y, x = np.mgrid[-1:1:300j, -1:1:200j]
        sky = np.dstack([50 * x + 30 * y + 20 * x * y] * 3) + self.random.normal(100, 1, (300, 200, 3))
        left = cv2.GaussianBlur(flatten(sky.astype(np.float32)), (0, 0), 10).std()
        self.assertLess(left, 0.03 * sky.std())             # at least 97% of the gradient is gone

    def test_header_written_without_libraries(self):
        from common.fits_lite import card, read_header
        text = "Bode's Galaxy"
        self.assertEqual(len(card("OBJECT", text)), 80)
        write_frame(self.path("a.fit"), np.zeros((20, 20)), OBJECT=text)
        self.assertEqual(read_header(self.path("a.fit"))["OBJECT"], text)


class Capture(Folder):
    @classmethod
    def setUpClass(cls):
        import fake_telescope
        cls.server = fake_telescope.start(download_seconds=1.0)

    def scope(self):
        from common.alpaca import connect
        return connect("127.0.0.1", self.server.server_port)

    def test_fast_is_faster_than_safe(self):
        import fast_capture
        used = {}
        for overlap in (False, True):
            session = fast_capture.Session(self.scope(), self.path("fast" if overlap else "safe", "x")[:-2], "Test", 1.0)
            began = time.time()
            saved, error = fast_capture.run_series(session, lambda n: n < 4, overlap=overlap, log=lambda *_: None)
            used[overlap] = time.time() - began
            self.assertEqual((saved, error), (4, None))
        self.assertLess(used[True], used[False] - 1)
        frame = sorted(os.listdir(self.path("fast", "x")[:-2]))[0]
        with fits.open(self.path("fast", frame)) as f:
            f.verify("exception")
            self.assertAlmostEqual(np.median(f[0].data), 1000, delta=10)

    def test_focus_finds_the_minimum(self):
        import star_focus
        best, radius = star_focus.find_focus(self.scope(), 1600, 30, 5, 0.2, None, lambda *_: None)
        self.assertLess(abs(best - 1650), 20)


class Night(Folder):
    def test_a_night_with_a_wrong_mount(self):
        """The mount is 3 degrees off and the first picture is cloudy."""
        import fake_nina
        import night_session
        state = fake_nina.State()
        server = fake_nina.start(state)
        plan = dict(nina=f"http://127.0.0.1:{server.server_port}", capture="nina", exposure=1,
                    focus=dict(enabled=False), darks=dict(count=3, filter=0),
                    targets=[dict(name="A", ra=1.0, dec=40.0, filter=2, until="23:00")])
        with open(self.path("plan.json"), "w") as f:
            json.dump(plan, f)
        night = night_session.Night(night_session.load_plan(self.path("plan.json")), self.folder)
        real_sleep = time.sleep
        end = dt.datetime.now() + dt.timedelta(seconds=4)
        with mock.patch("time.sleep", lambda s: real_sleep(min(s, 0.02))), \
                mock.patch.object(night_session, "end_of", lambda *_: end):
            quiet(night.run)
        self.assertAlmostEqual(night.offset[0], 3.0, places=2)      # error learnt, also across RA 0
        self.assertAlmostEqual(night.offset[1], -1.5, places=2)
        lights = [s for s in state.saved if s[0] == "LIGHT"]
        self.assertGreater(len(lights), 3)
        self.assertTrue(all(f == 2 for _, f in lights))             # always through the right filter
        self.assertEqual([s for s in state.saved if s[0] == "DARK"], [("DARK", 0)] * 3)
        self.assertNotIn("/equipment/mount/park", state.calls)      # never parked by surprise

    def test_until_after_midnight(self):
        from night_session import end_of
        evening = dt.datetime(2026, 1, 10, 21)
        self.assertEqual(end_of({"until": "02:30"}, evening), dt.datetime(2026, 1, 11, 2, 30))
        self.assertLess(end_of({"until": "20:00"}, evening), evening)

    def test_typo_in_the_plan(self):
        import night_session
        with open(self.path("p.json"), "w") as f:
            json.dump({"exposre": 3, "targets": []}, f)
        with self.assertRaises(SystemExit):
            night_session.load_plan(self.path("p.json"))


class Prepare(Folder):
    def test_selection_and_fixed_pattern(self):
        import prepare_night
        frames = self.frames(62, bad=(5, 30))
        text = run_tool(prepare_night, frames, "--out", self.path("clean", "x")[:-2], "--jobs", 4)
        self.assertIn("60 good", text)
        clean = fits.getdata(self.path("clean", "f010.fit")).astype(float)
        self.assertLess(clean[901, 501], 2000)                      # the hot pixel is gone
        self.assertAlmostEqual(np.median(clean), 1000, delta=5)

    def test_live_stack_beats_the_single_frame(self):
        import live_stack
        frames = self.frames(12, bad=(4,))
        text = run_tool(live_stack, frames, "--out", self.path("live", "x")[:-2], "--once", "--fits", self.path("s.fit"))
        self.assertIn("11 frames", text)
        stack = fits.getdata(self.path("s.fit"))[1, 200:700, 100:400]
        single = fits.getdata(self.path("frames", "f000.fit"))[::2, ::2][200:700, 100:400].astype(float)
        noise = [1.48 * np.median(np.abs(i - np.median(i))) for i in (stack, single)]
        self.assertLess(noise[0], noise[1] / 2.5)

    def test_sort_and_inventory(self):
        import night_inventory
        import sort_frames
        write_frame(self.path("in", "x.fit"), self.random.normal(900, 9, (40, 40)), OBJECT="ngc_281")
        write_frame(self.path("in", "d.fit"), np.zeros((40, 40)), IMAGETYP="DARK", **{"DATE-OBS": "2026-01-10T23:00:00"})
        run_tool(sort_frames, self.path("in", "x")[:-2], "--out", self.path("out", "x")[:-2], "--bayer", "GRBG")
        light = self.path("out", "NGC 281", "LP", "Light_NGC 281_20.0s_LP_20260110-220000.fit")
        self.assertTrue(os.path.exists(light))
        np.testing.assert_array_equal(fits.getdata(light), fits.getdata(self.path("in", "x.fit")))
        self.assertEqual(fits.getheader(light)["BAYERPAT"], "GRBG")
        self.assertNotIn("XBAYROFF", fits.getheader(light))
        self.assertIn("1 frames", run_tool(night_inventory, self.path("in", "x")[:-2]))


class Process(Folder):
    def test_crop_finds_the_good_part(self):
        import cover_crop
        image = self.random.normal(100, 1, (3, 480, 480)).astype(np.float32)
        image[:, :, :96] = self.random.normal(100, 8, (3, 480, 96))
        fits.writeto(self.path("s.fit"), image, fits.Header({"ROWORDER": "TOP-DOWN"}))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cover_crop.best_rectangle(self.path("s.fit")), (96, 0, 384, 480))

    def test_siril_scripts(self):
        import siril_stack
        for i in range(6):
            write_frame(self.path("in put", f"{i}.fit"), np.zeros((8, 8)))
        run_tool(siril_stack, self.path("in put", "x")[:-2], "--out", self.path("out"), "--dry-run", "--mosaic")
        work = [d for d in os.listdir(self.path("out")) if d.startswith("work")][0]
        with open(self.path("out", work, "1-stack.ssf")) as f:
            script = f.read()
        self.assertIn('"-out=', script)                             # quotes around the whole option
        self.assertIn("-framing=max", script)
        self.assertIn("seqplatesolve", script)

    def test_queue_limits_and_retries(self):
        import job_queue
        python = f'"{sys.executable}" -c'
        with open(self.path("q.txt"), "w") as f:
            f.write(f'good | 1 | {python} "print(1)"\nbad | 1 | {python} "exit(3)"\n'
                    f'hung | 0.02 | {python} "import time; time.sleep(60)"\n')
        began = time.time()
        with self.assertRaises(SystemExit):
            run_tool(job_queue, self.path("q.txt"))
        self.assertLess(time.time() - began, 20)
        with open(self.path("results.csv")) as f:
            rows = f.read()
        self.assertEqual((rows.count(",ok"), rows.count("error 3"), rows.count("too long")), (1, 2, 2))

    def test_publish_refuses_the_branch_of_others(self):
        import publish_page
        git = lambda *a, where=self.folder: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a],   # noqa
                                                           cwd=where, check=True, capture_output=True, text=True).stdout
        git("init", "-q", "--bare", "site.git")
        for name in ("page/index.html", "page/raw.fit", "mine/code.py"):
            with open(self.path(*name.split("/")), "w") as f:
                f.write("x")
        address = self.path("site.git")
        names = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        with mock.patch.dict(os.environ, names):
            for _ in range(2):
                publish_page.publish(self.path("page"), address, "gh-pages")
            self.assertEqual(git("rev-list", "--count", "gh-pages", where=address).strip(), "1")
            self.assertNotIn("raw.fit", git("ls-tree", "--name-only", "gh-pages", where=address))
            git("init", "-q", "-b", "main", where=self.path("mine"))
            git("add", ".", where=self.path("mine"))
            git("commit", "-qm", "x", where=self.path("mine"))
            git("push", "-q", address, "main", where=self.path("mine"))
            with self.assertRaises(SystemExit):
                publish_page.publish(self.path("page"), address, "main")


class Measure(Folder):
    def test_sky_brightness(self):
        """An invented sky of magnitude 20.00: the script must read 20.00."""
        import sky_brightness as sky
        scale, seconds, zero = 206264.8 * 2.9e-3 / 250, 20.0, 22.0
        count = 260
        catalogue = np.column_stack([self.random.uniform(12.3, 14.1, count), self.random.uniform(56.1, 57.1, count),
                                     np.linspace(7.5, 12.5, count), np.full(count, 0.8)])
        flat = sky.flat_sky(catalogue, 13.2, 56.6) / scale
        places = np.column_stack([flat[:, 0], -flat[:, 1]]) + (540 + 25, 960 - 40)      # mirrored, and off centre
        level = 10 ** (0.4 * (zero - 20.0)) * scale ** 2 * seconds
        image = self.random.normal(500 + level, 15, (1920, 1080))
        inside = (places > 30).all(1) & (places < (1050, 1890)).all(1)
        fluxes = 10 ** (0.4 * (zero - sky.johnson_v(catalogue[:, 2], catalogue[:, 3]))) * seconds
        draw_stars(image, places[inside], fluxes[inside], 2.2)
        write_frame(self.path("a.fit"), image)
        options = argparse.Namespace(bayer=None, focal=None, pixel=None)
        with mock.patch.object(sky, "gaia_stars", lambda *_: catalogue):
            row = sky.measure(self.path("a.fit"), 500, options)
        self.assertAlmostEqual(row["mag_arcsec2"], 20.0, delta=0.1)

    def test_gain(self):
        import sensor_gain
        points = []
        for electrons in (30, 60, 100, 150, 220):           # an invented camera: 0.25 electrons per ADU
            pair = [500 + self.random.poisson(electrons, (300, 200)) / 0.25 for _ in range(2)]
            points.append((np.mean(pair), sensor_gain.noise_squared(*pair)))
        slope, start, _ = sensor_gain.fit_line(np.array(points))
        self.assertAlmostEqual(1 / slope, 0.25, delta=0.01)
        self.assertAlmostEqual(-start / slope, 500, delta=25)

    def test_quality_is_signal_over_noise(self):
        import stack_quality
        image = self.random.normal(100, 2, (3, 300, 300)).astype(np.float32)
        image[:, 180:280, 180:280] += 10
        fits.writeto(self.path("s.fit"), image)
        snr, _, _ = stack_quality.quality(self.path("s.fit"), (230, 230), (80, 80), 60, True)
        for value in snr:
            self.assertAlmostEqual(value, 5, delta=0.3)


class Present(Folder):
    def test_align_a_mirrored_picture(self):
        import align_pictures
        places, fluxes = self.field(80, (900, 700))
        first = np.full((900, 700), 0.05)
        draw_stars(first, places, np.geomspace(14, 1.5, 80), 1.6)
        first = np.dstack([first] * 3).astype(np.float32)
        turn = cv2.getRotationMatrix2D((350, 450), 25, 0.8)
        second = cv2.warpAffine(first[:, ::-1].copy(), turn, (700, 900), borderValue=(0.05,) * 3)
        matrix, count = align_pictures.align(second, first)
        self.assertGreater(count, 25)
        self.assertLess(np.linalg.det(matrix[:, :2]), 0)            # it noticed the mirror
        self.assertAlmostEqual(np.sqrt(-np.linalg.det(matrix[:, :2])), 1 / 0.8, delta=0.01)

    def test_caption_keeps_the_address_secret(self):
        from PIL import Image
        import caption_photo
        Image.new("RGB", (1200, 800)).save(self.path("p.jpg"))
        write_frame(self.path("s.fit"), np.zeros((9, 9)), STACKCNT=90, LIVETIME=1800.0, SITELAT=12.345, SITELONG=6.789)
        run_tool(caption_photo, self.path("p.jpg"), "--stack", self.path("s.fit"), "--author", "Somebody")
        with Image.open(self.path("p_caption.jpg")) as photo:
            self.assertEqual(photo.getexif()[0x013B], "Somebody")
            self.assertFalse(dict(photo.getexif().get_ifd(0x8825)))
            self.assertIn("30 min (90 x 20 s)", photo.getexif()[0x010E])


class Sky(Folder):
    def test_known_eclipse(self):
        """Luxor, 2 August 2027: total, more than six minutes."""
        import eclipse_calculator
        text = run_tool(eclipse_calculator, "--lat", 25.69, "--lon", 32.64, "--date", "2027-08-02")
        self.assertIn("TOTAL", text)
        seconds = int(text.split("(")[-1].split()[0])
        self.assertTrue(370 <= seconds <= 390, seconds)

    def test_moon_fit_recovers_the_rotation(self):
        import moon_sites
        disc = [(0.1, 0.8), (-0.6, 0.2), (0.4, -0.5), (0.0, -0.3)]
        angle, size = np.radians(130), 400
        pixels = [(size * (x * np.cos(angle) - y * np.sin(angle)) + 500, size * (x * np.sin(angle) + y * np.cos(angle)) + 600)
                  for x, y in disc]
        solution, errors = moon_sites.fit(disc, pixels)
        self.assertLess(errors.max(), 1e-6)
        self.assertAlmostEqual(np.hypot(*solution[:2]), size, places=4)

    def test_timelapse_discards_the_flash(self):
        import allsky_timelapse
        normal = dict(mean=60.0, broken=0.0, patchy=1.0, look=(4.0, 0.0, 0.0))
        flash, brighter = {**normal, "look": (5.0, 0.0, 0.0)}, {**normal, "look": (4.6, 0.0, 0.0)}
        verdict = allsky_timelapse.choose([normal] * 10 + [flash] + [normal] * 10 + [brighter] * 10 + [None], 0.22)
        self.assertEqual([i for i, v in enumerate(verdict) if v], [10, 31])     # the lasting change is kept


if __name__ == "__main__":
    unittest.main()
