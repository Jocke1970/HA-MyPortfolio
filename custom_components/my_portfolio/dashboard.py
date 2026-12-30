"""Read-only portfolio valuation from broker balances and existing MarketInsights states."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
import json
from pathlib import Path
import sqlite3

from .providers.market_insights_bridge import select_quote
from .cost_basis import positions, row_basis
from .performance import summary as performance_summary

# Explicit provider identities, never a generic ticker-to-asset guess.
COINS = {
    "BTC": ("Bitcoin", "crypto:bitcoin"), "ETH": ("Ether", "crypto:ethereum"),
    "SOL": ("Solana", "crypto:solana"), "XRP": ("XRP", "crypto:ripple"),
    "ADA": ("Cardano", "crypto:cardano"), "ZKJ": ("Polyhedra Network", "crypto:polyhedra-network"),
    "DOGE": ("Dogecoin", "crypto:dogecoin"), "PEPE": ("Pepe", "crypto:pepe"),
}
FIAT = frozenset(("SEK","USD","EUR","GBP","CHF","NOK","DKK","JPY","CAD","AUD","PLN"))
CURRENCIES = ("SEK","USD")
PERIODS = {"24H":1,"7D":7,"30D":30,"90D":90,"YTD":None,"1Y":365,"ALL":None}


def number(x):
    try:
        result = Decimal(str(x))
        return result if result.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def decimal_string(x):
    return format(x, "f") if x is not None else None


def time_at(s):
    try:
        dt = datetime.fromisoformat(s)
        return dt if dt.utcoffset() is not None else None
    except (TypeError, ValueError):
        return None


def market_states(hass):
    from homeassistant.helpers import entity_registry as er
    registry = er.async_get(hass)
    return [(e.unique_id, state) for e in registry.entities.values()
            if e.platform == "market_insights" and e.domain == "sensor" and e.disabled_by is None
            and (state := hass.states.get(e.entity_id)) is not None]


async def preferred_quotes(hass, now, journal):
    """Use MarketInsights' local Easy Stock readings when available."""
    try:
        from custom_components.market_insights.myportfolio_crypto_quotes import preferred_crypto_quotes
        result = preferred_crypto_quotes(hass, now)
    except (ImportError, AttributeError, OSError, KeyError, TypeError, ValueError):
        result = {}
    try:
        from custom_components.market_insights.myportfolio_sources_api import async_source_snapshot
        ids = {a.get('market_id') for a in (journal or {}).get('assets', [])
               if a.get('kind') == 'equity' and isinstance(a.get('market_id'), str)
               and a['market_id'].startswith('equity:')}
        for instrument in ids:
            data, status = await async_source_snapshot(hass, instrument)
            if status != 200 or data.get('instrument_id') != instrument or data.get('status') != 'available':
                continue
            at = time_at(data.get('source_updated_at'))
            price = number(data.get('price'))
            if (data.get('identity_status') != 'user_confirmed_unverified'
                    or data.get('timestamp_kind') != 'ha_state_update_not_trade_time'
                    or data.get('currency') not in CURRENCIES or at is None
                    or not timedelta(0) <= now-at <= timedelta(minutes=45)
                    or price is None or not Decimal('1e-18') <= price < Decimal('1e20')):
                continue
            result[instrument] = {'status':'observed', 'price':str(price), 'currency':data['currency'],
                                  'source':'easy_stock', 'observed_at':at.isoformat(), 'session':'unknown'}
    except (ImportError, AttributeError, OSError, KeyError, TypeError, ValueError):
        pass
    return result


def quote(states, instrument, now):
    candidates = [s for _,s in states if s.attributes.get("instrument_id") == instrument]
    q = select_quote(candidates, instrument, now)
    if q["status"] != "observed":
        return q
    matching = [s for s in candidates if s.state not in ("unknown","unavailable")
                and s.attributes.get("observed_at") == q["observed_at"]
                and number(s.state) == number(q["price"])]
    if len(matching) != 1:
        return {"status":"ambiguous"}
    attrs = matching[0].attributes
    interval = number(attrs.get("interval_minutes"))
    age_limit = max(120, min(7200, float(interval)*120)) if interval and interval > 0 else 3600
    if instrument.startswith(("equity:","fx:")) and q.get("session") == "closed":
        age_limit = 7*86400  # explicit latest observed close, not a live quote
    q["status"] = "stale" if q["age_seconds"] > age_limit else "observed"
    usd = number(attrs.get("price_usd"))
    if instrument.startswith("crypto:") and usd is not None and usd > 0:
        q["price_usd"] = str(usd)
    return q


