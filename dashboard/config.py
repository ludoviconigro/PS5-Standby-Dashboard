"""Cross-platform application configuration and local .env loading."""

from __future__ import annotations

import ipaddress
import os
import re
import socket
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_local_env(path: Path = PROJECT_ROOT / ".env") -> None:
    """Load simple KEY=value entries without printing or exporting their values."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", line)
        if not match or match.group(1) in os.environ:
            continue
        key, value = match.groups()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ[key] = value


def discover_lan_ipv4() -> str:
    """Return the private IPv4 selected for outbound routing, without sending data."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 80))  # TEST-NET-1; UDP connect sends no packet.
        address = probe.getsockname()[0]
    finally:
        probe.close()
    parsed = ipaddress.ip_address(address)
    if parsed.version != 4 or not parsed.is_private or parsed.is_loopback:
        raise RuntimeError("Non è stato possibile individuare un'interfaccia IPv4 LAN privata.")
    return address


def validate_bind_host(host: str) -> str:
    """Allow only a private LAN address or loopback, never a public bind address."""
    try:
        address = ipaddress.ip_address(host)
    except ValueError as exc:
        raise ValueError("L'indirizzo di ascolto deve essere un IPv4 letterale.") from exc
    if address.version != 4 or not (address.is_private or address.is_loopback):
        raise ValueError("L'indirizzo di ascolto deve essere IPv4 privato o loopback.")
    return str(address)


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    poll_interval_seconds: int
    database_path: Path


def load_settings(host: str | None = None, port: int | None = None,
                  interval: int | None = None) -> Settings:
    load_local_env()
    configured_host = host or os.environ.get("DASHBOARD_HOST")
    if configured_host:
        bind_host = validate_bind_host(configured_host)
    else:
        try:
            bind_host = discover_lan_ipv4()
        except (OSError, RuntimeError) as exc:
            raise RuntimeError(
                "Interfaccia LAN non rilevata. Specifica --host con l'IPv4 privato del Mac/PC."
            ) from exc

    try:
        bind_port = port if port is not None else int(os.environ.get("DASHBOARD_PORT", "8765"))
        poll_interval = interval if interval is not None else int(
            os.environ.get("POLL_INTERVAL_SECONDS", "45")
        )
    except ValueError as exc:
        raise ValueError("Porta e intervallo devono essere numeri interi.") from exc
    if not 1024 <= bind_port <= 65535:
        raise ValueError("La porta deve essere compresa tra 1024 e 65535.")
    if not 30 <= poll_interval <= 60:
        raise ValueError("L'intervallo di polling deve essere compreso tra 30 e 60 secondi.")

    database_value = os.environ.get("DATABASE_PATH", "data/sessions.sqlite3")
    database_path = Path(database_value)
    if not database_path.is_absolute():
        database_path = PROJECT_ROOT / database_path
    return Settings(bind_host, bind_port, poll_interval, database_path)
