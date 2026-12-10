"""Zero-dependency local HTTP dev server using Python stdlib only.

Run inside ``dtech_api/cloud_run/``:
    python3 dev_server.py --port 8080
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import parse_qs, urlparse

from handlers import (
    FORBIDDEN_ORIGIN_RESPONSE,
    handle_catalog,
    handle_health,
    handle_questions,
    handle_root,
    verify_gateway_secret,
)


class DTechDevHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        accept_enc = (self.headers.get("Accept-Encoding") or "").lower()
        use_gzip = "gzip" in accept_enc and len(raw) >= 1000
        body = gzip.compress(raw, compresslevel=6) if use_gzip else raw

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        if use_gzip:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        status = 200 if parsed.path in ("/", "", "/health") else 404
        self.send_response(status)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        qs = {k: v[-1] for k, v in parse_qs(parsed.query).items()}

        if parsed.path in ("/", ""):
            st, body = handle_root()
        elif parsed.path == "/health":
            st, body = handle_health()
        elif parsed.path == "/v1/catalog":
            if not verify_gateway_secret(self.headers.get("X-Gateway-Secret")):
                st, body = FORBIDDEN_ORIGIN_RESPONSE
            else:
                inc_indev = (self.headers.get("X-Dtech-Indev") or "").strip() == "1"
                st, body = handle_catalog(grade=qs.get("grade"), subject=qs.get("subject"), include_indev=inc_indev)
        elif parsed.path == "/v1/questions":
            if not verify_gateway_secret(self.headers.get("X-Gateway-Secret")):
                st, body = FORBIDDEN_ORIGIN_RESPONSE
            else:
                inc_indev = (self.headers.get("X-Dtech-Indev") or "").strip() == "1"
                st, body = handle_questions(qs, include_indev=inc_indev)
        else:
            st, body = 404, {"error": f"Unknown route '{parsed.path}'"}

        self._send_json(st, body)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/v1/questions":
            self._send_json(404, {"error": f"POST not supported for '{parsed.path}'"})
            return
        if not verify_gateway_secret(self.headers.get("X-Gateway-Secret")):
            st, body = FORBIDDEN_ORIGIN_RESPONSE
            self._send_json(st, body)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0

        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON body."})
            return

        if not isinstance(body, dict):
            self._send_json(400, {"error": "Request body must be a JSON object."})
            return

        inc_indev = (self.headers.get("X-Dtech-Indev") or "").strip() == "1"
        st, payload = handle_questions(body, include_indev=inc_indev)
        self._send_json(st, payload)

    def log_message(self, format: str, *args: Any) -> None:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="D-TECH Question API local dev server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8080")))
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), DTechDevHandler)
    print(f"D-TECH Local API Dev Server listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dev server.")
        server.server_close()


if __name__ == "__main__":
    main()