def fx_observation(states, base, target, now, at=None):
    if base == target:
        return Decimal(1), None
    direct = quote(states, "fx:"+base+":"+target, now)
    inverse = quote(states, "fx:"+target+":"+base, now)
    for entry, invert in ((direct,False),(inverse,True)):
        if entry.get("status") != "observed" or entry.get("currency") != (base if invert else target):
            continue
        observed = time_at(entry["observed_at"])
        if at is not None and abs((observed-at).total_seconds()) > 3600:
            continue
        rate = number(entry["price"])
        if rate is not None and rate > 0:
            effective = Decimal(1)/rate if invert else rate
            return effective, {"rate":decimal_string(effective), "base":base, "target":target,
                               "observed_at":entry["observed_at"], "source":entry["source"],
                               "session":entry["session"]}
    return None, None


def fx_rate(states, base, target, now, at=None):
    return fx_observation(states, base, target, now, at)[0]


def holding_price(states, q, kind, symbol, target, now):
    if kind == "cash":
        return fx_observation(states,symbol,target,now)
    if q.get("status") != "observed":
        return None, None
    if target == "USD" and q.get("price_usd"):
        return number(q["price_usd"]), None
    # Current equity valuation: latest valid native quote multiplied by the
    # latest valid FX observation, independently timestamped. Not trade-time FX.
    at = None if kind == "equity" else time_at(q["observed_at"])
    rate, evidence = fx_observation(states,q["currency"],target,now,at)
    return (number(q["price"])*rate if rate is not None else None), evidence



def score(states, instrument, now):
    # Existing read-only MarketInsights analysis publication, no championship
    # transactions or standings are consumed.
    matches = [s.attributes["analysis"][instrument] for uid,s in states
               if uid.endswith("_preseason") and s.state not in ("unknown","unavailable")
               and isinstance(s.attributes.get("analysis"),dict)
               and isinstance(s.attributes["analysis"].get(instrument),dict)]
    if len(matches) != 1:
        return {}
    a = matches[0]
    at = time_at(a.get("signal_at"))
    if at is None or not 0 <= (now-at).total_seconds() <= 3600:
        return {}
    result = {}
    for key in ("market_score","risk_score"):
        val = number(a.get(key))
        if val is not None and 0 <= val <= 100:
            result[key] = float(val)
    signal = [s.get("action") for s in a.get("signals",[]) if isinstance(s,dict) and s.get("strategy")=="combined"]
    if len(signal)==1 and isinstance(signal[0],str) and signal[0].upper() in ("BUY","HOLD","SELL"):
        result["signal"] = signal[0].upper()
    result["signal_at"] = at.isoformat()
    return result


