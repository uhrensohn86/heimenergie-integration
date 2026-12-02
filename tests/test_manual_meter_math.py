"""No Home Assistant dependencies required."""
import sys
from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy
import unittest

base = Path(__file__).resolve().parents[1] / "custom_components" / "heimenergie"
if not base.exists():
    base = Path(__file__).resolve().parent
sys.path.insert(0, str(base))
from manual_meter_math import change, amount, timestamp, validate_state

NOW = datetime(2026, 12, 2, tzinfo=timezone.utc)
A = "2026-11-01T00:00:00+00:00"
B = "2026-11-15T00:00:00+00:00"
C = "2026-12-01T00:00:00+00:00"

class ManualMeterTest(unittest.TestCase):
    def setUp(self):
        s = {"revision": 0, "rows": []}
        s = change(s, 0, "add", read_at=C, kwh="200,125", now=NOW)
        self.state = change(s, 1, "add", read_at=A, kwh="100", now=NOW)
    def test_insert_edit_delete(self):
        s = change(self.state, 2, "add", read_at=B, kwh="150", now=NOW)
        self.assertEqual([r[1] for r in s["rows"]], ["100", "150", "200.125"])
        s = change(s, 3, "edit", old_at=B, read_at=B, kwh="155", now=NOW)
        self.assertEqual(s["rows"][1][1], "155")
        s = change(s, 4, "delete", old_at=B, now=NOW)
        self.assertEqual(s["rows"], self.state["rows"])
    def test_reject_without_mutating(self):
        snapshot = deepcopy(self.state)
        for kw in [dict(read_at=B,kwh="99"),dict(read_at=B,kwh="201"),dict(read_at=A,kwh="100"),
                   dict(read_at="2027-01-01T00:00:00Z",kwh="300"),dict(read_at=B,kwh="NaN"),
                   dict(read_at="2026-11-15T00:00:00",kwh="150")]:
            with self.assertRaises(ValueError):
                change(self.state, 2, "add", now=NOW, **kw)
        self.assertEqual(self.state,snapshot)
    def test_stale_revision(self):
        with self.assertRaises(ValueError):
            change(self.state, 1, "delete", old_at=A, now=NOW)
    def test_timezone_and_decimal(self):
        self.assertEqual(timestamp("2026-11-01T01:00:00+01:00"), A)
        self.assertEqual(amount("0,000001"), "0.000001")
        for bad in ["1.000,00", "-1", "1e3", "Infinity", "1.0000001", "1000000000"]:
            with self.assertRaises(ValueError): amount(bad)
    def test_saved_state_validation(self):
        self.assertEqual(validate_state(self.state),self.state)
        with self.assertRaises(ValueError): validate_state({"revision": 0, "rows": [[C,"1"],[A,"2"]]})

if __name__ == "__main__": unittest.main()
