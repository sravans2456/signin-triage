import io
import json
from pathlib import Path
import unittest

from triage import analyze


def event(minute, outcome, account="demo", source="192.0.2.3"):
    return json.dumps(dict(timestamp=f"2026-11-01T01:{minute:02d}:00-04:00",
                           source=source, account=account, outcome=outcome))


class TriageTests(unittest.TestCase):
    def test_demo_recovers_evidence_order(self):
        with Path(__file__).with_name("demo.jsonl").open(encoding="utf-8") as stream:
            report = analyze(stream)
        self.assertEqual(report["events"], 5)
        self.assertEqual(report["findings"][0]["evidence_lines"], [2, 1, 3, 4])

    def test_window_and_account_separation(self):
        rows = [event(0, "failure"), event(4, "failure"), event(12, "failure"),
                event(13, "failure", "other"), event(14, "success")]
        self.assertEqual(analyze(rows)["findings"], [])

    def test_success_resets_state_and_threshold_is_configurable(self):
        rows = [event(0, "failure"), event(1, "failure"), event(10, "success"), event(11, "success")]
        self.assertEqual(len(analyze(rows, threshold=2)["findings"]), 1)

    def test_malformed_rows_are_counted_without_echoing_input(self):
        self.assertEqual(analyze(io.StringIO("broken\n{}\n"))["rejected_lines"], [1, 2])


if __name__ == "__main__":
    unittest.main()
