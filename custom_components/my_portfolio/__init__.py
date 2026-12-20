"""Independent HA integration; no MarketInsights modifications."""
import asyncio
from dataclasses import dataclass
from datetime import timedelta
import sqlite3

from .const import DOMAIN


@dataclass
class RuntimeData:
    ledger: object
    revx: object
    task: object = None
    unsubscribe: object = None
    start_poll: object = None

    async def manual_refresh(self):
        if self.start_poll is None or (self.task is not None and not self.task.done()):
            return False
        task = self.start_poll(manual=True)
        return await asyncio.shield(task) if task is not None else False

    async def stop(self):
        self.start_poll = None
        if self.unsubscribe is not None:
            self.unsubscribe()
            self.unsubscribe = None
        if self.task is not None and not self.task.done():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass


async def async_setup_entry(hass, entry):
    from .ledger import Ledger
    from .api import PortfolioView
    from .revolut_sync import RevolutSync, StatusStore, normalized_options
    from .revolut_inbox import Inbox
    from .providers.revolut_x import Client, load_credentials
    from homeassistant.exceptions import ConfigEntryNotReady
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from homeassistant.helpers.event import async_track_time_interval

    directory = hass.config.path(DOMAIN)
    try:
        ledger = await hass.async_add_executor_job(Ledger, directory)
        options = normalized_options(entry.options)
        inbox = await hass.async_add_executor_job(Inbox, directory)
        cached = await hass.async_add_executor_job(inbox.load)
    except (OSError, RuntimeError, sqlite3.Error, ValueError) as exc:
        raise ConfigEntryNotReady("Local portfolio setup unavailable") from exc

    store = StatusStore(directory)
    prior, storage_ok = await hass.async_add_executor_job(store.read)

    async def client_factory():
        credentials = await hass.async_add_executor_job(load_credentials, directory)
        return Client(async_get_clientsession(hass), credentials)

    revx = RevolutSync(options, prior, store, hass.async_add_executor_job, client_factory,
                       storage_ok=storage_ok, inbox=inbox, cached=cached)
    runtime = RuntimeData(ledger, revx)
    entry.runtime_data = runtime
    if not hass.data.get(DOMAIN + "_http_registered"):
        hass.http.register_view(PortfolioView())
        hass.data[DOMAIN + "_http_registered"] = True

    if revx.enabled:
        def schedule(_now=None, *, manual=False):
            if runtime.task is None or runtime.task.done():
                runtime.task = entry.async_create_background_task(hass, revx.poll(manual=manual), "my_portfolio_revx_sync")
                return runtime.task
            return None
        runtime.start_poll = schedule
        runtime.unsubscribe = async_track_time_interval(hass, schedule, timedelta(minutes=1))
        schedule()

    await hass.config_entries.async_forward_entry_setups(entry, ["button"])
    entry.async_on_unload(entry.add_update_listener(_reload_entry))
    return True


async def _reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, ["button"]):
        return False
    if entry.runtime_data is not None:
        await entry.runtime_data.stop()
    entry.runtime_data = None
    return True
