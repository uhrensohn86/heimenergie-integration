import sys
from pathlib import Path
import types

pkg = types.ModuleType("test_he")
pkg.__path__ = [str(Path(__file__).resolve().parents[1] / "custom_components" / "heimenergie")]
sys.modules["test_he"] = pkg
from test_he.termumeter_history import merge

latest = dict(reading_id=2, meter_id=3, read_at="2026-11-22T09:25:00+01:00", kwh="6877.547", previous_at=None, delta=None)
first = ["2026-11-03T20:59:00+01:00", "6760.646", 1]
archive = merge({}, latest, [])
result = merge(archive, latest, [first])
assert len(result) == 2 and len(archive) == 1
assert merge(result, latest, [first]) == result
for invalid in [[first[0], "0", 1], ["2027-11-03T20:59:00+01:00", "9999", 9]]:
    try:
        merge(result, latest, [invalid])
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid reading accepted")
print("Archive migration, backfill, duplicates, conflicts passed")
from test_he.termumeter_history import merge_monthly
from test_he.termumeter_reading import validate
months = merge_monthly({}, latest, [first])
assert len(merge_monthly(months, latest, [first])) == 1
assert validate(dict(latest,kwh="6877.5470"), latest)["reading_id"] == 2
