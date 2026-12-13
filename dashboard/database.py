"""SQLite persistence for gaming sessions."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class SessionDatabase:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS gaming_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id TEXT,
                    title TEXT NOT NULL,
                    platform TEXT,
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    last_seen_at TEXT NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}'
                );
                CREATE UNIQUE INDEX IF NOT EXISTS one_open_gaming_session
                    ON gaming_sessions((1)) WHERE ended_at IS NULL;
                CREATE INDEX IF NOT EXISTS gaming_sessions_started_at
                    ON gaming_sessions(started_at);
                """
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(str(self.path), timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _same_game(existing: sqlite3.Row, activity: dict) -> bool:
        game_id = activity.get("game_id")
        if game_id and existing["game_id"]:
            return game_id == existing["game_id"]
        return existing["title"] == activity.get("title")

    def record_game(self, activity: dict, timestamp: str) -> int:
        """Update the current session or create one; repeated polls do not duplicate it."""
        title = activity.get("title")
        if not title:
            raise ValueError("Una sessione richiede un titolo del gioco.")
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            current = connection.execute(
                "SELECT * FROM gaming_sessions WHERE ended_at IS NULL"
            ).fetchone()
            metadata = json.dumps(activity, ensure_ascii=False, sort_keys=True)
            if current and self._same_game(current, activity):
                connection.execute(
                    """UPDATE gaming_sessions
                       SET game_id=COALESCE(game_id, ?), title=?, platform=COALESCE(?, platform),
                           last_seen_at=?, metadata_json=? WHERE id=?""",
                    (activity.get("game_id"), title, activity.get("platform"),
                     timestamp, metadata, current["id"]),
                )
                return int(current["id"])

            if current:
                connection.execute(
                    "UPDATE gaming_sessions SET ended_at=? WHERE id=?",
                    (timestamp, current["id"]),
                )
            cursor = connection.execute(
                """INSERT INTO gaming_sessions
                   (game_id, title, platform, started_at, last_seen_at, metadata_json)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (activity.get("game_id"), title, activity.get("platform"),
                 timestamp, timestamp, metadata),
            )
            return int(cursor.lastrowid)

    def close_current(self, timestamp: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "UPDATE gaming_sessions SET ended_at=? WHERE ended_at IS NULL",
                (timestamp,),
            )

    def current_session(self) -> dict | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM gaming_sessions WHERE ended_at IS NULL"
            ).fetchone()
        return dict(row) if row else None

    def all_sessions(self) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM gaming_sessions ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]
