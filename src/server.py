#!/usr/bin/env python3
"""Local simulation API and static server for Nexus Sentinel."""

from __future__ import annotations

import json
import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from benchmark import load_scenarios, run_benchmark
from nexus_sentinel import analyze


ROOT = Path(__file__).resolve().parent.parent
WEB_ROOT = ROOT / "web"
SCENARIO_ROOT = ROOT / "scenarios"

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}


class AppHandler(BaseHTTPRequestHandler):
    server_host: str = "127.0.0.1"
    server_port: int = 8765

    def _write_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = file_path.read_bytes()
        mime = MIME_TYPES.get(file_path.suffix.lower(), "application/octet-stream")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)

        if parsed.path == "/api/health":
            self._write_json(
                200,
                {
                    "ok": True,
                    "service": "nexus-sentinel",
                    "host": self.server_host,
                    "port": self.server_port,
                    "base_url": f"http://{self.server_host}:{self.server_port}",
                },
            )
            return

        if parsed.path == "/api/scenarios":
            self._write_json(200, {"scenarios": load_scenarios(SCENARIO_ROOT)})
            return

        if parsed.path == "/api/benchmark":
            scenarios = load_scenarios(SCENARIO_ROOT)
            self._write_json(200, run_benchmark(scenarios))
            return

        relative = parsed.path.lstrip("/")
        if relative in {"", "/"}:
            relative = "index.html"
        target = WEB_ROOT / relative
        self._serve_file(target)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/api/simulate":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            self._write_json(400, {"error": "Request body is required"})
            return
        raw = self.rfile.read(length).decode("utf-8")
        try:
            payload = json.loads(raw)
            result = analyze(payload)
        except json.JSONDecodeError:
            self._write_json(400, {"error": "Invalid JSON body"})
            return
        except Exception as exc:  # broad catch to keep demo server stable
            self._write_json(400, {"error": str(exc)})
            return
        self._write_json(200, result)

    def log_message(self, format: str, *args: object) -> None:
        # Keep output concise for demo runs.
        return


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Nexus Sentinel local server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind")
    parser.add_argument("--port", type=int, default=8765, help="Preferred port")
    return parser.parse_args()


def run(host: str = "127.0.0.1", port: int = 8765) -> None:
    selected_port = port
    server = None
    for candidate in range(port, port + 10):
        try:
            server = ThreadingHTTPServer((host, candidate), AppHandler)
            selected_port = candidate
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit(f"Unable to bind server on {host}:{port}-{port + 9}")

    AppHandler.server_host = host
    AppHandler.server_port = selected_port
    print(f"Nexus Sentinel server running at http://{host}:{selected_port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    args = parse_args()
    run(args.host, args.port)
