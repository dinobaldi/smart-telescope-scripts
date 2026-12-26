"""
Talk to N.I.N.A. through its "Advanced API" plugin (REST, port 1888).

N.I.N.A. is a free capture program for Windows. It already knows how to do the
difficult things (plate solving above all) with practically every mount and
camera on the market, so for those I let it work and only give the orders.

Author: Dino Baldi - MIT license
"""
import json
import time
import urllib.parse
import urllib.request

DEVICES = ("camera", "mount", "focuser", "filterwheel")


class Nina:
    def __init__(self, address="http://localhost:1888", log=print):
        self.base = address.rstrip("/") + "/v2/api"
        self.log = log
        self.ids = {}                       # device -> its id, learnt at the start

    def get(self, path, timeout=120, **values):
        """Every command of the API, even "move the mount", is a GET request."""
        query = "?" + urllib.parse.urlencode(values) if values else ""
        with urllib.request.urlopen(self.base + path + query, timeout=timeout) as r:
            return json.loads(r.read())

    def safe(self, path, timeout=120, **values):
        """Same thing, but an error is written in the log instead of stopping us.

        At three in the morning nobody is there to restart the script: a Wi-Fi
        hiccup must cost one exposure, not the whole night.
        """
        try:
            return self.get(path, timeout, **values)
        except Exception as e:
            self.log(f"N.I.N.A. error on {path}: {e}")
            return {}

    def info(self, device):
        answer = self.safe(f"/equipment/{device}/info", 20).get("Response")
        return answer if isinstance(answer, dict) else {}

    def remember_devices(self, known=None):
        """Take note of the ids of the connected devices.

        They are needed to reconnect the right one if it drops out later.
        """
        self.ids = dict(known or {})
        for device in DEVICES:
            identity = self.info(device).get("DeviceId")
            if identity:
                self.ids[device] = identity

    def reconnect(self):
        """Bring back the devices that N.I.N.A. has disconnected.

        It happens when the Wi-Fi interrupts the download of a frame.
        """
        for device in DEVICES:
            if device not in self.ids or self.info(device).get("Connected"):
                continue
            self.safe(f"/equipment/{device}/rescan", 40)
            answer = self.safe(f"/equipment/{device}/connect", 60, to=self.ids[device])
            self.log(f"{device} was disconnected, reconnecting: {answer.get('Response') or answer.get('Error')}")

    def slew(self, ra, dec, timeout=300):
        """Point the mount (degrees) and wait until it has stopped.

        I do not use the "wait for result" option of the API: when the mount is
        already in place the call never comes back. Asking "are you still
        moving?" is less elegant, but it always works.
        """
        self.safe("/equipment/mount/slew", 60, ra=f"{ra:.4f}", dec=f"{dec:.4f}", center="false")
        time.sleep(5)
        end = time.time() + timeout
        while time.time() < end and self.info("mount").get("Slewing"):
            time.sleep(3)
        time.sleep(5)                       # let the vibrations die out
