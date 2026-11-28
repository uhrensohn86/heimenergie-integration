import asyncio
import json

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store

from .termumeter_reading import validate
from .termumeter_history import merge, merge_monthly

DOMAIN = "heimenergie_termumeter"


async def async_setup_entry(hass, entry):
    store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
    saved = await store.async_load() or {}
    reading = saved.get("reading") if "archive" in saved else saved or None
    archive = saved.get("archive", {})
    if reading:
        archive = merge(archive, reading, [])
    state = {"reading": reading, "archive": archive, "monthly": saved.get("monthly", {})}
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = state
    lock = asyncio.Lock()

    async def receive(hass, webhook_id, request):
        if request.content_type != "application/json":
            return web.Response(status=415)
        try:
            size = request.content_length
            if size is None or not 0 < size <= 16384:
                return web.Response(status=400)
            data = json.loads(await request.content.readexactly(size))
            async with lock:
                reading = validate(data, state["reading"])
                archive = merge(state["archive"], reading, data.get("history", []))
                monthly = merge_monthly(state["monthly"], reading, data.get("monthly", []))
                if monthly != state["monthly"] or reading != state["reading"] or archive != state["archive"]:
                    saved = {"reading": reading, "archive": archive, "monthly": monthly}
                    await store.async_save(saved)
                    state.update(saved)
                    async_dispatcher_send(hass, f"{DOMAIN}_{entry.entry_id}")
        except (ValueError, TypeError, asyncio.IncompleteReadError) as exc:
            return web.json_response({"error": str(exc)}, status=400)
        return web.json_response({"accepted": reading["reading_id"], "history_count": len(data.get("history", [])),
                                  "monthly_count": len(data.get("monthly", []))})

    key = entry.options["termumeter_key"]
    webhook.async_register(hass, "heimenergie", entry.title, key, receive,
                           local_only=True, allowed_methods=["POST"])
    entry.async_on_unload(lambda: webhook.async_unregister(hass, key))


def unload(hass, entry):
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
