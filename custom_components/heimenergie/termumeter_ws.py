from decimal import Decimal

import voluptuous as vol

from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from .termumeter import DOMAIN


@websocket_api.websocket_command({
    vol.Required("type"): "heimenergie/meter_history",
    vol.Required("entity_id"): str,
})
@callback
def meter_history(hass, connection, msg):
    entity_id = msg["entity_id"]
    reg = er.async_get(hass).async_get(entity_id)
    if (not reg or reg.platform != "heimenergie"
            or reg.unique_id != f"{reg.config_entry_id}_import"
            or not connection.user.permissions.check_entity(entity_id, POLICY_READ)):
        connection.send_error(msg["id"], "unauthorized", "Kein Zugriff auf diesen Haushaltszähler")
        return
    data = hass.data.get(DOMAIN, {}).get(reg.config_entry_id, {})
    archive = data.get("archive", {})
    # Lower priority sources come first. Clients keep the direct reading on a tie.
    rows = [[t, v, "monthly"] for t, v, _ in data.get("monthly", {}).values()]
    latest = data.get("reading") or {}
    if latest.get("previous_at") and latest.get("delta") is not None:
        previous = Decimal(latest["kwh"]) - Decimal(latest["delta"])
        if previous >= 0:
            rows.append([latest["previous_at"], str(previous), "interval"])
    rows.extend([*archive[k], "reading"] for k in sorted(archive, key=int))
    connection.send_result(msg["id"], rows)