def build_dashboard(balances, status, states, now, inbox, ledger_count, journal=None, evidence=None, preferred=None):
    rows = []
    journal = journal or {}
    evidence=evidence or {}
    preferred = preferred or {}
    basis = positions(journal, now, evidence)
    inbox = dict(inbox or {})
    inbox["booked_revx_purchases"] = sum(e["source"]=="revolut_x" and e["scope"]=="revx:book" and e["kind"]=="buy" for e in journal.get("events",[]))
    with localcontext() as ctx:
        ctx.prec = 70
        for b in balances or []:
            units = number(b.get("total"))
            if units is None or units == 0:
                continue
            symbol = b["currency"]
            instrument = None
            kind = "cash" if symbol in FIAT else "crypto"
            if kind == "cash":
                name, q = symbol, {"status":"cash"}
            elif symbol in COINS:
                name,instrument = COINS[symbol]
                q = preferred.get(instrument) or quote(states,instrument,now)
            else:
                name,q = symbol,{"status":"unmapped"}
            prices, values, fx = {},{},{}
            for target in CURRENCIES:
                p, fx[target] = holding_price(states,q,kind,symbol,target,now)
                prices[target] = decimal_string(p)
                values[target] = decimal_string(p*units) if p is not None else None
            rows.append({"key":"revx:"+symbol,"account":"Revolut X","origin":"revx","symbol":symbol,"name":name,"kind":kind,"instrument_id":instrument,
                         "quantity":str(units),"available":b.get("available"),"reserved":b.get("reserved"),
                         "quote_status":q["status"],"quote_at":q.get("observed_at"),"quote_source":q.get("source"),
                         "prices":prices,"values":values,"fx":fx,"cost_basis":row_basis(basis.get(("revx:book","revx:"+symbol)),units,values) if not status.get("balance_stale",True) else None,"analysis":score(states,instrument,now) if instrument else {}})
        journal = journal or {}
        pp_accounts = {a["id"]:a["name"] for a in journal.get("accounts",[]) if a["id"].startswith(("pp:","nordnet:")) or a["id"]=="revstock:book"}
        catalog = {a["id"]:a for a in journal.get("assets",[])}
        # A booked Revolut statement event in a PP-origin account is explicit,
        # reviewed account linkage. Account names alone are not broker proof.
        revolut_accounts = set()
        for account in pp_accounts:
            entries = [e for e in journal.get("events",[]) if any(p.get("account")==account for p in e.get("postings",[]))]
            if (any(e.get("source")=="revolut_trading_csv" for e in entries)
                    and all(e.get("source") in ("portfolio_performance","revolut_trading_csv")
                            and e.get("scope")==account and e.get("postings")
                            and all(p.get("account")==account for p in e["postings"]) for e in entries)):
                revolut_accounts.add(account)
        for b in journal.get("balances",[]):
            if b["account"] not in pp_accounts or b["asset"] not in catalog:
                continue
            a = catalog[b["asset"]]
            units = number(b["amount"])
            if units is None or units == 0:
                continue
            symbol,kind,instrument = a["symbol"],a["kind"],a.get("market_id")
            q = (preferred.get(instrument) or quote(states,instrument,now)) if instrument else {"status":"cash" if kind=="cash" else "unmapped"}
            prices,values,fx={},{},{}
            for target in CURRENCIES:
                p, fx[target] = holding_price(states,q,kind,symbol,target,now)
                prices[target]=decimal_string(p)
                values[target]=decimal_string(p*units) if p is not None else None
            rows.append({"key":b["account"]+":"+b["asset"],"account":pp_accounts[b["account"]],"origin":"pp" if b["account"].startswith("pp:") else ("nordnet" if b["account"].startswith("nordnet:") else "revstock"),
                         "broker":"revolut" if b["account"] in revolut_accounts else None,
                         "symbol":symbol,"name":a["name"],"kind":kind,"instrument_id":instrument,
                         "quantity":str(units),"available":str(units) if kind=="cash" else None,"reserved":None,
                         "quote_status":q["status"],"quote_at":q.get("observed_at"),"quote_session":q.get("session"),
                         "quote_source":q.get("source"),"prices":prices,"values":values,"fx":fx,"cost_basis":row_basis(basis.get((b["account"],b["asset"])),units,values),
                         "analysis":score(states,instrument,now) if instrument else {}})
        scope = "combined" if pp_accounts else "revolut_x"
        totals = {}
        for target in CURRENCIES:
            known = [number(r["values"][target]) for r in rows if r["values"][target] is not None]
            cash = [r for r in rows if r["kind"]=="cash"]
            complete = balances is not None and len(known)==len(rows)
            subtotal = sum(known,Decimal(0))
            cash_known = all(number(r["available"]) is not None and r["prices"][target] is not None for r in cash)
            cash_total = sum((number(r["available"])*number(r["prices"][target]) for r in cash), Decimal(0)) if cash_known else None
            totals[target] = {"value":decimal_string(subtotal) if complete else None,
                              "priced_subtotal":decimal_string(subtotal) if known else None,
                              "priced_count":len(known),"holding_count":len(rows),
                              "complete":complete, "cash":decimal_string(cash_total) if balances is not None and cash_known else None}
            for r in rows:
                r.setdefault("allocation",{})[target] = (decimal_string(number(r["values"][target])/subtotal*100)
                   if complete and subtotal>0 and r["values"][target] is not None else None)
        performance,missing_flows=performance_summary(journal,balances,status,inbox,rows,totals,evidence,now)
        rows.sort(key=lambda r:(number(r["values"]["SEK"]) is None,-(number(r["values"]["SEK"]) or 0),r["symbol"]))
        return {"schema":1,"scope":scope,"balances_available":balances is not None,
                "balances_stale":status.get("balance_stale",True),"balance_as_of":status.get("last_balance_success"),
                "valuation_as_of":now.isoformat(),"status":status,"holdings":rows,"totals":totals,
                "inbox":inbox,"journal_event_count":ledger_count,"performance_available":False,"performance_summary":performance,"missing_external_flows":missing_flows,"missing_reference_times":evidence.get("missing_reference_times",[]),
                "historical_fx_status":{"matched":len(evidence.get("market",{})),"candidates":evidence.get("candidate_count",0),"confirmed_external_flows":len(evidence.get("external",{})),"missing_reference_times":len(evidence.get("missing_reference_times",[]))},
                "valuation_basis":"latest_known_broker_balances_and_observed_market_quotes"}


