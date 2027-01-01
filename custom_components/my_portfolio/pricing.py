"""Local fallback quotes. Never mutate the journal or primary quote fields."""
from contextlib import closing
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sqlite3
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .dashboard import CURRENCIES, decimal_string, fx_observation, number, quote, time_at
from .historical_fx import mi_path
from .ledger import InvalidJournal, decimal_text

MAX_AGE = timedelta(days=7)
SENSOR_AGE = timedelta(hours=2)


def settings(store):
    with closing(store.connect()) as db:
        return {key: json.loads(value) for key,value in db.execute("SELECT id,payload FROM price_rules")}


def save(store, key, rule):
    with closing(store.connect()) as db, db:
        if rule:
            db.execute("INSERT OR REPLACE INTO price_rules VALUES (?,?)", (key,json.dumps(rule)))
        else:
            db.execute("DELETE FROM price_rules WHERE id=?", (key,))


def sensor_quote(state, row, now):
    if state is None:
        return None
    attrs = state.attributes
    unit = attrs.get("unit_of_measurement")
    if (str(attrs.get("symbol","")).upper()!=row["symbol"].upper() or unit not in CURRENCIES
            or attrs.get("currency",unit)!=unit or attrs.get("instrument_id") not in (None,row["instrument_id"])):
        return None
    at = time_at(attrs["observed_at"]) if "observed_at" in attrs else state.last_updated
    price = number(state.state)
    # Fund NAV is published daily, and HA update time is not the NAV date.
    # Retain a fund sensor reading for up to seven days as an estimated value.
    max_age=MAX_AGE if row.get("kind")=="fund" else SENSOR_AGE
    if (not at or at.utcoffset() is None or not timedelta(0)<=now-at<=max_age
            or price is None or not Decimal("1e-18")<=price<Decimal("1e20")):
        return None
    return dict(price=str(price), currency=unit, at=at.isoformat(), source=state.entity_id, kind="sensor")


async def configure(hass, runtime, body, data, now):
    if not isinstance(body,dict) or set(body)!={"key","sensor","price","currency"}:
        raise InvalidJournal("Invalid price settings")
    row = next((r for r in data["holdings"] if r["key"]==body["key"] and r["kind"]!="cash"),None)
    if not row or body["currency"] not in CURRENCIES:
        raise InvalidJournal("Unknown holding or currency")
    key = row["key"]
    rule = {}
    entity = body["sensor"]
    if not isinstance(entity,str):
        raise InvalidJournal("Invalid sensor")
    if entity and entity==row["rule"].get("sensor"):
        rule["sensor"] = entity
    elif entity!="":
        if not re.fullmatch(r"sensor\.[a-z0-9_]{1,200}",entity) or not sensor_quote(hass.states.get(entity),row,now):
            raise InvalidJournal("Check sensor symbol, currency, price and timestamp")
        rule["sensor"] = entity
    price = body["price"]
    if price!="":
        value = decimal_text(price)
        if Decimal(value)<=0:
            raise InvalidJournal("Expected positive manual price")
        previous = row["rule"].get("manual",{})
        if previous.get("price")==value and previous["currency"]==body["currency"]:
            rule["manual"] = previous
        else:
            rule["manual"] = dict(price=value,currency=body["currency"],at=now.isoformat(),
                                  source="manual",kind="manual")
    await hass.async_add_executor_job(save,runtime.valuations,key,rule)
    return {"saved":True}


def recent(path, instruments, now):
    """Only original timestamped provider receipts, never inferred rates or backfills."""
    out = {}
    if not path or not instruments:
        return out
    try:
        with closing(sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=1)) as db:
            for mid in instruments:
                source = "coingecko" if mid.startswith("crypto:") else "twelve_data"
                for currency in CURRENCIES:
                    hit = db.execute(
                        "SELECT observed,received,price FROM quotes WHERE instrument=? AND currency=? "
                        "AND source=? AND observed>=? ORDER BY observed DESC LIMIT 1",
                        (mid,currency,source,(now-MAX_AGE).astimezone(timezone.utc).isoformat())).fetchone()
                    if not hit:
                        continue
                    at,received,price = time_at(hit[0]),time_at(hit[1]),number(hit[2])
                    if at and received and now-MAX_AGE<=at<=received<=now and price and Decimal("1e-18")<=price<Decimal("1e20"):
                        out.setdefault(mid,[]).append(dict(kind="last",price=str(price),currency=currency,
                                                         source=source,at=at.isoformat()))
    except (OSError,sqlite3.Error,ValueError):
        return {}
    return out


