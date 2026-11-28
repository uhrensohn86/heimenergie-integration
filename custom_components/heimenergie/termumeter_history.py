"""Verified meter readings keyed by the original TermuMeter reading ID."""
from datetime import datetime
from decimal import Decimal

from .termumeter_reading import validate


def merge(archive, reading, incoming):
    if not isinstance(incoming, list) or len(incoming) > 64:
        raise ValueError("Ungültige Historie")
    result = dict(archive)
    latest = datetime.fromisoformat(reading["read_at"])
    for item in [*incoming, [reading["read_at"], reading["kwh"], reading["reading_id"]]]:
        if not isinstance(item, list) or len(item) != 3:
            raise ValueError("Ungültiger Historienpunkt")
        when, kwh, rid = item
        point = validate(dict(reading, previous_at=None, delta=None, read_at=when,
                              kwh=kwh, reading_id=rid), None)
        if datetime.fromisoformat(point["read_at"]) > latest:
            raise ValueError("Historienpunkt nach letzter Auslesung")
        key = str(rid)
        pair = [point["read_at"], point["kwh"]]
        if key in result and (datetime.fromisoformat(result[key][0]) != datetime.fromisoformat(pair[0])
                              or Decimal(result[key][1]) != Decimal(pair[1])):
            raise ValueError("Widersprüchliche Auslesung")
        result[key] = pair
    return result
