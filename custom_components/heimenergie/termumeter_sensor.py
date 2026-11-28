from decimal import Decimal

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .termumeter import DOMAIN


class HouseholdMeter(SensorEntity):
    _attr_name = "TermuMeter Netzbezug"
    _attr_native_unit_of_measurement = "kWh"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_should_poll = False

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = f"{entry.entry_id}_import"

    async def async_added_to_hass(self):
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"{DOMAIN}_{self.entry.entry_id}", self._refresh
        ))
        self._refresh()

    @callback
    def _refresh(self):
        row = self.hass.data[DOMAIN][self.entry.entry_id]["reading"]
        self._attr_native_value = Decimal(row["kwh"]) if row else None
        self._attr_extra_state_attributes = {"termumeter_register": "1.8.0"}
        if row:
            self._attr_extra_state_attributes.update(
                read_at=row["read_at"], previous_at=row["previous_at"],
                interval_kwh=row["delta"], meter_id=row["meter_id"],
                monthly_count=len(self.hass.data[DOMAIN][self.entry.entry_id]["monthly"]),
                history_count=len(self.hass.data[DOMAIN][self.entry.entry_id]["archive"]),
                reading_id=row["reading_id"]
            )
        self.async_write_ha_state()
