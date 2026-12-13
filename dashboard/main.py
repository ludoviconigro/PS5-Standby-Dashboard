"""Application entry point."""

from __future__ import annotations

import argparse
import logging
import sys

from dashboard.api import create_server
from dashboard.config import load_settings
from dashboard.database import SessionDatabase
from dashboard.poller import StatusService


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Server locale PS5 Standby Dashboard")
    parser.add_argument("--host", help="IPv4 privato LAN o 127.0.0.1; default: rilevamento LAN")
    parser.add_argument("--port", type=int, help="Porta HTTP (default: 8765)")
    parser.add_argument("--interval", type=int, help="Polling PSN, 30–60 secondi (default: 45)")
    args = parser.parse_args(argv)

    try:
        settings = load_settings(args.host, args.port, args.interval)
        database = SessionDatabase(settings.database_path)
        service = StatusService(database, interval_seconds=settings.poll_interval_seconds)
        server = create_server(service, settings.host, settings.port)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Avvio non riuscito: {error}", file=sys.stderr)
        return 2

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    service.start()
    print(f"Server attivo su http://{settings.host}:{settings.port}/stato")
    print(f"Polling PSN ogni {settings.poll_interval_seconds} secondi; database locale: {settings.database_path}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Arresto richiesto.")
    finally:
        service.stop()
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
