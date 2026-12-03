"""Relay live Colab rollouts through the browser host to the local DeepSeek client."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import time

from protocol import digest, read_rows, strict_json, write_json
from teacher import Teacher, score_rollout_request


def serve(root, cases_path, env_path, descriptor, seconds):
    cases = {row["id"]: row for row in read_rows(cases_path)}
    if not cases or any(row["split"] != "train" for row in cases.values()):
        raise ValueError("The reward bridge requires a frozen train-only allowlist")
    teacher = Teacher(root, env_path)
    route = "/reward/" + secrets.token_urlsafe(24)

    class RewardHandler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            return

        def reply(self, status, result):
            data = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            if self.path != route:
                self.reply(404, {})
                return
            try:
                size = int(self.headers["Content-Length"])
                if not 0 < size <= 65536:
                    raise ValueError("Invalid request size")
                request = strict_json(self.rfile.read(size).decode("utf-8"))
                case = request["case"]
                items = request["completions"]
                if case != cases.get(case["id"]) or type(request["step"]) is not int or request["step"] < 0:
                    raise ValueError("Unapproved training case or step")
                if not isinstance(items, list) or len(items) != 4 or any(
                    not isinstance(item, str) or len(item) > 6000 for item in items
                ):
                    raise ValueError("Expected four bounded quiz rollouts")
            except (KeyError, UnicodeError, TypeError, ValueError):
                self.reply(400, {"error": "invalid training rollout"})
                return
            key = digest(request)
            try:
                result = score_rollout_request(teacher, request)
            except RuntimeError:
                self.reply(502, {"error": "teacher scoring failed", "request_sha256": key})
                return
            write_json(root / "reward-receipts" / f"{key}.json", result)
            self.reply(200, result)

    deadline = time.monotonic() + seconds
    with HTTPServer(("127.0.0.1", 0), RewardHandler) as server:
        server.timeout = 2
        write_json(descriptor, {"url": f"http://127.0.0.1:{server.server_port}{route}",
                                "case_count": len(cases), "case_manifest_sha256": digest(list(cases.values()))})
        print("Local reward relay ready", flush=True)
        while time.monotonic() < deadline:
            server.handle_request()
    descriptor.unlink(missing_ok=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("cases", type=Path)
    cli.add_argument("descriptor", type=Path)
    cli.add_argument("--env", type=Path, default=Path(".env"))
    cli.add_argument("--seconds", type=int, default=1200)
    args = cli.parse_args()
    serve(args.root, args.cases, args.env, args.descriptor, args.seconds)
