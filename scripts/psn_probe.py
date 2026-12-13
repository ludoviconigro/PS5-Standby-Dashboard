"""Minimal PSN authentication and current-activity probe for Milestone 0."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def read_npsso(env_path: Path) -> str | None:
    """Read NPSSO from .env without placing it in process arguments or logs."""
    if not env_path.is_file():
        return None

    for line in env_path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*NPSSO\s*=\s*(.*?)\s*$", line)
        if match:
            value = match.group(1)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            return value or None
    return None


def main() -> int:
    npsso = read_npsso(Path(__file__).resolve().parents[1] / ".env")
    if not npsso:
        print("NPSSO non configurato: inserisci NPSSO nel file .env locale.")
        return 2

    try:
        from psnawp_api import PSNAWP
    except ImportError:
        print("Dipendenza PSNAWP mancante. Installa requirements.txt nell'ambiente attivo.")
        return 2

    try:
        client = PSNAWP(npsso).me()
        presence_response = client.get_presences([client.account_id])
    except Exception as error:  # Network, authentication, and API errors vary by release.
        # Exception messages from third-party code may contain request details. Report
        # only the type and redact the secret if it appears in the type for any reason.
        error_type = type(error).__name__.replace(npsso, "[redatto]")
        print(f"Autenticazione o richiesta PSN non riuscita ({error_type}).")
        print("Controlla rete, validità NPSSO e permessi del profilo; nessun token è stato mostrato.")
        return 1
    finally:
        npsso = ""

    print("Autenticazione PSN: riuscita (richiesta autenticata completata).")
    try:
        basic_presence = presence_response["basicPresences"][0]
    except (KeyError, IndexError, TypeError):
        print("Attività corrente: risposta assente o in formato inatteso.")
        return 0

    games = basic_presence.get("gameTitleInfoList") or []
    if not games:
        print("Attività corrente: nessun gioco restituito (console inattiva oppure attività non visibile).")
        print(f"Stato PSN: {basic_presence.get('availability', 'non disponibile')}")
        return 0

    game = games[0]
    title = game.get("titleName")
    icon_url = game.get("npTitleIconUrl")
    print("Attività corrente: gioco restituito.")
    print(f"Titolo disponibile: {'sì' if title else 'no'}")
    if title:
        print(f"Gioco: {title}")
    print(f"Piattaforma: {game.get('launchPlatform') or game.get('format') or 'non disponibile'}")
    print(f"ID titolo disponibile: {'sì' if game.get('npTitleId') else 'no'}")
    print(f"URL icona artwork disponibile: {'sì' if icon_url else 'no'}")
    if icon_url:
        print(f"URL icona: {icon_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
