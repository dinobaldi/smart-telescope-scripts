#!/usr/bin/env python3
"""
alpaca_bridge.py - a patient middleman between a PC and a telescope

One night my laptop could not reach the Seestar any more, while a Raspberry Pi
in the same place could. So I wrote this little program for the Raspberry Pi:
it pretends to be the telescope and passes everything on.

    [PC with N.I.N.A.]  <-->  [this script]  <-->  [telescope]

It also:
  * tries again when the Wi-Fi drops the connection, before anyone notices;
  * answers the Alpaca discovery, so the PC finds it by itself;
  * writes down slow or broken answers, so you know whom to blame.

    python alpaca_bridge.py 192.168.1.50
    python alpaca_bridge.py 192.168.1.50 --port 32323

It forwards bytes without looking into the pictures. Use it only inside your
home network: Alpaca has no password, whoever reaches the bridge can move the
telescope.

Author: Dino Baldi - MIT license
"""
import argparse
import asyncio
import json
import time

DISCOVERY_PORT = 32227
SLOW = 4.0                      # seconds: above this an answer is worth a note


def log(*what):
    print(time.strftime("%H:%M:%S"), *what, flush=True)


class Bridge:
    def __init__(self, telescope, port, attempts=5):
        self.telescope, self.port, self.attempts = telescope, port, attempts

    async def open_telescope(self):
        """Connect to the telescope, insisting a little."""
        for attempt in range(1, self.attempts + 1):
            try:
                streams = await asyncio.wait_for(
                    asyncio.open_connection(self.telescope, self.port), timeout=3)
                if attempt > 1:
                    log("connected at attempt", attempt)
                return streams
            except (OSError, asyncio.TimeoutError) as e:
                log(f"attempt {attempt} failed: {type(e).__name__}")
                await asyncio.sleep(0.3)
        return None

    async def serve(self, pc_in, pc_out):
        """One of these runs for every connection opened by the PC."""
        streams = await self.open_telescope()
        if not streams:
            log("the telescope does not answer, giving up on this request")
            pc_out.close()
            return
        scope_in, scope_out = streams
        # shared between the two directions, only to write a useful log
        state = {"request": b"", "asked": time.time(), "received": 0}

        async def pc_to_telescope():
            try:
                while data := await pc_in.read(65536):
                    state.update(request=data.split(b"\r\n")[0][:90], asked=time.time(), received=0)
                    scope_out.write(data)
                    await scope_out.drain()
            except OSError:
                pass                    # the PC went away: nothing to complain about
            finally:
                scope_out.close()

        async def telescope_to_pc():
            try:
                while data := await scope_in.read(65536):
                    if state["received"] == 0:
                        self.comment(data, state)
                    state["received"] += len(data)
                    pc_out.write(data)
                    await pc_out.drain()    # never faster than the PC can take
            except OSError as e:
                log("interrupted after", state["received"], "bytes:", type(e).__name__, state["request"])
            finally:
                pc_out.close()

        await asyncio.gather(pc_to_telescope(), telescope_to_pc())

    @staticmethod
    def comment(first, state):
        """Look at the first piece of an answer and note anything unusual."""
        waited = time.time() - state["asked"]
        if waited > SLOW:
            log(f"slow answer, {waited:.1f} s:", state["request"])
        if first.startswith(b"HTTP") and b" 200 " not in first[:20]:
            log("not a good answer:", first[:30], state["request"])
        if b"/connected" in state["request"].lower() and b'"Value":false' in first:
            log("the telescope says it is NOT connected")


class Discovery(asyncio.DatagramProtocol):
    """Answer "it is me!" when a program looks for Alpaca devices."""

    def __init__(self, port):
        self.answer = json.dumps({"AlpacaPort": port}).encode()

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, sender):
        if data.startswith(b"alpacadiscovery"):
            self.transport.sendto(self.answer, sender)


async def run(args):
    loop = asyncio.get_running_loop()
    if not args.no_discovery:
        await loop.create_datagram_endpoint(lambda: Discovery(args.listen_port),
                                            local_addr=("0.0.0.0", DISCOVERY_PORT), allow_broadcast=True)
    bridge = Bridge(args.telescope, args.port)
    server = await asyncio.start_server(bridge.serve, args.listen, args.listen_port)
    log(f"bridge ready: {args.listen}:{args.listen_port} -> {args.telescope}:{args.port}")
    async with server:
        await server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description="Forward Alpaca traffic to a telescope, with patience.")
    parser.add_argument("telescope", help="address of the real telescope")
    parser.add_argument("--port", type=int, default=32323, help="its Alpaca port (default 32323, Seestar)")
    parser.add_argument("--listen", default="0.0.0.0", help="address to listen on (default: all of them)")
    parser.add_argument("--listen-port", type=int, default=32323)
    parser.add_argument("--no-discovery", action="store_true", help="do not answer the Alpaca discovery")
    try:
        asyncio.run(run(parser.parse_args()))
    except KeyboardInterrupt:
        log("bye")


if __name__ == "__main__":
    main()
