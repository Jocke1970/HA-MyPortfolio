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

    async def stop(self):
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
    from .providers.revolut_x import Client, load_credentials
    from homeassistant.exceptions import ConfigEntryNotReady
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from homeassistant.helpers.event import async_track_time_interval

    directory = hass.config.path(DOMAIN)
    try:
        ledger = await hass.async_add_executor_job(Ledger, directory)
        options = normalized_options(entry.options)
    except (OSError, RuntimeError, sqlite3.Error, ValueError) as exc:
        raise ConfigEntryNotReady("Local portfolio setup unavailable") from exc

    store = StatusStore(directory)
    prior, storage_ok = await hass.async_add_executor_job(store.read)

    async def client_factory():
        credentials = await hass.async_add_executor_job(load_credentials, directory)
        return Client(async_get_clientsession(hass), credentials)

    revx = RevolutSync(options, prior, store, hass.async_add_executor_job, client_factory,
                       storage_ok=storage_ok)
    runtime = RuntimeData(ledger, revx)
    entry.runtime_data = runtime
    if not hass.data.get(DOMAIN + "_http_registered"):
        hass.http.register_view(PortfolioView())
        hass.data[DOMAIN + "_http_registered"] = True

    if revx.enabled:
        def schedule(_now=None):
            if runtime.task is None or runtime.task.done():
                runtime.task = entry.async_create_background_task(hass, revx.poll(), "my_portfolio_revx_sync")
        runtime.unsubscribe = async_track_time_interval(hass, schedule, timedelta(minutes=options["revx_poll_minutes"]))
        schedule()

    entry.async_on_unload(entry.add_update_listener(_reload_entry))
    return True


async def _reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if entry.runtime_data is not None:
        await entry.runtime_data.stop()
    entry.runtime_data = None
    return True
