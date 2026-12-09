import ast
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import common
from common import Blocked, DEFAULTS, LocalHTTP, NoRedirect, config, origin, scenario
from identity import new_accounts
from results import concurrency, metrics_text, percentiles, queue_totals, reconcile, sanitize_trace, visual
from runner import dropout, verify_dashboard_config

EVENT = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c01"
EVIDENCE = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c02"


class Helpers(unittest.TestCase):
    def test_python_syntax(self):
        for path in common.DIR.rglob("*.py"):
            if not any(part in (".local", ".venv") for part in path.parts):
                ast.parse(path.read_text(), filename=str(path))

    def test_config_and_limits(self):
        settings = config({"reserved": True})
        self.assertEqual(settings["api"], DEFAULTS["api"])
        self.assertEqual(scenario(settings, "LOAD-001")["seconds"], 1800)
        self.assertEqual(scenario(settings, "LOAD-002")["groups"], 3)
        for bad in ({}, {"reserved": 1}, {"reserved": True, "batch_seconds": 4},
                    {"reserved": True, "events_per_batch": 6}, {"reserved": True, "load002_seconds": 1801},
                    {"reserved": True, "prometheus": DEFAULTS["api"]}, {"reserved": True, "override": True}):
            with self.subTest(bad=bad), self.assertRaises(Blocked):
                config(bad)
        with patch("socket.getaddrinfo", return_value=[(None, None, None, None, ("192.0.2.1", 0))]):
            with self.assertRaises(Blocked):
                config({"reserved": True})

    def test_destinations_and_redirects(self):
        url = "http://localhost:8080/api?value=x"
        self.assertEqual(origin(url), "http://localhost:8080")
        for bad in ("http://localhost:80@192.0.2.1:8080", "http://127.0.0.2:8080",
                    "https://localhost:8080", "http://localhost:65536", "http://localhost:8080/#token",
                    "http://localhost:8080/\n"):
            with self.subTest(bad=bad), self.assertRaises(Blocked):
                origin(bad)
        with self.assertRaises(Blocked):
            LocalHTTP(["http://localhost:8080"]).call("http://localhost:9876")
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, None, {},
                                                        "https://example.invalid"))
        cfg = config({"reserved": True})
        vite = Mock()
        vite.call.return_value = (200, {}, b'import.meta.env = {"VITE_DATA_SOURCE":"api"};')
        verify_dashboard_config(cfg, vite)
        vite.call.return_value = (200, {}, b'import.meta.env = {"VITE_DATA_SOURCE":"api","VITE_API_BASE_URL":"https://example.invalid"};')
        with self.assertRaises(Blocked):
            verify_dashboard_config(cfg, vite)

    def test_accounts_and_private_state(self):
        accounts = new_accounts(config({"reserved": True}))["accounts"]
        self.assertEqual(len({row["matricula"] for row in accounts}), 153)
        self.assertEqual(len({row["username"] for row in accounts}), 153)
        self.assertEqual(len([row for row in accounts if row["role"] == "participante"]), 150)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "private.json"
            common.save(file, {"contract": "synthetic"})
            self.assertEqual(common.read_private(file), {"contract": "synthetic"})
            file.chmod(0o644)
            with self.assertRaises(Blocked):
                common.read_private(file)

    def test_reconciliation_separates_acceptance_and_persistence(self):
        clients = [{"session": "fixture-A", "connection": "fixture-C", "participation": "fixture-P"}]
        event = {"id": EVENT, "sequence": 1, "type": "process_started"}
        send = {"kind": "event_send", "index": 0, "sent": 10, "attempt": 1, "rows": [event]}
        ack = {"kind": "event_ack", "ids": [EVENT], "attempt": 1, "status": 202, "accepted": True,
               "received": 15}
        params = {"mode": "LOAD-003", "batch_seconds": 10, "events_per_batch": 1, "seconds": 20}
        logs = [send, ack, send | {"attempt": 2}, ack | {"attempt": 2}]
        result, generated, acks = reconcile(logs, clients, {}, params)
        self.assertEqual(result["accepted_missing"], [EVENT])
        self.assertEqual((result["submissions"], result["retries"], result["duplicate_ack"]), (2, 1, 1))
        stored = {EVENT: {"session": "fixture-A", "connection_id": "fixture-C", "participation_id": "fixture-P",
                          "sequence": 1, "type": event["type"], "origin": "client"}}
        result, _, _ = reconcile(logs, clients, stored, params)
        self.assertEqual(result["persisted"], 1)
        stored[EVENT]["session"] = "fixture-B"
        result, _, _ = reconcile(logs, clients, stored, params)
        self.assertEqual(result["unexpected_or_misassociated"], [EVENT])
        self.assertEqual(visual(generated, acks, {EVENT: 9015})["max"], 9000)
        self.assertEqual(visual(generated, acks, {})["unseen"], [EVENT])
        self.assertEqual(visual(generated, {}, {EVENT: 9015})["from_send"], 1)

    def test_percentiles_queues_and_concurrency(self):
        self.assertEqual(percentiles(range(1, 101)), {"count": 100, "p50": 50, "p95": 95, "p99": 99, "max": 100})
        self.assertEqual(concurrency([{"sent": 100, "acknowledged": 150}, {"sent": 101, "acknowledged": 122}]),
                         {"count": 2, "dispatch_spread_ms": 1, "max_in_flight": 2})
        queue = lambda at, n: {"at": at, "queues": {"events": {"ready": n, "unacked": 0}}}
        result = queue_totals([queue(0, 0), queue(10, 5), queue(20, 3), queue(30, 0)], 15)
        self.assertEqual((result["events"]["peak"], result["events"]["drain_upper_ms"]), (5, 15))

    def test_presence_classifies_observation_uncertainty_without_grace(self):
        class Presence:
            wanted = {0, 1, 2}
            selected = {
                0: {"offline": {"last_seen": "2026-12-08T12:00:00Z", "ended": 1796731214999}},
                1: {"online": {"started": 1796731215001},
                    "offline": {"last_seen": "2026-12-08T12:00:00Z", "ended": 1796731215250}},
                2: {"online": {"started": 1796731214999},
                    "offline": {"last_seen": "2026-12-08T12:00:00Z", "ended": 1796731215250}},
            }

        results = dropout(Presence(), [], [{"host": str(i)} for i in range(3)], {})
        self.assertEqual([row["backend"] for row in results], ["PASS", "FAIL", "BLOCKED"])

    def test_sanitization_strips_unexpected_fields_and_labels(self):
        row = {"kind": "event_send", "index": 0, "attempt": 1, "sent": 5, "access_token": "private",
               "rows": [{"id": EVENT, "sequence": 1, "type": "process_started", "classification": "alert",
                         "hmac": "private", "evidence": EVIDENCE, "sha256": "a" * 64, "email": "private"}]}
        self.assertNotIn("private", json.dumps(sanitize_trace(row)))
        row["rows"][0]["type"] = "private"
        self.assertIsNone(sanitize_trace(row))
        metrics = metrics_text('argos_reports_generated_total{subject="private"} 2\n'
                               'argos_reports_generated_total{subject="fixture"} 4\nsecret_metric 1')
        self.assertEqual(metrics, {"argos_reports_generated_total": 6})


if __name__ == "__main__":
    unittest.main()
