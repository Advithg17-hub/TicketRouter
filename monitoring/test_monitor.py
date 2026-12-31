"""Regression tests for the scheduled monitoring job (no network calls)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

from src import monitor


class MonitoringTests(unittest.TestCase):
    def run_with_response(self, response):
        with tempfile.TemporaryDirectory() as reports:
            with (
                patch.object(monitor, "API_URL", "https://example.test/api/tickets"),
                patch.object(monitor, "REPORT_DIR", reports),
                patch.object(monitor.requests, "get", return_value=response),
            ):
                result = monitor.run_monitoring()
            output = list(Path(reports).glob("monitoring_status_*.json"))
            self.assertEqual(len(output), 1)
            self.assertEqual(json.loads(output[0].read_text()), result)
            html = list(Path(reports).glob("drift_report_*.html"))
            return result, len(html)

    def test_empty_list_reports_no_data(self):
        response = Mock()
        response.json.return_value = {"tickets": [], "count": 0}
        result, html_count = self.run_with_response(response)
        self.assertEqual(result["status"], "NO DATA")
        self.assertEqual(result["current_records"], 0)
        self.assertFalse(result["drift_evaluated"])
        self.assertIsNone(result["drift_share"])
        self.assertEqual(html_count, 0)

    def test_nonempty_list_still_evaluates_drift(self):
        response = Mock()
        response.json.return_value = {"tickets": [
            {"subject": "Payment issue", "description": "Payment failed " * (i + 1),
             "predicted_queue": "Billing and Payments" if i % 2 else "Technical Support"}
            for i in range(20)
        ]}
        result, html_count = self.run_with_response(response)
        self.assertIn(result["status"], ["NORMAL", "DRIFT DETECTED"])
        self.assertTrue(result["drift_evaluated"])
        self.assertEqual(result["current_records"], 20)
        self.assertEqual(len(result["features"]), 3)
        self.assertEqual(html_count, 1)

    def test_invalid_payload_is_not_no_data(self):
        for payload in ({}, {"tickets": None}, {"tickets": {}}, []):
            with self.subTest(payload=payload):
                response = Mock()
                response.json.return_value = payload
                with self.assertRaisesRegex(ValueError, "tickets list"):
                    self.run_with_response(response)

    def test_http_error_is_not_no_data(self):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("503")
        with self.assertRaises(requests.HTTPError):
            self.run_with_response(response)

    def test_invalid_json_is_not_no_data(self):
        response = Mock()
        response.json.side_effect = ValueError("Invalid JSON")
        with self.assertRaises(ValueError):
            self.run_with_response(response)


if __name__ == "__main__":
    unittest.main()
