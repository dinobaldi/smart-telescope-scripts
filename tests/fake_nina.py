"""
A pretend N.I.N.A.: it answers to the calls used by night_session.py.

Its mount is deliberately wrong by three degrees, and the first picture cannot
be solved ("clouds"): exactly the situations the script must survive.

Author: Dino Baldi - MIT license
"""
import datetime as dt
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class State:
    def __init__(self):
        self.error = (3.0, -1.5)            # degrees between what the mount says and the truth
        self.position, self.filter = (0.0, 0.0), 1
        self.solutions, self.clouds = 0, 1
        self.result, self.calls, self.saved = None, [], []


def start(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            url = urllib.parse.urlparse(self.path)
            path = url.path.replace("/v2/api", "")
            values = dict(urllib.parse.parse_qsl(url.query))
            state.calls.append(path)
            answer = "ok"
            if path.endswith("/info"):
                answer = dict(DeviceId="fake", Connected=True, Slewing=False, SelectedFilter={"Id": state.filter})
            elif path.endswith("change-filter"):
                state.filter = int(values["filterId"])
            elif path.endswith("mount/slew"):
                state.position = float(values["ra"]), float(values["dec"])
            elif path.endswith("camera/capture") and values.get("getResult"):
                answer = {"PlateSolveResult": state.result or {}}
            elif path.endswith("camera/capture") and values.get("solve"):
                state.solutions += 1
                clear = state.solutions > state.clouds
                state.result = dict(SolveTime=dt.datetime.now().astimezone().isoformat(), Success=clear,
                                    Coordinates=dict(RADegrees=(state.position[0] - state.error[0]) % 360,
                                                     Dec=state.position[1] - state.error[1]))
            elif path.endswith("camera/capture"):
                state.saved.append((values["imageType"], state.filter))
            body = json.dumps(dict(Response=answer, Success=True, Error="")).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
