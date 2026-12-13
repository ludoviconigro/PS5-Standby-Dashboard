"""PSNAWP adapter. NPSSO is read locally and never included in status or logs."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Activity:
    status: str
    game: dict | None = None


class PSNFailure(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.public_message = message


class PSNProvider:
    def __init__(self):
        self.npsso = os.environ.get("NPSSO", "").strip()
        self.client = None

    def current_activity(self) -> Activity:
        if not self.npsso:
            raise PSNFailure("credentials_missing", "NPSSO non configurato nel file .env.")
        try:
            from psnawp_api import PSNAWP
            if self.client is None:
                self.client = PSNAWP(self.npsso).me()
            account_id = self.client.account_id
            response = self.client.get_presences([account_id])
        except ImportError:
            raise PSNFailure("dependency_missing", "Dipendenza PSNAWP non installata.") from None
        except Exception as error:
            error_name = type(error).__name__.lower()
            if "auth" in error_name or "forbidden" in error_name:
                code = "authentication_failed"
                message = "Autenticazione PSN fallita: NPSSO scaduto o non valido, oppure accesso negato."
            elif any(part in error_name for part in ("connection", "timeout", "network", "request")):
                code = "network_error"
                message = "PSN non raggiungibile o richiesta di rete non riuscita."
            else:
                code = "psn_request_failed"
                message = "Richiesta PSN non riuscita."
            # Do not log or return the exception text; third-party errors may include secrets.
            raise PSNFailure(code, message) from None

        records = response.get("basicPresences") if isinstance(response, dict) else None
        if not isinstance(records, list) or not records:
            return Activity("unknown")
        presence = records[0]
        if not isinstance(presence, dict):
            return Activity("unknown")
        if "gameTitleInfoList" not in presence:
            return Activity("unknown")
        games = presence.get("gameTitleInfoList")
        if not isinstance(games, list):
            return Activity("unknown")
        if not games:
            # A successful presence with no title is idle activity, not console power state.
            return Activity("idle")
        item = games[0]
        if not isinstance(item, dict):
            return Activity("metadata_incomplete")
        game = {
            "game_id": item.get("npTitleId"),
            "title": item.get("titleName"),
            "platform": item.get("launchPlatform") or item.get("format"),
            "icon_url": item.get("npTitleIconUrl"),
        }
        if not game["title"]:
            return Activity("metadata_incomplete", game)
        return Activity("playing", game)
