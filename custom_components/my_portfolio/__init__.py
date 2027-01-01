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
    valuations: object = None
    valuation_unsubscribe: object = None
    valuation_task: object = None
    frontend_status: str = "manual_required"
    last_poll_timer: str | None = None
    last_valuation_timer: str | None = None
    historical_fx: object = None

    async def manual_refresh(self):
        if self.start_poll is None or (self.task is not None and not self.task.done()):
            return False
        task = self.start_poll(manual=True)
        return await asyncio.shield(task) if task is not None else False

    async def stop(self):
        self.start_poll = None
        if self.valuation_unsubscribe is not None:
            self.valuation_unsubscribe()
            self.valuation_unsubscribe = None
        if self.valuation_task is not None and not self.valuation_task.done():
            self.valuation_task.cancel()
            try:
                await self.valuation_task
            except asyncio.CancelledError:
                pass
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
    from .pricing import enrich
    from .revolut_sync import RevolutSync, StatusStore, normalized_options
    from .revolut_inbox import Inbox
    from .dashboard import Valuations, build_dashboard, market_states
    from .frontend import async_register_frontend
    from .historical_fx import HistoricalFX, mi_path
    from datetime import datetime, timezone
    import logging
    from .providers.revolut_x import Client, load_credentials
    from homeassistant.core import callback
    from homeassistant.exceptions import ConfigEntryNotReady
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from homeassistant.helpers.event import async_track_time_interval

    directory = hass.config.path(DOMAIN)
    try:
        ledger = await hass.async_add_executor_job(Ledger, directory)
        options = normalized_options(entry.options)
        inbox = await hass.async_add_executor_job(Inbox, directory)
        cached = await hass.async_add_executor_job(inbox.load)
        valuations = await hass.async_add_executor_job(Valuations, directory)
        historical_fx = await hass.async_add_executor_job(HistoricalFX, directory)
    except (OSError, RuntimeError, sqlite3.Error, ValueError) as exc:
        raise ConfigEntryNotReady("Local portfolio setup unavailable") from exc

    store = StatusStore(directory)
    prior, storage_ok = await hass.async_add_executor_job(store.read)

    async def client_factory():
        credentials = await hass.async_add_executor_job(load_credentials, directory)
        return Client(async_get_clientsession(hass), credentials)

    revx = RevolutSync(options, prior, store, hass.async_add_executor_job, client_factory,
                       storage_ok=storage_ok, inbox=inbox, cached=cached)
    runtime = RuntimeData(ledger, revx, valuations=valuations, historical_fx=historical_fx)
    entry.runtime_data = runtime
    if not hass.data.get(DOMAIN + "_http_registered"):
        hass.http.register_view(PortfolioView())
        hass.data[DOMAIN + "_http_registered"] = True

    if revx.enabled:
        @callback
        def schedule(_now=None, *, manual=False):
            if _now is not None:
                runtime.last_poll_timer = _now.isoformat()
            if runtime.task is None or runtime.task.done():
                runtime.task = entry.async_create_background_task(hass, revx.poll(manual=manual), "my_portfolio_revx_sync")
                return runtime.task
            return None
        runtime.start_poll = schedule
        runtime.unsubscribe = async_track_time_interval(hass, schedule, timedelta(minutes=1))
        schedule()

    runtime.frontend_status = await async_register_frontend(hass)

    async def record_valuation():
        try:
            now = datetime.now(timezone.utc)
            journal = await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
            states = market_states(hass)
            from .dashboard import preferred_quotes
            preferred = await preferred_quotes(hass,now,journal)
            evidence = await hass.async_add_executor_job(historical_fx.collect,journal,mi_path(hass),now)
            inbox_summary = await hass.async_add_executor_job(inbox.summary,journal)
            data = build_dashboard(revx.balances, revx.status(), states, now, inbox_summary, journal["event_count"], journal,
                                   evidence=evidence,preferred=preferred)
            await enrich(hass, valuations, data, states, now)
            await hass.async_add_executor_job(valuations.record, data)
        except (OSError, sqlite3.Error, ValueError, ArithmeticError):
            logging.getLogger(__name__).warning("My Portfolio valuation observation unavailable")

    @callback
    def schedule_valuation(_now=None):
        if _now is not None:
            runtime.last_valuation_timer = _now.isoformat()
        if runtime.valuation_task is None or runtime.valuation_task.done():
            runtime.valuation_task = entry.async_create_background_task(hass, record_valuation(), "my_portfolio_valuation")
    runtime.valuation_unsubscribe = async_track_time_interval(hass, schedule_valuation, timedelta(minutes=15))
    schedule_valuation()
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
