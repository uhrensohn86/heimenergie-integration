"""HeimEnergie backend integration. Never modifies user YAML or creates core helpers."""
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry

from .const import DOMAIN
from .coordinator import HeimCoordinator


async def async_setup(hass, config):
    from homeassistant.components import websocket_api
    from .termumeter_ws import meter_history
    websocket_api.async_register_command(hass, meter_history)
    from .manual_meter import history, mutate
    websocket_api.async_register_command(hass, history)
    websocket_api.async_register_command(hass, mutate)
    from .tariff_history import history as tariff_history, mutate as tariff_change
    websocket_api.async_register_command(hass, tariff_history)
    websocket_api.async_register_command(hass, tariff_change)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = HeimCoordinator(hass, entry)
    await coordinator.async_start()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    if entry.options.get("termumeter_key"):
        from . import termumeter
        await termumeter.async_setup_entry(hass, entry)
    else:
        from . import manual_meter
        await manual_meter.setup(hass, entry)
    from . import tariff_history
    await tariff_history.setup(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    entry.async_on_unload(entry.add_update_listener(_async_options_update))
    return True


async def _async_options_update(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR]):
        coordinator = hass.data[DOMAIN].pop(entry.entry_id)
        from . import termumeter
        termumeter.unload(hass, entry)
        from . import manual_meter
        manual_meter.unload(hass, entry)
        from . import tariff_history
        tariff_history.unload(hass, entry)
        await coordinator.async_close()
        return True
    return False


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove private meter checkpoints only on actual deletion, not on reload.

    Home Assistant owns the entity and device registry cleanup. Never remove
    preexisting user's sensor or utility-meter data.
    """
    from homeassistant.helpers.storage import Store

    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
    await Store(hass, 1, f"heimenergie_termumeter.{entry.entry_id}").async_remove()
    from . import manual_meter
    await manual_meter.remove(hass, entry)
    from . import tariff_history
    await tariff_history.remove(hass, entry)
