"""
A tiny ASCOM Alpaca client in plain Python.

Alpaca is the network version of ASCOM: every device (camera, mount, focuser,
filter wheel) is a small web service, and every command is an HTTP request.
That is great news for us, because it means we can drive a telescope with
nothing more than urllib, from any operating system.

Which smart telescopes speak Alpaca?
  * Seestar: built in, to be switched on in the advanced settings of the app;
  * DWARF 3: through the community "dwarfalp" server;
  * any classic mount or camera: through ASCOM Remote or the maker's driver.

Author: Dino Baldi - MIT license
"""
import itertools
import json
import socket
import struct
import threading
import time
import urllib.parse
import urllib.request

DISCOVERY_PORT = 32227
DISCOVERY_MESSAGE = b"alpacadiscovery1"
CLIENT_ID = 77                      # any number: it only tells clients apart
_transaction = itertools.count(1)

# Pixel types defined by the ImageBytes format that we know how to read
TYPE_INT32, TYPE_UINT16 = 2, 8


class AlpacaError(RuntimeError):
    """The device answered, but it answered with an error."""


def discover(timeout=3.0, tries=3):
    """Shout "is anybody there?" on the local network and collect the answers.

    Home routers love to change the address of a telescope from one night to
    the next. Asking the network every time is more robust than writing an IP
    address inside the script and discovering in the dark that it has changed.
    Returns a sorted list of (address, port).
    """
    found = set()
    for _ in range(tries):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.settimeout(0.5)
            end = time.time() + timeout
            try:
                s.sendto(DISCOVERY_MESSAGE, ("255.255.255.255", DISCOVERY_PORT))
            except OSError:
                time.sleep(1)       # no network yet (laptop just woken up?)
                continue
            while time.time() < end:
                try:
                    answer, (address, _) = s.recvfrom(1024)
                    found.add((address, int(json.loads(answer)["AlpacaPort"])))
                except socket.timeout:
                    continue
                except (ValueError, KeyError, OSError):
                    continue        # something else answered: not for us
        if found:
            break
    return sorted(found)


class Telescope:
    """All the devices behind one Alpaca address."""

    def __init__(self, host, port, device=0):
        self.host, self.port, self.device = host, int(port), device
        self.base = f"http://{host}:{port}/api/v1/"

    # --- the two basic verbs of Alpaca: GET reads, PUT commands -------------

    def get(self, what, timeout=15):
        """Read a property, e.g. get("camera/ccdtemperature")."""
        query = f"ClientID={CLIENT_ID}&ClientTransactionID={next(_transaction)}"
        with urllib.request.urlopen(f"{self._url(what)}?{query}", timeout=timeout) as r:
            return self._value(what, r.read())

    def put(self, what, timeout=20, **values):
        """Send a command, e.g. put("focuser/move", Position=1650)."""
        values.update(ClientID=CLIENT_ID, ClientTransactionID=next(_transaction))
        request = urllib.request.Request(
            self._url(what), urllib.parse.urlencode(values).encode(), method="PUT")
        with urllib.request.urlopen(request, timeout=timeout) as r:
            return self._value(what, r.read())

    def try_get(self, what, default=None):
        """Like get(), but never fails: for the details that are nice to have.

        A missing sensor temperature is not a good reason to lose an exposure.
        """
        try:
            value = self.get(what)
            return default if value is None else value
        except Exception:
            return default

    def _url(self, what):
        kind, name = what.split("/", 1)
        return f"{self.base}{kind}/{self.device}/{name}"

    @staticmethod
    def _value(what, body):
        answer = json.loads(body)
        # Alpaca reports most problems with HTTP 200 and an error number inside
        if answer.get("ErrorNumber"):
            raise AlpacaError(f"{what}: {answer.get('ErrorMessage')}")
        return answer.get("Value")

    # --- camera -------------------------------------------------------------

    def wait_idle(self, timeout=60):
        """Wait until the camera is not busy with something else."""
        end = time.time() + timeout
        while self.get("camera/camerastate") != 0:
            if time.time() > end:
                raise AlpacaError("the camera is still busy")
            time.sleep(1)

    def start_exposure(self, seconds, light=True):
        # Alpaca wants the words "true"/"false", Python would send "True"
        self.put("camera/startexposure", Duration=seconds, Light="true" if light else "false")

    def wait_image(self, started, seconds, margin=40):
        """Sleep during the exposure, then ask often: we want to react fast."""
        time.sleep(max(0, seconds - 0.3 - (time.time() - started)))
        while not self.get("camera/imageready"):
            if time.time() - started > seconds + margin:
                raise AlpacaError("the exposure never became ready")
            time.sleep(0.12)

    def download(self, first_bytes=None):
        """Download the last image. Returns (pixels, width, height).

        The pixels are unsigned 16-bit little-endian, column by column.
        `first_bytes` is an optional threading.Event that is set as soon as the
        first piece arrives: the fast capture script uses it to know the moment
        when it is safe to start the next exposure.
        """
        first_bytes = first_bytes or threading.Event()
        query = f"ClientID={CLIENT_ID}&ClientTransactionID={next(_transaction)}"
        # The default answer is JSON text: huge and slow. Asking for
        # "imagebytes" gives us the raw pixels after a header of 11 integers.
        request = urllib.request.Request(f"{self._url('camera/imagearray')}?{query}",
                                         headers={"Accept": "application/imagebytes"})
        with urllib.request.urlopen(request, timeout=60) as r:
            pieces = [r.read(65536)]
            first_bytes.set()
            while piece := r.read(262144):
                pieces.append(piece)
        body = b"".join(pieces)
        if len(body) < 44 or body[:1] == b"{":
            raise AlpacaError("this camera does not support the ImageBytes format")

        info = struct.unpack("<11i", body[:44])
        error, start, element, rank, width, height = info[1], info[4], info[6], info[7], info[8], info[9]
        if error:
            raise AlpacaError(body[start:].decode("utf-8", "replace"))
        size = {TYPE_UINT16: 2, TYPE_INT32: 4}.get(element)
        if rank != 2 or size is None:
            raise AlpacaError(f"pixel format not supported (type {element}, rank {rank})")
        if len(body) != start + size * width * height:
            raise AlpacaError(f"incomplete image ({len(body)} bytes)")
        return (body[start:] if size == 2 else _int32_to_uint16(body[start:])), width, height


def _int32_to_uint16(data):
    """Some drivers send 32-bit integers even if the sensor has 12 or 16 bits."""
    import array
    wide = array.array("i")
    wide.frombytes(data)
    return array.array("H", (min(max(v, 0), 65535) for v in wide)).tobytes()


def connect(host=None, port=None):
    """Telescope at the given address or, without one, the first that answers."""
    if host:
        return Telescope(host, port or 32323)       # 32323 is the Seestar port
    found = discover()
    if not found:
        raise SystemExit("No Alpaca telescope found. Is it switched on, on the same network, "
                         "and is Alpaca enabled? You can also give the address with --host.")
    if len(found) > 1:
        print("More than one telescope answered:", ", ".join(f"{a}:{p}" for a, p in found))
        print("Using the first one. Choose another with --host and --port.")
    return Telescope(*found[0])


def add_connection_options(parser):
    """The same --host/--port options in every capture script."""
    parser.add_argument("--host", help="address of the telescope (default: search the network)")
    parser.add_argument("--port", type=int, help="Alpaca port (default: the one found, or 32323)")
