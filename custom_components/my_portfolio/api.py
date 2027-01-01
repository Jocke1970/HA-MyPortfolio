"""Private admin-only local API. Mutations never reach external services."""
from datetime import datetime, timezone
import json
import sqlite3
from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from .const import DOMAIN
from .pricing import configure, enrich
from .ledger import InvalidJournal
from .providers.market_insights_bridge import snapshot
from .reconciliation import compare_balances
from .revolut_inbox import fee_diagnostics
from .dashboard import build_dashboard, market_states
from .revx_import import preview as revx_import_preview
from .revx_csv import preview as revx_csv_preview
from .revx_csv import import_purchase as revx_csv_order
from .historical_fx import mi_path
from .revolut_csv import preview as csv_preview
from .yahoo_export import preview as yahoo_preview, csv_text as yahoo_csv
from .nordnet_csv import preview as nordnet_preview
from .legacy_compare import compare as legacy_compare
from .legacy_simulation import simulate as legacy_simulate


def transaction_page(journal,offset,filter_kind):
    from decimal import Decimal, localcontext
    if filter_kind not in ("all","equity","fund","crypto","deposit","withdrawal"):
        raise InvalidJournal("Invalid transaction filter")
    accounts={a["id"]:a["name"] for a in journal["accounts"]}
    assets={a["id"]:a for a in journal["assets"]}
    events=[]
    for e in reversed(journal["events"]):
        kinds={assets[p["asset"]]["kind"] for p in e["postings"]}
        if filter_kind!="all" and filter_kind not in kinds and filter_kind!=e["kind"]:
            continue
        events.append(e)
    offset=min(offset,max(0,((len(events)-1)//50)*50))
    rows=[]
    for e in events[offset:offset+50]:
        postings=[{"account":accounts[p["account"]],"asset":assets[p["asset"]]["symbol"],
                   "kind":assets[p["asset"]]["kind"],"amount":p["amount"],"role":p["role"]} for p in e["postings"]]
        net=[]
        if e["kind"]=="buy":
            for p in e["postings"]:
                a=assets[p["asset"]]
                if a["kind"]!="cash" and p["role"]=="principal" and Decimal(p["amount"])>0:
                    with localcontext() as ctx:
                        ctx.prec=80
                        amount=sum((Decimal(x["amount"]) for x in e["postings"] if x["asset"]==p["asset"] and x["account"]==p["account"]),Decimal(0))
                    net.append({"asset":a["symbol"],"amount":str(amount)})
        rows.append({"at":e["at"],"kind":e["kind"],"source":e["source"],"postings":postings,"net_received":net})
    return {"count":len(events),"offset":offset,"filter":filter_kind,"rows":rows}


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
            elif view in ("dashboard", "dashboard_status"):
                count = await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                inbox = await hass.async_add_executor_job(runtime.revx.inbox.summary,count)
                now=datetime.now(timezone.utc)
                evidence=await hass.async_add_executor_job(runtime.historical_fx.collect,count,mi_path(hass),now)
                states = market_states(hass)
                from .dashboard import preferred_quotes
                preferred = await preferred_quotes(hass,now,count)
                data = build_dashboard(runtime.revx.balances, runtime.revx.status(), states,
                                       now, inbox, count["event_count"], count,evidence,preferred)
                await enrich(hass, runtime.valuations, data, states, now)
                data["frontend_status"] = runtime.frontend_status
                if view == "dashboard_status":
                    from collections import Counter
                    data = {"schema": data["schema"], "scope": data["scope"],
                            "frontend_status": runtime.frontend_status, "balances_available": data["balances_available"],
                            "balances_stale": data["balances_stale"], "holding_count":len(data["holdings"]),
                            "quote_status_counts":dict(Counter(r["quote_status"] for r in data["holdings"])),
                            "priced_counts":{c:t["priced_count"] for c,t in data["totals"].items()},
                            "valuation_complete":{c:t["complete"] for c,t in data["totals"].items()},
                            "performance_available":False, "journal_event_count":data["journal_event_count"],
                            "last_poll_timer":runtime.last_poll_timer,
                            "last_valuation_timer":runtime.last_valuation_timer,
                            "historical_fx_status":data["historical_fx_status"],
                            "performance_coverage":{c:{k:v for k,v in p.items() if k in ("basis_count","security_count","net_flow_count","flow_count","cash_flow_complete","scope_complete","market_fx")} for c,p in data["performance_summary"].items()}}
            elif view == "valuation_history":
                journal = await hass.async_add_executor_job(ledger.snapshot)
                scope = "combined" if any(a["id"].startswith(("pp:","nordnet:")) or a["id"]=="revstock:book" for a in journal["accounts"]) else "revolut_x"
                data = await hass.async_add_executor_job(runtime.valuations.history,
                    request.query.get("period","7D"), request.query.get("currency","SEK"), datetime.now(timezone.utc), scope, request.query.get("group","all"))
            elif view == "revolut_x_preview":
                data = runtime.revx.preview_snapshot()
                data["reconciliation"] = await hass.async_add_executor_job(
                    compare_balances, ledger, ledger.path.parent, data["balances"], data["status"]["balance_stale"])
            elif view == "revolut_x_inbox":
                data = await hass.async_add_executor_job(runtime.revx.inbox.summary)
            elif view == "revolut_x_inbox_evidence":
                data = await hass.async_add_executor_job(lambda: runtime.revx.inbox.page(
                    limit=int(request.query.get("limit", 100)), offset=int(request.query.get("offset", 0))))
            elif view == "revolut_x_fee_diagnostics":
                data = fee_diagnostics(runtime.revx.balances, runtime.revx.preview)
                status = runtime.revx.status()
                data.update({k: status.get(k) for k in ("balance_stale", "history_stale", "last_balance_success", "last_history_success")})
            elif view == "journal_transactions":
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                offset=int(request.query.get("offset",0))
                if not 0<=offset<=1000000:
                    raise InvalidJournal("Invalid offset")
                data=transaction_page(journal,offset,request.query.get("filter","all"))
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
            if request.content_type != "application/json" or request.content_length is None or request.content_length > 9*1024*1024:
                raise InvalidJournal("Expected bounded JSON request")
            body = await request.json()
            if not isinstance(body, dict) or set(body) != {"action", "data"}:
                raise InvalidJournal("Expected action and data")
            if request.content_length > 524288:
                raise InvalidJournal("Expected bounded JSON request")
            if body["action"] == "revx_csv_preview":
                d = body["data"]
                if not isinstance(d, dict) or set(d) != {"files", "timezone"}:
                    raise InvalidJournal("Invalid Revolut X statement request")
                result = await hass.async_add_executor_job(revx_csv_preview, d["files"], d["timezone"])
                return self._response(result)
            if body["action"] in ("revx_csv_order_preview", "revx_csv_order_commit"):
                d = body["data"]
                commit = body["action"].endswith("_commit")
                expected = {"files", "timezone", "total"} | ({"preview_token", "reviewed"} if commit else set())
                if not isinstance(d, dict) or set(d) != expected or (commit and (d.get("reviewed") is not True or not isinstance(d.get("preview_token"), str))):
                    raise InvalidJournal("Invalid Revolut X purchase review")
                result = await hass.async_add_executor_job(revx_csv_order, ledger, d["files"], d["timezone"], runtime.revx.balances, runtime.revx.status(), d["total"], d.get("preview_token"), d.get("reviewed", False))
                return self._response(result)
            if body["action"] == "legacy_compare":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"files","broker","timezone"}:
                    raise InvalidJournal("Invalid comparison")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                fx_path=getattr(getattr(runtime,"historical_fx",None),"path",None)
                result=await hass.async_add_executor_job(legacy_compare,d["files"],d["broker"],d["timezone"],journal,fx_path)
                return self._response(result)
            if body["action"] == "legacy_simulate":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"files","timezone"}:
                    raise InvalidJournal("Invalid simulation")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                fx_path=getattr(getattr(runtime,"historical_fx",None),"path",None)
                result=await hass.async_add_executor_job(legacy_simulate,d["files"],d["timezone"],journal,fx_path,datetime.now(timezone.utc))
                return self._response(result)
            if body["action"]=="yahoo_preview":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"mappings"}:
                    raise InvalidJournal("Invalid Yahoo export request")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                evidence=await hass.async_add_executor_job(runtime.historical_fx.collect,journal,mi_path(hass),datetime.now(timezone.utc))
                result=await hass.async_add_executor_job(yahoo_preview,journal,d["mappings"],runtime.revx.balances,runtime.revx.status(),evidence)
                result["csv"]=yahoo_csv(result) if result["complete"] else None
                return self._response(result)
            if body["action"]=="set_price_rule":
                now = datetime.now(timezone.utc)
                journal = await hass.async_add_executor_job(ledger.snapshot)
                states = market_states(hass)
                data = build_dashboard(runtime.revx.balances,runtime.revx.status(),states,now,{},journal["event_count"],journal)
                await enrich(hass, runtime.valuations, data, states, now)
                return self._response(await configure(hass,runtime,body["data"],data,now))
            if body["action"] in ("revolut_csv_preview","revolut_csv_commit","nordnet_csv_preview","nordnet_csv_commit"):
                d=body["data"]; commit=body["action"].endswith("_commit")
                expected={"files","timezone","mappings"} | ({"preview_token","reviewed"} if commit else set())
                if not isinstance(d,dict) or set(d)!=expected or (commit and (d["reviewed"] is not True or not isinstance(d["preview_token"],str))):
                    raise InvalidJournal("Explicit CSV review required")
                available={}
                for _,s in market_states(hass):
                    a=s.attributes; mid=a.get("instrument_id"); ticker=a.get("symbol")
                    if isinstance(mid,str) and mid.startswith("equity:") and isinstance(ticker,str) and a.get("unit_of_measurement")=="USD":
                        available.setdefault(ticker,set()).add(mid)
                # Optional MI interface contains only reviewed instrument identities.
                try:
                    from custom_components.market_insights.myportfolio_sources_api import async_reviewed_equity_sources
                    for item in await async_reviewed_equity_sources(hass):
                        mid,ticker=item.get("instrument_id"),item.get("symbol")
                        if isinstance(mid,str) and mid.startswith("equity:") and isinstance(ticker,str):
                            available.setdefault(ticker,set()).add(mid)
                except (ImportError,AttributeError,OSError,ValueError,TypeError,KeyError):
                    pass
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                if body["action"].startswith("nordnet_csv_"):
                    result=await hass.async_add_executor_job(nordnet_preview,ledger,d["files"],d["mappings"],available,journal,d.get("preview_token"),d.get("reviewed",False),runtime.historical_fx)
                    return self._response(result)
                result=await hass.async_add_executor_job(csv_preview,ledger,d["files"],d["timezone"],d["mappings"],available,journal,d.get("preview_token"),d.get("reviewed",False),runtime.historical_fx)
                return self._response(result)
            if body["action"] == "confirm_historical_reference":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"at","rate","observed_at","reference","reviewed"} or d["reviewed"] is not True:
                    raise InvalidJournal("Explicit review required")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                result=await hass.async_add_executor_job(runtime.historical_fx.confirm_reference,journal,d["at"],d["rate"],d["observed_at"],d["reference"],datetime.now(timezone.utc))
                return self._response(result)
            if body["action"] == "confirm_external_flow":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"key","sek_amount","reference","reviewed"} or d["reviewed"] is not True:
                    raise InvalidJournal("Explicit review required")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                result=await hass.async_add_executor_job(runtime.historical_fx.confirm_flow,journal,d["key"],d["sek_amount"],d["reference"])
                return self._response(result)
            if body["action"] == "confirm_trade_fee":
                d=body["data"]
                if not isinstance(d,dict) or set(d)!={"key","amount","reviewed"} or d["reviewed"] is not True:
                    raise InvalidJournal("Explicit fee confirmation required")
                journal=await hass.async_add_executor_job(lambda: ledger.snapshot(include_events=True))
                result=await hass.async_add_executor_job(runtime.historical_fx.confirm_trade_fee,journal,d["key"],d["amount"])
                return self._response(result)
            if body["action"] in ("revx_import_preview","revx_import_commit"):
                d=body["data"]
                commit=body["action"]=="revx_import_commit"
                if not isinstance(d,dict) or set(d)!=({"preview_token","reviewed"} if commit else set()) or (commit and (not isinstance(d["preview_token"],str) or d["reviewed"] is not True)):
                    raise InvalidJournal("Explicit review required")
                # Read UI snapshot in event loop; no write to broker.
                balances, history, status = runtime.revx.balances, runtime.revx.preview, runtime.revx.status()
                inbox=await hass.async_add_executor_job(runtime.revx.inbox.booking_summary)
                result=await hass.async_add_executor_job(revx_import_preview,ledger,balances,history,status,inbox,d.get("preview_token"),d.get("reviewed",False))
                return self._response(result)
            if body["action"] == "revx_refresh_balance":
                if body["data"] != {}:
                    raise InvalidJournal("Expected empty refresh data")
                started = await runtime.manual_refresh()
                return self._response({"started": started, "status": runtime.revx.status()}, 200 if started else 409)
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
