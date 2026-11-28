from datetime import datetime
from decimal import Decimal, InvalidOperation


def validate(data, last):
    if not isinstance(data, dict):
        raise ValueError("Ungültiges Datenformat")
    reading = {}
    for k in ("meter_id", "reading_id"):
        if type(data.get(k)) is not int or data[k] <= 0:
            raise ValueError("Ungültige ID")
        reading[k] = data[k]
    for k in ("read_at", "previous_at"):
        raw = data.get(k)
        if raw is None and k == "previous_at":
            reading[k] = None
            continue
        value = datetime.fromisoformat(raw)
        if value.tzinfo is None:
            raise ValueError("Zeitzone fehlt")
        reading[k] = value.isoformat()
    for k in ("kwh", "delta"):
        raw = data.get(k)
        if raw is None and k == "delta":
            reading[k] = None
            continue
        try:
            value = Decimal(str(raw))
        except InvalidOperation as exc:
            raise ValueError("Ungültiger Messwert") from exc
        if not value.is_finite() or value < 0 or value > 10**15:
            raise ValueError("Unplausibler Messwert")
        reading[k] = str(value)
    if (reading["delta"] is None) != (reading["previous_at"] is None):
        raise ValueError("Unvollständiger Zeitraum")
    if reading["previous_at"] and datetime.fromisoformat(reading["previous_at"]) >= datetime.fromisoformat(reading["read_at"]):
        raise ValueError("Ungültiger Zeitraum")
    if last and reading != last:
        if reading["meter_id"] != last["meter_id"]:
            raise ValueError("Anderer Haushaltszähler")
        if reading["reading_id"] == last["reading_id"]:
            if (datetime.fromisoformat(reading["read_at"]) != datetime.fromisoformat(last["read_at"])
                    or Decimal(reading["kwh"]) != Decimal(last["kwh"])):
                raise ValueError("Widersprüchlicher Stand für dieselbe Auslesung")
            return reading
        if reading["reading_id"] < last["reading_id"] or datetime.fromisoformat(reading["read_at"]) < datetime.fromisoformat(last["read_at"]):
            raise ValueError("Veraltete Auslesung")
        if Decimal(reading["kwh"]) < Decimal(last["kwh"]):
            raise ValueError("Zählerstand rückläufig")
    return reading