class Valuations:
    """Store real observed valuation snapshots; no backfill or synthetic quotes."""
    def __init__(self,directory):
        self.path=Path(directory)/"valuations.sqlite3"
        with closing(self.connect()) as db,db:
            db.execute("CREATE TABLE IF NOT EXISTS price_rules (id TEXT PRIMARY KEY,payload TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS observations (bucket INTEGER PRIMARY KEY, at TEXT NOT NULL, payload TEXT NOT NULL)")
        self.path.chmod(0o600)

    def connect(self):
        return sqlite3.connect(self.path,timeout=10)

    def record(self,data):
        if not data["balances_available"] or data["balances_stale"] or not any(t["complete"] or t.get("priced_subtotal") is not None or t.get("indicative_subtotal") is not None for t in data["totals"].values()):
            return False
        at=time_at(data["valuation_as_of"])
        bucket=int(at.timestamp())//900
        payload={"scope":data["scope"],"totals":{c:t["value"] for c,t in data["totals"].items()}, "balance_as_of":data["balance_as_of"]}
        # Snapshot the cost basis at this time; older valuations cannot be
        # reconstructed from today's holdings or cash balance.
        payload["holdings_cost"]={c:p.get("holdings_cost") if p.get("scope_complete") else None
                                  for c,p in data["performance_summary"].items()}
        payload["holdings_cost_estimated"]={c:bool(p.get("holdings_cost_estimated")) for c,p in data["performance_summary"].items()}
        with localcontext() as ctx:
            ctx.prec=70
            parts={}
            for group,origins in (("holdings",None),("equity",("pp","revstock","nordnet")),("crypto",("revx",))):
                rows=[r for r in data["holdings"] if (r["kind"]!="cash" if group=="holdings" else r.get("origin") in origins)]
                parts[group]={c:decimal_string(sum((number(r["values"][c]) for r in rows),Decimal(0)))
                    if rows and all(number(r["values"].get(c)) is not None for r in rows) else None for c in CURRENCIES}
            payload["parts"]=parts
            # Keep native verified series intact. Other series are isolated by quality and group.
            extra = {}
            for group,origins in (("all",None),("holdings",None),("equity",("pp","revstock","nordnet")),("crypto",("revx",))):
                rows=[r for r in data["holdings"] if (r["kind"]!="cash" if group=="holdings" else origins is None or r.get("origin") in origins)]
                for c in CURRENCIES:
                    values=[r["values"].get(c) for r in rows]
                    if None not in values:
                        continue
                    fallback=[r.get("fallback",{}).get(c) for r in rows]
                    amounts=[v if v is not None else (f or {}).get("value") for v,f in zip(values,fallback)]
                    if all(v is None for v in amounts):
                        continue
                    quality="partial" if None in amounts else "estimated"
                    extra[group+":"+c]={"quality":quality,"value":decimal_string(sum(Decimal(v) for v in amounts if v is not None)),
                        "missing":[r.get("key") for r,v in zip(rows,amounts) if v is None],
                        "sources":[[r.get("key"),f["kind"],f["source"],f.get("observed_date",f.get("at"))] for r,f in zip(rows,fallback) if f]}
            payload["extra"]=extra
        with closing(self.connect()) as db,db:
            return db.execute("INSERT OR IGNORE INTO observations VALUES (?,?,?)",(bucket,at.isoformat(),json.dumps(payload))).rowcount==1

    def history(self,period,currency,now,scope="revolut_x",group="all"):
        if period not in PERIODS or currency not in CURRENCIES or group not in ("all","holdings","equity","crypto"):
            raise ValueError("Invalid period or currency")
        start=(now-timedelta(days=PERIODS[period]) if PERIODS[period] else
               now.replace(month=1,day=1,hour=0,minute=0,second=0,microsecond=0) if period=="YTD" else None)
        with closing(self.connect()) as db:
            rows=list(db.execute("SELECT at,payload FROM observations WHERE bucket>=? ORDER BY bucket",
                    (int(start.timestamp())//900 if start else 0,)))
        points=[]
        series={"partial":[],"estimated":[]}
        for at,raw in rows:
            p=json.loads(raw)
            if p.get("scope","revolut_x")!=scope or (start is not None and time_at(at)<start):
                continue
            value=p["totals"].get(currency) if group=="all" else p.get("parts",{}).get(group,{}).get(currency)
            extra=p.get("extra",{}).get(group+":"+currency)
            if extra:
                point={"t":at,"v":extra["value"],"missing":extra["missing"],"sources":extra["sources"]}
                if group=="holdings" and extra["quality"]=="estimated":
                    point.update(basis=p.get("holdings_cost",{}).get(currency),basis_estimated=p.get("holdings_cost_estimated",{}).get(currency,False))
                series[extra["quality"]].append(point)
            if value is not None:
                point={"t":at,"v":value,"balance_as_of":p["balance_as_of"]}
                if group=="holdings":
                    point.update(basis=p.get("holdings_cost",{}).get(currency),basis_estimated=p.get("holdings_cost_estimated",{}).get(currency,False))
                points.append(point)
        count=len(points)
        if count>800:
            last=points[-1]
            points=points[::((count+798)//799)]
            if points[-1]!=last:
                points.append(last)
        for name, items in series.items():
            if len(items)>800:
                series[name]=items[:-1:((len(items)+798)//799)]+items[-1:]
        return {"points":points,"series":series,"observations":count,"currency":currency,"period":period,
                "scope":scope,"group":group,"basis":"observed_using_last_known_balances","performance_available":False}
