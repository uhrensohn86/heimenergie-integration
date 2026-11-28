import asyncio
import json

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store

from .termumeter_reading import validate

DOMAIN = "heimenergie_termumeter"


async def async_setup_entry(hass, entry):
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
    state = {"reading": await store.async_load()}
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = state
    lock = asyncio.Lock()

    async def receive(hass, webhook_id, request):
        if request.content_type != "application/json":
            return web.Response(status=415)
        try:
            size = request.content_length
            if size is None or not 0 < size <= 2048:
                return web.Response(status=400)
            data = json.loads(await request.content.readexactly(size))
            async with lock:
                reading = validate(data, state["reading"])
                if reading != state["reading"]:
                    await store.async_save(reading)
                    state["reading"] = reading
                    async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}")
        except (ValueError, TypeError, asyncio.IncompleteReadError) as exc:
            return web.json_response({"error": str(exc)}, status=400)
        return web.json_response({"accepted": reading["reading_id"]})

    key = entry.options["termumeter_key"]
    webhook.async_register(hass, "heimenergie", entry.title, key, receive,
                           local_only=True, allowed_methods=["POST"])
    entry.async_on_unload(lambda: webhook.async_unregister(hass, key))


def unload(hass, entry):
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