def fallback_time(q):
    """Use the start of an exchange date for conservative age checks only."""
    if q.get("timestamp_kind") != "exchange_date":
        return time_at(q.get("at"))
    try:
        day = date.fromisoformat(q["observed_date"])
        if day.isoformat() != q["observed_date"]:
            return None
        return datetime.combine(day, time.min, tzinfo=ZoneInfo(q["timezone"]))
    except (ValueError, TypeError, KeyError, ZoneInfoNotFoundError):
        return None


async def market_insights_quote(hass, instrument_id, now):
    """Use only a reviewed source; daily closes are dated estimates, not live quotes."""
    if not instrument_id or not instrument_id.startswith("equity:"):
        return None
    try:
        from custom_components.market_insights.myportfolio_sources_api import async_source_snapshot
        data, status = await async_source_snapshot(hass, instrument_id, include_history=True)
    except (ImportError, AttributeError, OSError, ValueError, TypeError, KeyError):
        return None
    if status != 200 or data.get("instrument_id") != instrument_id:
        return None
    if (data.get("status") == "available"
            and data.get("identity_status") == "user_confirmed_unverified"
            and data.get("timestamp_kind") == "ha_state_update_not_trade_time"
            and data.get("currency") in CURRENCIES):
        price = number(data.get("price"))
        at = time_at(data.get("source_updated_at"))
        if (price is not None and Decimal("1e-18") <= price < Decimal("1e20")
                and at and at.utcoffset() is not None and timedelta(0) <= now-at <= SENSOR_AGE):
            return dict(price=str(price), currency=data["currency"], at=at.isoformat(),
                        source=data.get("source_entity", "easy_stock"), kind="sensor")
    # The MI endpoint only returns this history after checking the active reviewed
    # binding, its metadata fingerprint and the source identity for conflicts.
    if data.get("status") not in ("available", "source_unavailable_or_stale"):
        return None
    h = data.get("history") or {}
    if (h.get("status") != "available" or h.get("source") != "easy_stock_local_cache"
            or h.get("identity_status") != "user_confirmed_unverified"
            or h.get("timeframe") != "1d" or h.get("timestamp_kind") != "exchange_date"
            or h.get("currency") not in CURRENCIES or h.get("adjustment_status") != "unknown"
            or not isinstance(h.get("points"), list) or not h["points"]):
        return None
    point = h["points"][-1]
    if not isinstance(point, dict):
        return None
    price = number(point.get("close"))
    q = dict(kind="daily_last", source="easy_stock", price=str(price), currency=h["currency"],
             observed_date=point.get("date"), timezone=h.get("timezone"),
             timestamp_kind="exchange_date", adjustment_status="unknown")
    at = fallback_time(q)
    if (price is None or not Decimal("1e-18") <= price < Decimal("1e20")
            or at is None or not timedelta(0) <= now-at <= MAX_AGE):
        return None
    return q


async def enrich(hass, store, data, states, now):
    rules = await hass.async_add_executor_job(settings,store)
    missing = {r["instrument_id"] for r in data["holdings"] if r["instrument_id"]
               and r["kind"]!="cash" and None in r["values"].values()}
    last = await hass.async_add_executor_job(recent,mi_path(hass),missing,now) if missing else {}
    bound = {mid: await market_insights_quote(hass,mid,now) for mid in missing}
    with localcontext() as ctx:
        ctx.prec = 70
        for row in data["holdings"]:
            if row["kind"]=="cash":
                continue
            rule = row["rule"] = rules.get(row["key"],{})
            sensor = sensor_quote(hass.states.get(rule["sensor"]),row,now) if rule.get("sensor") else None
            row["sensor_valid"] = sensor is not None
            row["manual_expired"] = bool(rule.get("manual") and now-time_at(rule["manual"]["at"])>MAX_AGE)
            history = list(last.get(row["instrument_id"],[]))
            if row["quote_status"]=="stale" and row["instrument_id"]:
                old = quote(states,row["instrument_id"],now)
                if old["status"]=="stale" and old["currency"] in CURRENCIES:
                    history.append(dict(kind="last",price=old["price"],currency=old["currency"],
                                        source=old["source"],at=old["observed_at"]))
            apply(row,states,now,sensor or bound.get(row["instrument_id"]),history,rule.get("manual"))
        summarize(data)
    return data


