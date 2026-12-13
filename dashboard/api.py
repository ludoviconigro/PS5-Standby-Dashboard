"""Small JSON HTTP API for status and reserved console-control routes."""

from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from dashboard.config import validate_bind_host

STATIC_ROOT = Path(__file__).resolve().parents[1] / "frontend"


def create_server(service, host: str, port: int) -> ThreadingHTTPServer:
    host = validate_bind_host(host)
    if not 1024 <= port <= 65535 and port != 0:
        raise ValueError("La porta deve essere compresa tra 1024 e 65535.")

    class DashboardHandler(BaseHTTPRequestHandler):
        server_version = "PS5StandbyDashboard/1.0"
        sys_version = ""

        def log_message(self, _format, *args):
            # Avoid logging arbitrary request data, which could contain private values.
            return

        def _json(self, status: int, payload: dict, headers: dict | None = None) -> None:
            body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def _reject_body(self) -> bool:
            length = self.headers.get("Content-Length", "0")
            if self.headers.get("Transfer-Encoding") or length != "0":
                self._json(400, {"errore": "Questo endpoint non accetta un corpo di richiesta."})
                return True
            return False

        def _static_file(self, route: str) -> None:
            relative = "index.html" if route == "/" else unquote(route).lstrip("/")
            if any(part.startswith(".") for part in Path(relative).parts):
                self._json(404, {"errore": "Risorsa non trovata."})
                return
            try:
                root = STATIC_ROOT.resolve()
                target = (root / relative).resolve()
                target.relative_to(root)
                if not target.is_file():
                    raise FileNotFoundError
                body = target.read_bytes()
            except (OSError, ValueError):
                self._json(404, {"errore": "Risorsa non trovata."})
                return
            content_type, _encoding = mimetypes.guess_type(str(target))
            if target.suffix.lower() == ".js":
                content_type = "application/javascript"
            if content_type in ("text/html", "text/css", "application/javascript", "text/javascript", "application/json"):
                content_type += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type or "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' https: http:; connect-src 'self'; object-src 'none'; "
                "base-uri 'self'; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self._reject_body():
                return
            route = urlsplit(self.path).path
            if route == "/stato":
                self._json(200, service.snapshot())
            elif route in ("/ps5/accendi", "/ps5/riposo"):
                self._json(405, {"errore": "Metodo HTTP non consentito."}, {"Allow": "POST"})
            else:
                self._static_file(route)

        def do_POST(self):
            if self._reject_body():
                return
            route = urlsplit(self.path).path
            if route in ("/ps5/accendi", "/ps5/riposo"):
                self._json(501, {
                    "errore": "Funzione non implementata in questo milestone.",
                    "codice": "not_implemented",
                })
            elif route == "/stato":
                self._json(405, {"errore": "Metodo HTTP non consentito."}, {"Allow": "GET"})
            else:
                self._json(404, {"errore": "Endpoint non trovato."})

        def _method_not_allowed(self):
            allow = "GET" if urlsplit(self.path).path == "/stato" else "POST"
            self._json(405, {"errore": "Metodo HTTP non consentito."}, {"Allow": allow})

        do_PUT = _method_not_allowed
        do_PATCH = _method_not_allowed
        do_DELETE = _method_not_allowed
        do_OPTIONS = _method_not_allowed
        do_HEAD = _method_not_allowed

    class DashboardHTTPServer(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    return DashboardHTTPServer((host, port), DashboardHandler)
