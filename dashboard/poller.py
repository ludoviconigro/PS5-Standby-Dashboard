"""Background PSN polling and session lifecycle management."""

from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone

from dashboard.database import SessionDatabase
from dashboard.psn import Activity, PSNFailure, PSNProvider

LOGGER = logging.getLogger("ps5_dashboard")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class StatusService:
    def __init__(self, database: SessionDatabase, provider=None, interval_seconds: int = 45):
        self.database = database
        self.provider = provider or PSNProvider()
        self.interval_seconds = interval_seconds
        self._lock = threading.RLock()
        self._stop = threading.Event()
        self._thread = None
        self._state = {
            "psn": {
                "status": "not_checked",
                "last_attempt_at": None,
                "last_success_at": None,
                "error": None,
            },
            "console": {"status": "unknown"},
            "activity": {
                "status": "unknown", "game": None,
                "session_id": None, "session_started_at": None,
            },
            "storage": {"status": "available", "error": None},
            "poll_interval_seconds": interval_seconds,
        }

    def poll_once(self) -> dict:
        attempted_at = utc_now()
        try:
            result = self.provider.current_activity()
            if not isinstance(result, Activity):
                raise PSNFailure("invalid_response", "Risposta PSN in formato inatteso.")
        except PSNFailure as failure:
            LOGGER.warning("Polling PSN non riuscito: %s", failure.code)
            with self._lock:
                self._state["psn"].update({
                    "status": "unavailable",
                    "last_attempt_at": attempted_at,
                    "error": {"code": failure.code, "message": failure.public_message},
                })
                # Clear current activity so a failed poll never presents stale data as current.
                self._state["activity"] = {
                    "status": "unknown", "game": None,
                    "session_id": None, "session_started_at": None,
                }
                self._state["console"] = {"status": "unknown"}
                return self.snapshot()
        except Exception as error:
            LOGGER.warning("Errore interno nel polling PSN: %s", type(error).__name__)
            with self._lock:
                self._state["psn"].update({
                    "status": "unavailable",
                    "last_attempt_at": attempted_at,
                    "error": {"code": "internal_error", "message": "Errore interno durante il polling."},
                })
                self._state["activity"] = {
                    "status": "unknown", "game": None,
                    "session_id": None, "session_started_at": None,
                }
                self._state["console"] = {"status": "unknown"}
                return self.snapshot()

        observed_at = utc_now()
        game = result.game
        session_id = None
        session_started_at = None
        storage_failure = None
        try:
            if result.status == "playing" and game and game.get("title"):
                session_id = self.database.record_game(game, observed_at)
                current_session = self.database.current_session()
                if current_session and current_session["id"] == session_id:
                    session_started_at = current_session["started_at"]
            elif result.status == "idle":
                self.database.close_current(observed_at)
            # Unknown or incomplete data does not close an open session.
        except Exception as error:
            storage_failure = type(error).__name__
            LOGGER.warning("Errore SQLite durante il polling: %s", storage_failure)

        with self._lock:
            self._state["psn"].update({
                "status": "available",
                "last_attempt_at": attempted_at,
                "last_success_at": observed_at,
                "error": None,
            })
            self._state["storage"] = {
                "status": "unavailable" if storage_failure else "available",
                "error": "Errore durante il salvataggio delle sessioni." if storage_failure else None,
            }
            self._state["activity"] = {
                "status": result.status,
                "game": game if result.status in ("playing", "metadata_incomplete") else None,
                "session_id": session_id,
                "session_started_at": session_started_at,
            }
            # PSN presence does not establish whether the console is powered on or asleep.
            self._state["console"] = {"status": "unknown"}
            return self.snapshot()

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "psn": dict(self._state["psn"]),
                "console": dict(self._state["console"]),
                "activity": dict(self._state["activity"]),
                "storage": dict(self._state["storage"]),
                "poll_interval_seconds": self._state["poll_interval_seconds"],
            }

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="psn-poller", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            self.poll_once()
            self._stop.wait(self.interval_seconds)

    def stop(self) -> None:
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=self.interval_seconds + 5)
