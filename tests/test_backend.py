from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dashboard.config import validate_bind_host
from dashboard.database import SessionDatabase
from dashboard.poller import StatusService
from dashboard.psn import Activity, PSNFailure, PSNProvider


class FakeProvider:
    def __init__(self, *results):
        self.results = list(results)

    def current_activity(self):
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


class BackendTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp.name) / "sessions.sqlite3"

    def tearDown(self):
        self.temp.cleanup()

    def service(self, provider):
        return StatusService(SessionDatabase(self.database_path), provider, 45)

    def test_repeated_polling_does_not_duplicate_session_and_survives_reopen(self):
        game = {"game_id": "CUSA00001_00", "title": "Gioco di prova", "platform": "PS5"}
        service = self.service(FakeProvider(Activity("playing", game)))
        service.poll_once()
        original_session_id = SessionDatabase(self.database_path).current_session()["id"]
        # Recreate both service and database objects as after a process restart.
        restarted_service = StatusService(
            SessionDatabase(self.database_path), FakeProvider(Activity("playing", game))
        )
        restarted_state = restarted_service.poll_once()
        records = SessionDatabase(self.database_path).all_sessions()
        self.assertEqual(len(records), 1)
        self.assertIsNone(records[0]["ended_at"])
        self.assertEqual(records[0]["title"], "Gioco di prova")
        self.assertEqual(SessionDatabase(self.database_path).current_session()["id"], records[0]["id"])
        self.assertEqual(restarted_state["activity"]["session_id"], original_session_id)
        self.assertEqual(restarted_state["activity"]["session_started_at"], records[0]["started_at"])

    def test_game_change_closes_previous_session(self):
        first = {"game_id": "A", "title": "Gioco A", "platform": "PS4"}
        second = {"game_id": "B", "title": "Gioco B", "platform": "PS5"}
        self.service(FakeProvider(Activity("playing", first), Activity("playing", second))).poll_once()
        service = StatusService(SessionDatabase(self.database_path), FakeProvider(Activity("playing", second)))
        service.poll_once()
        records = SessionDatabase(self.database_path).all_sessions()
        self.assertEqual([row["title"] for row in records], ["Gioco A", "Gioco B"])
        self.assertIsNotNone(records[0]["ended_at"])
        self.assertIsNone(records[1]["ended_at"])

    def test_explicit_idle_closes_session_but_console_state_stays_unknown(self):
        game = {"game_id": "A", "title": "Gioco A"}
        service = self.service(FakeProvider(Activity("playing", game), Activity("idle")))
        service.poll_once()
        state = service.poll_once()
        self.assertEqual(state["activity"]["status"], "idle")
        self.assertEqual(state["console"]["status"], "unknown")
        self.assertIsNotNone(SessionDatabase(self.database_path).all_sessions()[0]["ended_at"])

    def test_missing_data_and_failed_auth_do_not_infer_shutdown_or_close_session(self):
        game = {"game_id": "A", "title": "Gioco A"}
        provider = FakeProvider(
            Activity("playing", game),
            PSNFailure("authentication_failed", "NPSSO scaduto o non valido."),
        )
        service = self.service(provider)
        service.poll_once()
        state = service.poll_once()
        self.assertEqual(state["psn"]["status"], "unavailable")
        self.assertEqual(state["activity"]["status"], "unknown")
        self.assertIsNone(state["activity"]["game"])
        self.assertIsNone(state["activity"]["session_started_at"])
        self.assertEqual(state["console"]["status"], "unknown")
        self.assertIsNone(SessionDatabase(self.database_path).all_sessions()[0]["ended_at"])

    def test_metadata_incomplete_does_not_create_or_close_a_session(self):
        game = {"game_id": "A", "title": "Gioco A"}
        service = self.service(FakeProvider(Activity("playing", game), Activity("metadata_incomplete", {"game_id": "B"})))
        service.poll_once()
        state = service.poll_once()
        self.assertEqual(state["activity"]["status"], "metadata_incomplete")
        rows = SessionDatabase(self.database_path).all_sessions()
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["ended_at"])

    def test_psn_adapter_maps_presence_and_missing_credentials(self):
        class FakeClient:
            account_id = "123"

            def get_presences(self, account_ids):
                self.asserted_ids = account_ids
                return {"basicPresences": [{"gameTitleInfoList": [{
                    "npTitleId": "ID", "titleName": "Titolo", "launchPlatform": "PS5"
                }]}]}

        client = FakeClient()
        class FakeLibrary:
            def __init__(self, _token):
                pass

            def me(self):
                return client

        with patch.dict(os.environ, {"NPSSO": "valore-di-test"}), patch.dict(
            "sys.modules", {"psnawp_api": type("Module", (), {"PSNAWP": FakeLibrary})}
        ):
            activity = PSNProvider().current_activity()
        self.assertEqual(activity.status, "playing")
        self.assertEqual(activity.game["title"], "Titolo")
        self.assertEqual(client.asserted_ids, ["123"])

        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(PSNFailure) as raised:
                PSNProvider().current_activity()
        self.assertEqual(raised.exception.code, "credentials_missing")

    def test_psn_adapter_distinguishes_empty_presence_from_missing_activity_field(self):
        responses = [
            {"basicPresences": [{"availability": "unavailable"}]},
            {"basicPresences": [{"gameTitleInfoList": []}]},
        ]

        class FakeClient:
            account_id = "123"

            def get_presences(self, _account_ids):
                return responses.pop(0)

        client = FakeClient()
        class FakeLibrary:
            def __init__(self, _token):
                pass

            def me(self):
                return client

        with patch.dict(os.environ, {"NPSSO": "valore-di-test"}), patch.dict(
            "sys.modules", {"psnawp_api": type("Module", (), {"PSNAWP": FakeLibrary})}
        ):
            provider = PSNProvider()
            self.assertEqual(provider.current_activity().status, "unknown")
            self.assertEqual(provider.current_activity().status, "idle")

    def test_psn_adapter_sanitizes_invalid_or_expired_authentication_error(self):
        class PSNAWPAuthenticationError(Exception):
            pass

        class FakeLibrary:
            def __init__(self, _token):
                raise PSNAWPAuthenticationError("token-like private error text")

        with patch.dict(os.environ, {"NPSSO": "valore-di-test"}), patch.dict(
            "sys.modules", {"psnawp_api": type("Module", (), {"PSNAWP": FakeLibrary})}
        ):
            with self.assertRaises(PSNFailure) as raised:
                PSNProvider().current_activity()
        self.assertEqual(raised.exception.code, "authentication_failed")
        self.assertNotIn("private", raised.exception.public_message)

    def test_network_failure_is_not_reported_as_idle(self):
        class ConnectionError(Exception):
            pass

        class FakeClient:
            account_id = "123"

            def get_presences(self, _account_ids):
                raise ConnectionError("sensitive third-party detail")

        class FakeLibrary:
            def __init__(self, _token):
                pass

            def me(self):
                return FakeClient()

        with patch.dict(os.environ, {"NPSSO": "value"}), patch.dict(
            "sys.modules", {"psnawp_api": type("Module", (), {"PSNAWP": FakeLibrary})}
        ):
            with self.assertRaises(PSNFailure) as raised:
                PSNProvider().current_activity()
        self.assertEqual(raised.exception.code, "network_error")
        self.assertNotIn("sensitive", raised.exception.public_message)

    def test_binding_validation_rejects_public_address(self):
        self.assertEqual(validate_bind_host("127.0.0.1"), "127.0.0.1")
        self.assertEqual(validate_bind_host("192.168.1.10"), "192.168.1.10")
        with self.assertRaises(ValueError):
            validate_bind_host("8.8.8.8")


if __name__ == "__main__":
    unittest.main()
