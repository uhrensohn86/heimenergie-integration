"""Local, entry-scoped tariff schedule for dashboard calculations."""
import asyncio
import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from .tariff_math import validate_state, mutate_state

DOMAIN = 'heimenergie_tariff_history'


def storage(hass, entry):
    return Store(hass, 1, f'{DOMAIN}.{entry.entry_id}')


async def setup(hass, entry):
    store = storage(hass, entry)
    data = await store.async_load()
    state = validate_state(data if data is not None else {'revision': 0, 'rows': []})
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {'store': store, 'state': state, 'lock': asyncio.Lock()}


def unload(hass, entry):
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)


async def remove(hass, entry):
    await storage(hass, entry).async_remove()


def authorized(hass, connection, entity_id):
    reg = er.async_get(hass).async_get(entity_id)
    if (not reg or reg.platform != 'heimenergie' or
            reg.unique_id != f'heimenergie_{reg.config_entry_id}_catalog' or
            not connection.user.permissions.check_entity(entity_id, POLICY_READ)):
        return None
    return hass.data.get(DOMAIN, {}).get(reg.config_entry_id)


@websocket_api.websocket_command({vol.Required('type'): 'heimenergie/tariff_history', vol.Required('entity_id'): str})
@callback
def history(hass, connection, msg):
    record = authorized(hass, connection, msg['entity_id'])
    if record is None:
        connection.send_error(msg['id'], 'unauthorized', 'Tarifhistorie nicht verfügbar')
        return
    connection.send_result(msg['id'], record['state'])


@websocket_api.websocket_command({
    vol.Required('type'): 'heimenergie/tariff_change', vol.Required('entity_id'): str,
    vol.Required('revision'): int, vol.Required('action'): vol.In(('add', 'edit', 'delete')),
    vol.Optional('date'): str, vol.Optional('price'): str, vol.Optional('base'): str,
    vol.Optional('old_date'): str,
})
@websocket_api.async_response
async def mutate(hass, connection, msg):
    record = authorized(hass, connection, msg['entity_id'])
    if record is None or not connection.user.is_admin:
        connection.send_error(msg['id'], 'unauthorized', 'Nur Administratoren dürfen Tarife ändern')
        return
    async with record['lock']:
        try:
            result = mutate_state(record['state'], msg['revision'], msg['action'], date_value=msg.get('date'),
                                  price=msg.get('price'), base=msg.get('base'), old_date=msg.get('old_date'))
        except ValueError as exc:
            connection.send_error(msg['id'], 'invalid_format', str(exc))
            return
        try:
            await record['store'].async_save(result)
        except Exception:
            connection.send_error(msg['id'], 'unknown_error', 'Tarif konnte nicht gespeichert werden')
            return
        record['state'] = result
    connection.send_result(msg['id'], result)
