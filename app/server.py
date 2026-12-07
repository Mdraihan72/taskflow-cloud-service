"""HTTP server: JSON REST API plus the static frontend.

Uses only the Python standard library (`http.server`) so the service runs with
zero dependencies — easy to containerise and deploy to any cloud. A threaded
server handles concurrent requests; structured logging aids diagnosability.

Run locally:   python -m app.server
Then open:     http://localhost:8080
"""
from __future__ import annotations

import json
import logging
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .service import TaskService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("taskflow.server")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

service = TaskService()


class Handler(BaseHTTPRequestHandler):
    server_version = "TaskFlow/1.0"

    # ---------- response helpers ----------
    def _send_json(self, payload, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError("Request body is not valid JSON") from exc

    def _serve_static(self, route: str) -> None:
        if route in ("", "/"):
            route = "/index.html"
        safe = os.path.normpath(route).lstrip("/\\")
        full = os.path.join(FRONTEND_DIR, safe)
        if not os.path.abspath(full).startswith(FRONTEND_DIR) or not os.path.isfile(full):
            self._send_json({"error": "Not found"}, 404)
            return
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        with open(full, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ---------- routes ----------
    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route == "/api/health":
            self._send_json(service.health())
        elif route == "/api/tasks":
            self._send_json({"tasks": service.list_tasks()})
        elif route == "/api/tasks/next":
            self._send_json({"task": service.next_task()})
        elif route == "/api/stats":
            self._send_json(service.stats())
        else:
            self._serve_static(route)

    def do_POST(self) -> None:
        route = urlparse(self.path).path
        try:
            if route == "/api/tasks":
                data = self._read_json()
                task = service.create_task(
                    title=data.get("title", ""),
                    priority=data.get("priority", "medium"),
                    description=data.get("description", ""),
                )
                self._send_json({"task": task}, 201)
            elif route == "/api/tasks/complete":
                data = self._read_json()
                task = service.complete_task(data.get("id", ""))
                if task is None:
                    self._send_json({"error": "Task not found"}, 404)
                else:
                    self._send_json({"task": task})
            else:
                self._send_json({"error": "Not found"}, 404)
        except ValueError as exc:
            log.warning("Bad request on %s: %s", route, exc)
            self._send_json({"error": str(exc)}, 400)

    def log_message(self, fmt: str, *args) -> None:  # route access logs to our logger
        log.info("%s - %s", self.address_string(), fmt % args)


def create_server(host: str = "0.0.0.0", port: "int | None" = None) -> ThreadingHTTPServer:
    port = int(port or os.environ.get("PORT", 8080))
    httpd = ThreadingHTTPServer((host, port), Handler)
    log.info("TaskFlow listening on http://%s:%s", host, port)
    return httpd


def main() -> None:
    httpd = create_server()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:  # pragma: no cover
        log.info("Shutting down")
        httpd.shutdown()


if __name__ == "__main__":
    main()
