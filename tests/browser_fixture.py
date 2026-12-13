"""Local-only sample data server for manual desktop browser checks; no PSN login."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from dashboard.api import create_server
from dashboard.database import SessionDatabase
from dashboard.poller import StatusService
from dashboard.psn import Activity, PSNFailure


class SampleProvider:
    def __init__(self, scenario):
        self.scenario = scenario

    def current_activity(self):
        if self.scenario == "error":
            raise PSNFailure("authentication_failed", "Autenticazione PSN fallita: credenziali scadute.")
        if self.scenario == "idle":
            return Activity("idle")
        return Activity("playing", {
            "game_id": "DEMO_00000",
            "title": "Gioco dimostrativo",
            "platform": "PS5",
            "icon_url": None,
        })


def main():
    parser = argparse.ArgumentParser(description="Server locale con dati dimostrativi")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--scenario", choices=("playing", "idle", "error"), default="playing")
    args = parser.parse_args()
    temporary_data = tempfile.TemporaryDirectory(prefix="dashboard-browser-")
    database = SessionDatabase(Path(temporary_data.name) / "sessions.sqlite3")
    service = StatusService(database, SampleProvider(args.scenario))
    service.poll_once()
    server = create_server(service, "127.0.0.1", args.port)
    print("Scenario %s su http://127.0.0.1:%s/" % (args.scenario, args.port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        temporary_data.cleanup()


if __name__ == "__main__":
    main()
