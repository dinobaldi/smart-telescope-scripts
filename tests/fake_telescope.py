#!/usr/bin/env python3
"""
fake_telescope.py - a pretend Alpaca telescope, to try everything indoors

It is a small web server that behaves like a smart telescope: it exposes, sends
pictures with stars, moves the focuser (the stars get wider when you go away
from position 1650) and answers the discovery. Rain is no longer an excuse.

    python tests/fake_telescope.py                    then, in another window:
    python 1-capture/fast-capture/fast_capture.py --count 3 --exposure 2 --out test

Author: Dino Baldi - MIT license
"""
import argparse
import json
import math
import os
import random
import re
import struct
import sys
import threading
import time
import urllib.parse
from array import array
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

WIDTH, HEIGHT, BEST_FOCUS = 540, 960, 1650


def make_picture(focus, seed=1):
    """A noisy sky with forty stars, in Alpaca order (column by column)."""
    sky = random.Random(time.time())
    base = [sky.gauss(1000, 12) for _ in range(5003)]       # noise repeated: it is quick
    n = len(base)
    pixels = array("H", (int(base[(i * 7) % n]) for i in range(WIDTH * HEIGHT)))
    where = random.Random(seed)                             # the same stars every time
    sigma = 1.4 + abs(focus - BEST_FOCUS) / 25
    for _ in range(40):
        cx, cy, flux = where.uniform(30, WIDTH - 30), where.uniform(30, HEIGHT - 30), where.uniform(3e4, 2e5)
        r = int(4 * sigma) + 1
        for x in range(max(0, int(cx) - r), min(WIDTH, int(cx) + r + 1)):
            for y in range(max(0, int(cy) - r), min(HEIGHT, int(cy) + r + 1)):
                light = flux / (2 * math.pi * sigma ** 2) * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / 2 / sigma ** 2)
                i = x * HEIGHT + y
                pixels[i] = min(65535, int(pixels[i] + light))
    return pixels


class State:
    focus, exposing_until, picture, sending, downloads, cancelled = 1600, 0, None, 0, 0, 0
    started_before_first_byte = 0
    download_seconds = 2.0
    lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def reply(self, value=None, error=None):
        body = json.dumps({"Value": value, "ErrorNumber": 1024 if error else 0, "ErrorMessage": error or ""}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path.lower()
        if path.endswith("/configureddevices"):
            return self.reply([{"DeviceName": f"Fake {k}", "DeviceType": k, "DeviceNumber": 0}
                               for k in ("Camera", "Telescope", "Focuser", "FilterWheel")])
        what = re.sub(r"^/api/v1/(\w+)/\d+/", r"\1/", path)
        s, now = State, time.time()
        if what == "camera/imagearray":
            return self.send_picture()
        values = {"camera/camerastate": 2 if now < s.exposing_until else 0,
                  "camera/imageready": s.picture is not None and now >= s.exposing_until,
                  "camera/ccdtemperature": 8.5, "camera/gain": 80, "camera/pixelsizex": 2.9,
                  "camera/sensorname": "FAKE462", "camera/sensortype": 2, "camera/bayeroffsetx": 1,
                  "camera/bayeroffsety": 0, "camera/cameraxsize": WIDTH, "camera/cameraysize": HEIGHT,
                  "camera/name": "Fake camera", "telescope/name": "Fake telescope",
                  "telescope/focallength": 0.25, "telescope/rightascension": 0.8833, "telescope/declination": 56.62,
                  "telescope/altitude": 60.0, "telescope/azimuth": 120.0, "telescope/tracking": True,
                  "focuser/position": s.focus, "focuser/ismoving": False, "focuser/maxstep": 3000,
                  "filterwheel/names": ["Dark", "IR", "LP"], "filterwheel/position": 2}
        return self.reply(values[what]) if what in values else self.reply(error=f"{what} is not implemented")

    def do_PUT(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        values = dict(urllib.parse.parse_qsl(body))
        what = re.sub(r"^/api/v1/(\w+)/\d+/", r"\1/", self.path.lower())
        s = State
        if what == "camera/startexposure":
            seconds = float(values["Duration"])
            s.picture, s.exposing_until = make_picture(s.focus), time.time() + seconds
        elif what == "focuser/move":
            s.focus = int(values["Position"])
        self.reply()

    def send_picture(self):
        """Slowly, like a real Wi-Fi: this is what fast_capture has to beat."""
        data = State.picture.tobytes()
        body = struct.pack("<11i", 1, 0, 1, 1, 44, 2, 8, 2, WIDTH, HEIGHT, 0) + data
        self.send_response(200)
        self.send_header("Content-Type", "application/imagebytes")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        steps = 20
        size = -(-len(body) // steps)
        for i in range(0, len(body), size):
            self.wfile.write(body[i:i + size])
            self.wfile.flush()
            time.sleep(State.download_seconds / steps)
        State.downloads += 1


def start(port=0, download_seconds=2.0):
    """Start in the background; returns the server (port in server_port)."""
    State.download_seconds = download_seconds
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="A pretend Alpaca telescope.")
    parser.add_argument("--port", type=int, default=32323)
    parser.add_argument("--download", type=float, default=2.0, help="seconds needed to send a picture")
    options = parser.parse_args()
    fake = start(options.port, options.download)
    print(f"Fake telescope at 127.0.0.1:{fake.server_port}. Use --host 127.0.0.1 in the scripts. Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
