from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from dashboard.api import create_server
from dashboard.database import SessionDatabase
from dashboard.poller import StatusService
from dashboard.config import discover_lan_ipv4


class EmptyProvider:
    def current_activity(self):
        from dashboard.psn import Activity
        return Activity("idle")


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = StatusService(SessionDatabase(Path(self.temp.name) / "test.sqlite3"), EmptyProvider())
        self.server = create_server(self.service, "127.0.0.1", 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%s" % self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def test_status_endpoint_returns_json_and_unknown_console_state(self):
        self.service.poll_once()
        with urlopen(self.base + "/stato", timeout=3) as response:
            body = json.loads(response.read().decode("utf-8"))
            self.assertEqual(response.status, 200)
            self.assertIn("application/json", response.headers["Content-Type"])
        self.assertEqual(body["activity"]["status"], "idle")
        self.assertEqual(body["console"]["status"], "unknown")

    def test_dashboard_and_local_assets_are_served(self):
        frontend = Path(__file__).resolve().parents[1] / "frontend"
        with urlopen(self.base + "/", timeout=3) as response:
            html = response.read().decode("utf-8")
            self.assertEqual(response.status, 200)
            self.assertIn("text/html", response.headers["Content-Type"])
            self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
            self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
        self.assertIn('<html lang="it">', html)
        with urlopen(self.base + "/layout.json", timeout=3) as response:
            layout = json.loads(response.read().decode("utf-8"))
        self.assertEqual([page["title"] for page in layout["pages"]], ["Ora", "Controlli"])
        for asset in frontend.rglob("*"):
            if not asset.is_file() or asset.name == "index.html" or any(
                part.startswith(".") for part in asset.relative_to(frontend).parts
            ):
                continue
            route = "/" + asset.relative_to(frontend).as_posix()
            with urlopen(self.base + route, timeout=3) as response:
                self.assertEqual(response.status, 200, route)
                body = response.read().decode("utf-8")
                self.assertNotIn("https://cdn.", body.lower(), route)

    def test_static_file_route_cannot_escape_frontend_root(self):
        with self.assertRaises(HTTPError) as raised:
            urlopen(self.base + "/%2e%2e/.env", timeout=3)
        self.assertEqual(raised.exception.code, 404)
        raised.exception.close()
        with self.assertRaises(HTTPError) as raised:
            urlopen(self.base + "/assets/.DS_Store", timeout=3)
        self.assertEqual(raised.exception.code, 404)
        raised.exception.close()

    def test_unknown_route_and_request_body_are_rejected(self):
        with self.assertRaises(HTTPError) as raised:
            urlopen(self.base + "/wrong", timeout=3)
        self.assertEqual(raised.exception.code, 404)
        raised.exception.close()
        request = Request(self.base + "/stato", data=b"bad", method="GET")
        with self.assertRaises(HTTPError) as raised:
            urlopen(request, timeout=3)
        self.assertEqual(raised.exception.code, 400)
        raised.exception.close()

    def test_control_endpoints_are_explicitly_not_implemented(self):
        request = Request(self.base + "/ps5/accendi", data=b"", method="POST")
        with self.assertRaises(HTTPError) as raised:
            urlopen(request, timeout=3)
        self.assertEqual(raised.exception.code, 501)
        self.assertEqual(json.loads(raised.exception.read())["codice"], "not_implemented")
        raised.exception.close()

    def test_wrong_method_is_rejected(self):
        request = Request(self.base + "/stato", data=b"", method="POST")
        with self.assertRaises(HTTPError) as raised:
            urlopen(request, timeout=3)
        self.assertEqual(raised.exception.code, 405)
        self.assertEqual(raised.exception.headers["Allow"], "GET")
        raised.exception.close()

    def test_api_cannot_bind_a_public_address(self):
        with self.assertRaises(ValueError):
            create_server(self.service, "8.8.8.8", 8765)

    def test_api_is_reachable_on_detected_private_lan_address(self):
        try:
            address = discover_lan_ipv4()
            lan_server = create_server(self.service, address, 0)
        except (OSError, RuntimeError) as error:
            self.skipTest("Interfaccia LAN non accessibile in questo ambiente: %s" % type(error).__name__)
        thread = threading.Thread(target=lan_server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen("http://%s:%s/stato" % (address, lan_server.server_address[1]), timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(json.loads(response.read())["console"]["status"], "unknown")
        finally:
            lan_server.shutdown()
            lan_server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
