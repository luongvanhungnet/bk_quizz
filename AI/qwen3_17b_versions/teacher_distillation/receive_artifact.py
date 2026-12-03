"""Receive one verified Colab archive over loopback when the Files download UI fails."""

import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
import secrets
import time
from urllib.parse import parse_qs, urlparse

from protocol import write_json


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def receive(target, size, expected, descriptor, seconds):
    if not re.fullmatch(r"[a-f0-9]{64}", expected) or not 0 < size < 2_000_000_000:
        raise ValueError("Expected an explicit SHA-256 and archive length")
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    if target.exists():
        if target.stat().st_size == size and file_hash(target) == expected:
            return
        raise FileExistsError(target)
    route = "/artifact/" + secrets.token_urlsafe(24)

    class Receiver(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            return

        def reply(self, status, data):
            content = json.dumps(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def do_GET(self):
            if self.path != route:
                self.reply(404, {})
                return
            self.reply(200, {"offset": partial.stat().st_size if partial.exists() else 0})

        def do_POST(self):
            parsed = urlparse(self.path)
            if parsed.path != route:
                self.reply(404, {})
                return
            try:
                offset = int(parse_qs(parsed.query)["offset"][0])
                length = int(self.headers["Content-Length"])
            except (KeyError, TypeError, ValueError):
                self.reply(400, {})
                return
            current = partial.stat().st_size if partial.exists() else 0
            if offset != current or not 0 < length <= min(size - current, 2_097_152):
                self.reply(409, {"offset": current})
                return
            data = self.rfile.read(length)
            if len(data) != length:
                self.reply(400, {})
                return
            with partial.open("ab") as file:
                file.write(data)
            received = current + length
            verified = received == size and file_hash(partial) == expected
            if verified:
                partial.replace(target)
            self.reply(200 if received < size or verified else 422, {"received": received, "verified": verified})

    with HTTPServer(("127.0.0.1", 0), Receiver) as server:
        server.timeout = 5
        write_json(descriptor, {"url": f"http://127.0.0.1:{server.server_port}{route}", "size": size, "sha256": expected})
        print("Loopback artifact receiver ready", flush=True)
        deadline = time.monotonic() + seconds
        while not target.exists() and time.monotonic() < deadline:
            server.handle_request()
    descriptor.unlink(missing_ok=True)
    if not target.exists():
        raise TimeoutError("Archive transfer timed out. Partial data retained for resume.")
    print(f"Verified {size} bytes SHA-256 {expected}", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("target", type=Path)
    cli.add_argument("size", type=int)
    cli.add_argument("sha256")
    cli.add_argument("descriptor", type=Path)
    cli.add_argument("--seconds", type=int, default=1800)
    args = cli.parse_args()
    receive(args.target, args.size, args.sha256, args.descriptor, args.seconds)
