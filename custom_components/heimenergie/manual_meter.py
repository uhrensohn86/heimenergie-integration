"""Private storage and authenticated API for manual household readings."""
import asyncio
from decimal import Decimal

import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.storage import Store

from .manual_meter_math import change, validate_state

DOMAIN = "heimenergie_manual_meter"


def storage(hass, entry):
    return Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")


async def setup(hass, entry):
    store = storage(hass, entry)
    saved = await store.async_load()
    state = validate_state(saved if saved is not None else {"revision": 0, "rows": []})
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "store": store, "state": state, "lock": asyncio.Lock(),
    }


def unload(hass, entry):
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)


async def remove(hass, entry):
    await storage(hass, entry).async_remove()


class ManualHouseholdMeter(SensorEntity):
    _attr_name = "HeimEnergie Haushaltszähler (manuell)"
    _attr_native_unit_of_measurement = "kWh"
    _attr_device_class = SensorDeviceClass.ENERGY
    # No total_increasing: retroactive edits are not physical meter resets.
    # The private reading archive is authoritative for historic balances.
    _attr_should_poll = False

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = f"{entry.entry_id}_manual_import"

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}", self._refresh))
        self._refresh()

    @callback
    def _refresh(self):
        state = self.hass.data[DOMAIN][self.entry.entry_id]["state"]
        rows = state["rows"]
        latest = rows[-1] if rows else None
        previous = rows[-2] if len(rows) > 1 else None
        self._attr_native_value = Decimal(latest[1]) if latest else None
        self._attr_extra_state_attributes = {
            "heimenergie_manual_meter": True,
            "manual_revision": state["revision"],
            "history_count": len(rows),
            "read_at": latest[0] if latest else None,
            "previous_at": previous[0] if previous else None,
            "interval_kwh": str(Decimal(latest[1])-Decimal(previous[1])) if previous else None,
        }
        self.async_write_ha_state()


def authorized(hass, connection, entity_id):
    reg = er.async_get(hass).async_get(entity_id)
    if (not reg or reg.platform != "heimenergie"
            or reg.unique_id != f"{reg.config_entry_id}_manual_import"
            or not connection.user.permissions.check_entity(entity_id, POLICY_READ)):
        return None, None
    return reg, hass.data.get(DOMAIN, {}).get(reg.config_entry_id)


@websocket_api.websocket_command({
    vol.Required("type"): "heimenergie/manual_meter_history",
    vol.Required("entity_id"): str,
})
@callback
def history(hass, connection, msg):
    _, record = authorized(hass, connection, msg["entity_id"])
    if record is None:
        connection.send_error(msg["id"], "unauthorized", "Kein Zugriff auf den manuellen Haushaltszähler")
        return
    connection.send_result(msg["id"], [[at, value, "manual"] for at, value in record["state"]["rows"]])


@websocket_api.websocket_command({
    vol.Required("type"): "heimenergie/manual_meter_change",
    vol.Required("entity_id"): str,
    vol.Required("revision"): int,
    vol.Required("action"): vol.In(("add", "edit", "delete")),
    vol.Optional("read_at"): str,
    vol.Optional("kwh"): str,
    vol.Optional("old_at"): str,
})
@websocket_api.async_response
async def mutate(hass, connection, msg):
    if not connection.user.is_admin:
        connection.send_error(msg["id"], "unauthorized", "Nur Administratoren dürfen Zählerstände ändern")
        return
    reg, record = authorized(hass, connection, msg["entity_id"])
    if record is None:
        connection.send_error(msg["id"], "unauthorized", "Manueller Haushaltszähler nicht verfügbar")
        return
    async with record["lock"]:
        try:
            result = change(record["state"], msg["revision"], msg["action"],
                            read_at=msg.get("read_at"), kwh=msg.get("kwh"), old_at=msg.get("old_at"))
        except ValueError as exc:
            connection.send_error(msg["id"], "invalid_format", str(exc))
            return
        # Persist first. Failed writes must never change the displayed history.
        try:
            await record["store"].async_save(result)
        except Exception:
            connection.send_error(msg["id"], "unknown_error", "Historie konnte nicht gespeichert werden")
            return
        record["state"] = result
        async_dispatcher_send(hass, f"{DOMAIN}_{reg.config_entry_id}")
    connection.send_result(msg["id"], {"revision": result["revision"]})
