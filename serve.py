"""Serve the prototype on the local network with caching off.

Usage: python3 serve.py [port]   (default port 8000)
Then open http://<this Mac's address>:<port>/ on each device (/latency/ for step 0).
"""
import functools
import http.server
import socket
import sys
from pathlib import Path


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".webmanifest": "application/manifest+json"}

    def end_headers(self):
        # Devices must always load the latest version while we iterate.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def lan_address():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))  # no packet is sent; this only picks the LAN interface
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    root = Path(__file__).resolve().parent
    handler = functools.partial(NoCacheHandler, directory=str(root))
    with http.server.ThreadingHTTPServer(("", port), handler) as server:
        print(f"Serving {root}")
        print(f"Open http://{lan_address()}:{port}/", flush=True)
        server.serve_forever()
