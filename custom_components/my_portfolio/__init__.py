"""Independent HA integration; no MarketInsights modifications."""
import sqlite3
from .const import DOMAIN


async def async_setup_entry(hass, entry):
    from .ledger import Ledger
    from .api import PortfolioView
    from homeassistant.exceptions import ConfigEntryNotReady

    try:
        entry.runtime_data = await hass.async_add_executor_job(Ledger, hass.config.path(DOMAIN))
    except (OSError, RuntimeError, sqlite3.Error) as exc:
        raise ConfigEntryNotReady("Local portfolio journal unavailable") from exc
    if not hass.data.get(DOMAIN + "_http_registered"):
        hass.http.register_view(PortfolioView())
        hass.data[DOMAIN + "_http_registered"] = True
    return True


async def async_unload_entry(hass, entry):
    entry.runtime_data = None
    return True
