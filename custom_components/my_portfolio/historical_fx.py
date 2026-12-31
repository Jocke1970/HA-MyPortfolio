"""Append-only valuation evidence; existing MarketInsights quotes are read-only."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
import json
from pathlib import Path
from zoneinfo import ZoneInfo
import sqlite3

from .ledger import digest, decimal_text, InvalidJournal

PAIR = "fx:USD:SEK"
TARGETS = ("SEK","USD")
MAX_AGE = timedelta(minutes=60)
# Explicitly reviewed historical reference, never an executed exchange price.
REVIEW_MAX_AGE = timedelta(days=4)


def utc(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds")


def event_key(event):
    return digest([event[k] for k in ("source","scope","external_id")])


def mi_path(hass):
    """Match the same loaded coordinator as MarketInsights local-history API."""
    entries = [e for e in hass.config_entries.async_entries("market_insights")
               if e.state.value=="loaded" and getattr(e,"runtime_data",None)]
    if len(entries)!=1:
        return None
    store=getattr(entries[0].runtime_data,"store",None)
    return getattr(store,"path",None)


def eligible(event, asset):
    # Nordnet statements provide rounded FX references for trades only.
    if event["source"]=="nordnet_csv":
        return event["kind"] in ("buy","sell") and asset=="cash:SEK"
    # PP cash deposit timestamps are date-only/manual records, NOT bank-time proof.
    if event["source"] in ("portfolio_performance","revolut_trading_csv") and event["kind"] not in ("buy","sell"):
        return False
    return event["source"] in ("portfolio_performance","revolut_x","revolut_x_csv","revolut_trading_csv") and asset in ("cash:SEK","cash:USD")


def prior_quote(db, at):
    row=db.execute("SELECT observed,received,price FROM quotes WHERE instrument=? AND currency='SEK' AND source='twelve_data' "
                   "AND observed>=? AND observed<=? AND received<=? ORDER BY observed DESC LIMIT 1",
                   (PAIR,utc(at-MAX_AGE),utc(at),utc(at))).fetchone()
    if not row:
        return None
    observed,received,raw=row
    t,r=datetime.fromisoformat(observed),datetime.fromisoformat(received)
    rate=Decimal(raw)
    if t.utcoffset() is None or r.utcoffset() is None or not at-MAX_AGE<=t<=r<=at or not rate.is_finite() or rate<=0:
        return None
    return {"rate":str(rate),"observed_at":utc(t),"received_at":utc(r),"source":"market_insights:twelve_data",
            "method":"prior_observed_reference","pair":"USD/SEK"}


def later_quote(db, at, now):
    """Use a nearby later observation as an estimated historical reference."""
    rows=db.execute("SELECT observed,received,price FROM quotes WHERE instrument=? AND currency='SEK' AND source='twelve_data' "
                    "AND observed>? AND observed<=? AND received<=? ORDER BY observed ASC",
                    (PAIR,utc(at),utc(at+MAX_AGE),utc(now)))
    for observed,received,raw in rows:
        try:
            t,r=datetime.fromisoformat(observed),datetime.fromisoformat(received)
            rate=Decimal(raw)
            if t.utcoffset() is not None and r.utcoffset() is not None and at<t<=at+MAX_AGE and t<=r<=now and rate.is_finite() and rate>0:
                return {"rate":str(rate),"observed_at":utc(t),"received_at":utc(r),"source":"market_insights:twelve_data",
                        "method":"later_observed_reference","pair":"USD/SEK"}
        except (ValueError,TypeError,ArithmeticError):
            continue
    return None


class HistoricalFX:
    def __init__(self,directory):
        self.path=Path(directory)/"historical_fx.sqlite3"
        with closing(self.connect()) as db,db:
            db.execute("CREATE TABLE IF NOT EXISTS evidence (event_key TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS external_flow (event_key TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS confirmed_trade_fees (id INTEGER PRIMARY KEY, event_key TEXT NOT NULL, amount TEXT NOT NULL)")
            for table in ("evidence","external_flow"):
                for action in ("UPDATE","DELETE"):
                    db.execute(f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT,'immutable FX evidence'); END")
        self.path.chmod(0o600)

    def connect(self):
        return sqlite3.connect(self.path,timeout=5)

    def collect(self,journal,market_path,now):
        events=journal.get("events",[])
        candidates={event_key(e):e for e in events if any(eligible(e,p["asset"]) for p in e["postings"])}
        with closing(self.connect()) as db:
            cached={k:json.loads(p) for k,p in db.execute("SELECT event_key,payload FROM evidence")}
            actual={k:json.loads(p) for k,p in db.execute("SELECT event_key,payload FROM external_flow")}
            fees={k:v for k,v in db.execute("SELECT event_key,amount FROM confirmed_trade_fees ORDER BY id")}
        missing={k:e for k,e in candidates.items() if k not in cached}
        new={}
        if market_path and missing:
            try:
                uri=Path(market_path).resolve().as_uri()+"?mode=ro"
                with closing(sqlite3.connect(uri,uri=True,timeout=3)) as src:
                    src.execute("PRAGMA query_only=ON")
                    src.execute("BEGIN")
                    if src.execute("PRAGMA user_version").fetchone()[0]!=1:
                        raise ValueError("Unsupported MarketInsights store")
                    for k,e in missing.items():
                        # Nordnet export dates have no execution time. Never
                        # manufacture a reference at midnight from market data.
                        if e["source"]=="nordnet_csv":
                            continue
                        at=datetime.fromisoformat(e["at"])
                        if at<=now:
                            q=prior_quote(src,at)
                            if not q and e["source"] in ("revolut_x", "revolut_x_csv"):
                                q=later_quote(src,at,now)
                            if q:
                                new[k]=q
            except (OSError,sqlite3.Error,ValueError,TypeError,ArithmeticError):
                new={}
        if new:
            with closing(self.connect()) as db,db:
                db.executemany("INSERT OR IGNORE INTO evidence VALUES (?,?)",[(k,json.dumps(p)) for k,p in new.items()])
                cached={k:json.loads(p) for k,p in db.execute("SELECT event_key,payload FROM evidence")}
        return {"market":{k:v for k,v in cached.items() if k in candidates},
                "external":actual,"confirmed_trade_fees":fees,"candidate_count":len(candidates),
                "missing_reference_times":sorted({utc(datetime.fromisoformat(e["at"])) for k,e in candidates.items()
                    if k not in cached and e["source"]=="revolut_x" and e["scope"]=="revx:book"
                    and e["kind"] in ("buy","deposit") and datetime.fromisoformat(e["at"])<=now
                    and any(p["asset"]=="cash:SEK" for p in e["postings"])})}

    def confirm_trade_fee(self,journal,key,amount):
        """Record an explicitly confirmed fee included in an existing Revolut buy."""
        if not isinstance(key,str) or not isinstance(amount,str):
            raise InvalidJournal("Invalid trade fee")
        event=next((e for e in journal.get("events",[]) if event_key(e)==key),None)
        if not event or event.get("source")!="revolut_trading_csv" or event.get("kind")!="buy":
            raise InvalidJournal("No matching Revolut buy")
        posts=event.get("postings",[])
        cash=[p for p in posts if p.get("asset")=="cash:USD"]
        assets={a["id"]:a for a in journal.get("assets",[])}
        security=[p for p in posts if assets.get(p.get("asset"),{}).get("kind")=="equity"]
        if (len(posts)!=2 or len(cash)!=1 or len(security)!=1 or cash[0].get("role")!="principal"
                or security[0].get("role")!="principal" or Decimal(cash[0]["amount"])>=0
                or Decimal(security[0]["amount"])<=0):
            raise InvalidJournal("Trade fee is not eligible for confirmation")
        fee=Decimal(decimal_text(amount))
        if fee<0 or fee>abs(Decimal(cash[0]["amount"])):
            raise InvalidJournal("Trade fee exceeds total purchase amount")
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            previous=db.execute("SELECT amount FROM confirmed_trade_fees WHERE event_key=? ORDER BY id DESC LIMIT 1",(key,)).fetchone()
            if previous and Decimal(previous[0])==fee:
                return {"saved":True,"changed":False}
            db.execute("INSERT INTO confirmed_trade_fees (event_key,amount) VALUES (?,?)",(key,str(fee)))
        return {"saved":True,"changed":True}

    def confirm_reference(self,journal,at,rate,observed_at,reference,now):
        """Fill only missing matching Revolut X purchase/funding reference evidence."""
        if not all(isinstance(v,str) for v in (at,rate,observed_at,reference)):
            raise InvalidJournal("Invalid historical FX reference")
        try:
            event_at=datetime.fromisoformat(at)
            observed=datetime.fromisoformat(observed_at)
            value=Decimal(decimal_text(rate))
            if event_at.utcoffset() is None or observed.utcoffset() is None:
                raise ValueError()
            if not event_at-REVIEW_MAX_AGE<=observed<=event_at<=now or value<=0:
                raise ValueError()
        except (ValueError,TypeError,ArithmeticError):
            raise InvalidJournal("Historical FX must be positive and observed within four days before the transaction")
        if not reference.strip() or len(reference)>160:
            raise InvalidJournal("Historical FX source reference required")
        events=[e for e in journal.get("events",[]) if e["source"]=="revolut_x"
                and e["scope"]=="revx:book" and e["kind"] in ("buy","deposit")
                and datetime.fromisoformat(e["at"])==event_at
                and any(p["asset"]=="cash:SEK" for p in e["postings"])]
        if not events:
            raise InvalidJournal("No matching Revolut X events")
        payload={"rate":str(value),"observed_at":utc(observed),"source":"user_reviewed_reference",
                 "reference":reference.strip(),"method":"reviewed_historical_reference","pair":"USD/SEK"}
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            inserted=0
            for event in events:
                k=event_key(event)
                old=db.execute("SELECT payload FROM evidence WHERE event_key=?",(k,)).fetchone()
                if old:
                    if Decimal(json.loads(old[0])["rate"])!=value:
                        raise InvalidJournal("Existing FX evidence differs; explicit correction required")
                    continue
                db.execute("INSERT INTO evidence VALUES (?,?)",(k,json.dumps(payload,sort_keys=True)))
                inserted+=1
        return {"confirmed":inserted,"matched":len(events)}

    def confirm_flow(self,journal,key,sek_amount,reference):
        # Actual amount, not a fictional rate or exact time on a date-only PP deposit.
        e=next((x for x in journal.get("events",[]) if event_key(x)==key),None)
        if not e or e["source"] not in ("portfolio_performance","revolut_trading_csv") or e["kind"] not in ("deposit","withdrawal") or len(e["postings"])!=1:
            raise InvalidJournal("Unsupported external flow")
        p=e["postings"][0]
        if p["asset"]!="cash:USD" or p["role"]!="principal":
            raise InvalidJournal("Only isolated USD external flows are supported")
        amount=Decimal(decimal_text(sek_amount))
        if amount<=0 or not isinstance(reference,str) or not reference.strip() or len(reference)>160:
            raise InvalidJournal("Positive SEK amount and evidence reference required")
        data={"sek_amount":str(amount),"reference":reference.strip(),"method":"user_confirmed_external_flow"}
        payload=json.dumps(data,sort_keys=True)
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            old=db.execute("SELECT payload FROM external_flow WHERE event_key=?",(key,)).fetchone()
            if old and old[0]!=payload:
                raise InvalidJournal("Existing flow evidence differs; explicit correction workflow required")
            db.execute("INSERT OR IGNORE INTO external_flow VALUES (?,?)",(key,payload))
        return {"confirmed":True,"duplicate":old is not None}

    def match_nordnet_rates(self,journal,matches,*,preview):
        """Store reviewed rounded statement rates, without assigning a trade time."""
        events={event_key(e):e for e in journal.get("events",[])}
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            inserted=0
            for m in matches:
                e=events.get(m["key"])
                if (not e or e["source"]!="nordnet_csv" or e["kind"] not in ("buy","sell")
                        or not any(p["asset"]=="cash:SEK" for p in e["postings"])):
                    raise InvalidJournal("Nordnet FX event no longer exists")
                try:
                    day=datetime.fromisoformat(e["at"]).astimezone(ZoneInfo("Europe/Stockholm")).date().isoformat()
                    rate=Decimal(decimal_text(m["rate"]))
                    if day!=m["trade_date"] or rate<=0:
                        raise ValueError()
                except (ValueError,TypeError,ArithmeticError):
                    raise InvalidJournal("Invalid Nordnet FX evidence") from None
                payload=json.dumps({"rate":str(rate),"trade_date":day,"source":"nordnet_csv",
                    "method":"rounded_statement_reference","pair":"USD/SEK"},sort_keys=True)
                old=db.execute("SELECT payload FROM evidence WHERE event_key=?",(m["key"],)).fetchone()
                if old:
                    prior=json.loads(old[0])
                    if prior.get("method")!="rounded_statement_reference" or prior.get("trade_date")!=day or Decimal(prior.get("rate","0"))!=rate:
                        raise InvalidJournal("Existing Nordnet FX evidence differs; review required")
                    continue
                db.execute("INSERT INTO evidence VALUES (?,?)",(m["key"],payload))
                inserted+=1
            if preview:
                db.rollback()
        return inserted

    def match_flows(self,journal,matches,*,preview):
        events={event_key(e):e for e in journal.get("events",[])}
        with closing(self.connect()) as db,db:
            db.execute("BEGIN IMMEDIATE")
            inserted=0
            for m in matches:
                e=events.get(m["key"])
                if not e or e["source"] not in ("portfolio_performance","revolut_trading_csv") or e["kind"]!="deposit" or len(e["postings"])!=1:
                    raise InvalidJournal("Matched cash flow no longer exists")
                p=e["postings"][0]
                if p["asset"]!="cash:USD" or Decimal(p["amount"])!=Decimal(m["usd_amount"]):
                    raise InvalidJournal("Matched cash flow differs from journal")
                amount=Decimal(decimal_text(m["sek_amount"]))
                if amount<=0:
                    raise InvalidJournal("Invalid matched SEK amount")
                old=db.execute("SELECT payload FROM external_flow WHERE event_key=?",(m["key"],)).fetchone()
                if old:
                    if Decimal(json.loads(old[0])["sek_amount"])!=amount:
                        raise InvalidJournal("Existing SEK evidence differs; independent review required")
                    continue
                payload=json.dumps({"sek_amount":str(amount),"reference":m["reference"],"method":"matched_bank_cash_flow"},sort_keys=True)
                db.execute("INSERT INTO external_flow VALUES (?,?)",(m["key"],payload))
                inserted+=1
            if preview:
                db.rollback()
        return inserted


def converted(post,event,target,evidence):
    cur=post["asset"].removeprefix("cash:")
    amount=Decimal(post["amount"])
    if cur==target:
        return amount,False
    if target=="SEK" and post.get("fx_to_sek"):
        return amount*Decimal(post["fx_to_sek"]),False
    ext=evidence.get("external",{}).get(event_key(event))
    if ext and target=="SEK" and cur=="USD" and event["kind"] in ("deposit","withdrawal"):
        return Decimal(ext["sek_amount"])*(1 if amount>0 else -1),False
    q=evidence.get("market",{}).get(event_key(event))
    if q and {cur,target}=={"SEK","USD"}:
        rate=Decimal(q["rate"])
        return (amount*rate if cur=="USD" else amount/rate),True
    return None,False
