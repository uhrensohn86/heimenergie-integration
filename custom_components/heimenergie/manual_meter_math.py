"""Pure validation for a manually read, non-resetting electricity register."""
from datetime import datetime, timezone
from decimal import Decimal
import re

MAX_ROWS = 10000


def timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError("Ungültiger Ablesezeitpunkt")
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None or dt.utcoffset() is None:
            raise ValueError
        dt = dt.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise ValueError("Ablesezeitpunkt mit Zeitzone erforderlich") from None
    if dt.year < 1900 or dt.microsecond:
        raise ValueError("Ablesezeitpunkt muss sekundengenau ab 1900 sein")
    return dt.isoformat(timespec="seconds")


def amount(value):
    if not isinstance(value, str):
        raise ValueError("Zählerstand als Zahl erforderlich")
    value = value.strip().replace(",", ".")
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,6})?", value):
        raise ValueError("Zählerstand: 0 bis 999999999,999999 kWh; keine Tausendertrennzeichen")
    return format(Decimal(value), "f")


def validate_state(state):
    if not isinstance(state, dict) or type(state.get("revision")) is not int or state["revision"] < 0:
        raise ValueError("Ungültige manuelle Zählerhistorie")
    rows = state.get("rows")
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError("Ungültige manuelle Zählerhistorie")
    previous_at = None
    previous_value = None
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("Ungültiger Historienpunkt")
        at, value = row
        if at != timestamp(at) or (previous_at is not None and at <= previous_at):
            raise ValueError("Doppelte oder unsortierte Ablesungen")
        value = Decimal(amount(value))
        if previous_value is not None and value < previous_value:
            raise ValueError("Zählerstände dürfen zeitlich nicht fallen; Zählerwechsel wird noch nicht unterstützt")
        previous_at, previous_value = at, value
    return state


def change(state, revision, action, *, read_at=None, kwh=None, old_at=None, now=None):
    """Return a new state only after validation; leave the input untouched."""
    validate_state(state)
    if type(revision) is not int or revision != state["revision"]:
        raise ValueError("Historie wurde geändert. Bitte neu laden.")
    if action not in ("add", "edit", "delete"):
        raise ValueError("Unbekannte Aktion")
    rows = {at: value for at, value in state["rows"]}
    if action in ("edit", "delete"):
        old_at = timestamp(old_at)
        if old_at not in rows:
            raise ValueError("Ablesung nicht gefunden")
        del rows[old_at]
    if action != "delete":
        at = timestamp(read_at)
        if datetime.fromisoformat(at) > (now or datetime.now(timezone.utc)):
            raise ValueError("Ablesung darf nicht in der Zukunft liegen")
        if at in rows:
            raise ValueError("Für diesen Zeitpunkt existiert bereits eine Ablesung")
        rows[at] = amount(kwh)
    result = {"revision": revision + 1, "rows": [[at, rows[at]] for at in sorted(rows)]}
    return validate_state(result)
