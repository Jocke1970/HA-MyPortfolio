"""Private admin-only local API. Mutations never reach external services."""
from datetime import datetime, timezone
import json
import sqlite3
from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from .const import DOMAIN
from .ledger import InvalidJournal
from .providers.market_insights_bridge import snapshot
from .reconciliation import compare_balances


class PortfolioView(HomeAssistantView):
    url = "/api/my_portfolio"
    name = "api:my_portfolio"
    requires_auth = True

    def _runtime(self, request):
        user = request.get("hass_user")
        if user is None or not user.is_admin:
            raise web.HTTPForbidden()
        hass = request.app["hass"]
        entries = [e for e in hass.config_entries.async_entries(DOMAIN)
                   if e.state.value == "loaded" and getattr(e, "runtime_data", None)]
        if len(entries) != 1:
            raise web.HTTPServiceUnavailable()
        return hass, entries[0].runtime_data

    def _response(self, data, status=200):
        return web.json_response(data, status=status, headers={"Cache-Control": "no-store"})

    async def get(self, request):
        hass, runtime = self._runtime(request)
        ledger = runtime.ledger
        try:
            view = request.query.get("view", "overview")
            if view == "revolut_x_status":
                data = runtime.revx.status()
            elif view == "revolut_x_preview":
                data = runtime.revx.preview_snapshot()
                data["reconciliation"] = await hass.async_add_executor_job(
                    compare_balances, ledger, ledger.path.parent, data["balances"], data["status"]["balance_stale"])
            elif view == "history":
                data = await hass.async_add_executor_job(
                    lambda: ledger.history(limit=int(request.query.get("limit", 100)),
                                           offset=int(request.query.get("offset", 0))))
            elif view == "overview":
                data = await hass.async_add_executor_job(ledger.snapshot)
                data["market_quotes"] = snapshot(hass, [a["market_id"] for a in data["assets"] if a["market_id"]], datetime.now(timezone.utc))
            else:
                raise InvalidJournal("Unknown view")
        except (InvalidJournal, ValueError):
            return self._response({"error": "Invalid request"}, 400)
        except (sqlite3.Error, OSError):
            return self._response({"error": "Journal unavailable"}, 503)
        return self._response(data)

    async def post(self, request):
        hass, runtime = self._runtime(request)
        ledger = runtime.ledger
        try:
            if request.content_type != "application/json" or request.content_length is None or request.content_length > 524288:
                raise InvalidJournal("Expected bounded JSON request")
            body = await request.json()
            if not isinstance(body, dict) or set(body) != {"action", "data"}:
                raise InvalidJournal("Expected action and data")
            handlers = {"add_account": ledger.add_account, "add_asset": ledger.add_asset, "append": ledger.append}
            if body["action"] not in handlers:
                raise InvalidJournal("Unknown action")
            result = await hass.async_add_executor_job(handlers[body["action"]], body["data"])
        except InvalidJournal as exc:
            return self._response({"error": str(exc)}, 400)
        except (ValueError, TypeError, json.JSONDecodeError):
            return self._response({"error": "Invalid JSON request"}, 400)
        except (sqlite3.Error, OSError):
            return self._response({"error": "Journal unavailable or write conflict"}, 503)
        return self._response({"result": result})
