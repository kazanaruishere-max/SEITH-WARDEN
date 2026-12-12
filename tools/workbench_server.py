"""Localhost-only HTTP server for SEITH-WARDEN Compliance Officer Workbench UI."""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.workbench_api import (  # noqa: E402
    handle_hitl_decision,
    handle_hitl_list,
    handle_sample_data,
    handle_sandbox,
    handle_seller_audit,
    handle_sop_batch,
)

_UI_PATH = Path(__file__).with_name("workbench_ui.html")


class WorkbenchHandler(BaseHTTPRequestHandler):
    """HTTP handler for the Compliance Officer Workbench UI and JSON API."""

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send(200, b'{"status":"ok"}', "application/json; charset=utf-8")
            return
        if parsed.path == "/api/hitl":
            res = handle_hitl_list()
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
            return
        if parsed.path == "/api/samples":
            kind = parse_qs(parsed.query).get("kind", [""])[0]
            res = handle_sample_data(kind)
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
            return
        if parsed.path == "/":
            html = _UI_PATH.read_bytes()
            self._send(200, html, "text/html; charset=utf-8")
            return
        self._send(404, b'{"error":"not found"}', "application/json; charset=utf-8")

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send(400, b'{"status":"ERROR","reason":"Invalid JSON"}', "application/json")
            return

        routes = {
            "/api/sandbox": handle_sandbox,
            "/api/hitl": handle_hitl_decision,
            "/api/sop-batch": handle_sop_batch,
            "/api/seller-audit": handle_seller_audit,
        }
        fn = routes.get(self.path)
        if not fn:
            self._send(404, b'{"error":"not found"}', "application/json; charset=utf-8")
            return
        res = fn(payload)
        self._send(200, json.dumps(res, ensure_ascii=False).encode("utf-8"), "application/json")


def create_workbench_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    """Create a localhost-bound ThreadingHTTPServer for the Workbench UI."""
    return ThreadingHTTPServer((host, port), WorkbenchHandler)


if __name__ == "__main__":
    srv = create_workbench_server()
    print(f"SEITH-WARDEN Workbench listening on http://127.0.0.1:{srv.server_address[1]}")
    srv.serve_forever()