def apply(row, states, now, sensor, last, manual):
    row["fallback"] = {}
    for c in CURRENCIES:
        if row["values"][c] is not None:
            continue
        preferred = sorted(last,key=lambda q:(time_at(q["at"]),q["currency"]==c),reverse=True)
        for q in [sensor,*preferred,manual]:
            at = fallback_time(q) if q else None
            if at is None or not timedelta(0)<=now-at<=MAX_AGE:
                continue
            rate, fx = fx_observation(states,q["currency"],c,now)
            if rate is None:
                continue
            price = Decimal(q["price"])*rate
            value = price*Decimal(row["quantity"])
            basis = (row.get("cost_basis") or {}).get("currencies",{}).get(c,{})
            cost = number(basis.get("invested"))
            row["fallback"][c] = dict(q,unit_price=decimal_string(price),value=decimal_string(value),
                fx=fx,unrealized=decimal_string(value-cost) if cost is not None else None)
            break


def summarize(data):
    for c in CURRENCIES:
        t = data["totals"][c]
        perf = data["performance_summary"][c]
        for field in ("holdings_unrealized","holdings_unrealized_pct","holdings_unrealized_estimated"):
            perf.pop(field,None)
        rows = data["holdings"]
        investments=[r for r in rows if r["kind"]!="cash"]
        actual=[r["values"].get(c) for r in investments]
        fallback=[r.get("fallback",{}).get(c) for r in investments]
        amounts=[v if v is not None else (f or {}).get("value") for v,f in zip(actual,fallback)]
        holdings_known=bool(investments) and None not in amounts and data["balances_available"] and not data["balances_stale"]
        t["holdings_value"]=decimal_string(sum((Decimal(v) for v in amounts),Decimal(0))) if holdings_known else None
        t["holdings_estimated"]=bool(holdings_known and any(v is None for v in actual))
        cost=number(perf.get("holdings_cost"))
        # A complete holdings valuation and cost basis can still be displayed
        # while account-level transaction reconciliation is pending. Keep the
        # result explicitly estimated and leave reconciliation status intact.
        if holdings_known and cost is not None:
            pnl=Decimal(t["holdings_value"])-cost
            perf["holdings_unrealized"]=decimal_string(pnl)
            perf["holdings_unrealized_pct"]=decimal_string(pnl*100/cost) if cost>0 else None
            perf["holdings_unrealized_estimated"]=bool(t["holdings_estimated"] or perf.get("holdings_cost_estimated") or not perf.get("scope_complete"))
        supplement = [r["fallback"][c] for r in rows if c in r.get("fallback",{})]
        count = t["priced_count"] + len(supplement)
        t["fallback_count"] = len(supplement)
        t["missing_count"] = len(rows)-count
        if not supplement:
            continue
        amount = Decimal(t["priced_subtotal"] or "0")+sum(Decimal(q["value"]) for q in supplement)
        t["indicative_subtotal"] = decimal_string(amount)
        if count!=len(rows) or not data["balances_available"] or data["balances_stale"]:
            continue
        t["estimated_value"] = decimal_string(amount)
        pnl = [number(r.get("fallback",{}).get(c,{}).get("unrealized") if r["values"][c] is None
                      else (r.get("cost_basis") or {}).get("currencies",{}).get(c,{}).get("unrealized"))
               for r in rows if r["kind"]!="cash"]
        if perf.get("scope_complete") and pnl and None not in pnl:
            perf["estimated_unrealized"] = decimal_string(sum(pnl))
        net = number(perf.get("net_invested"))
        if net is None or not perf["cash_flow_complete"]:
            continue
        perf["estimated_result"] = decimal_string(amount-net)
        if net>0:
            perf["estimated_pct"] = decimal_string((amount-net)*100/net)
