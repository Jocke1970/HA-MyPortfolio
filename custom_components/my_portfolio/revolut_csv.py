"""Reviewed CSV migration into one isolated equity account. No import by guess."""
import csv
from collections import Counter
from datetime import datetime, timezone, timedelta
from decimal import Decimal, localcontext
from io import StringIO
import re
import sqlite3
from zoneinfo import ZoneInfo
from .ledger import digest, InvalidJournal, decimal_text
from .historical_fx import event_key, utc

TRADING=("Date","Ticker","Type","Quantity","Price per share","Total Amount","Currency","FX Rate")
BANK=("Typ","Produkt","Startdatum","Slutfört datum","Beskrivning","Belopp","Avgift","Valuta","State","Saldo")
PNL=("Date acquired","Date sold","Symbol","Security name","ISIN","Country","Quantity","Cost basis","Gross proceeds","Gross PnL","Currency")
TYPES={"CASH TOP-UP":"deposit","CASH WITHDRAWAL":"withdrawal","BUY - MARKET":"buy","SELL - MARKET":"sell"}
ACCOUNT="revstock:book"
SOURCE="revolut_trading_csv"


def require(ok,msg):
    if not ok:
        raise InvalidJournal(msg)


def num(raw,positive=False):
    require(isinstance(raw,str) and re.fullmatch(r"[+-]?[0-9]{1,20}(?:\.[0-9]{1,18})?",raw),"Unsupported decimal format")
    out=Decimal(raw)
    require(not positive or out>0,"Expected positive amount")
    return out


def fmt(n):
    return format(n,"f")


def parse_files(files):
    require(isinstance(files,list) and 1<=len(files)<=6 and all(isinstance(s,str) for s in files)
            and sum(len(s.encode()) for s in files)<=512*1024,"Expected bounded CSV files")
    trades=[]; banks=[]; formats=Counter()
    for raw in files:
        rows=list(csv.reader(StringIO(raw.lstrip("\ufeff"))))
        require(rows and len(rows)<=5000,"CSV row limit exceeded")
        if tuple(rows[0])==TRADING:
            require(not trades,"Only one trading account statement per import")
            require(all(len(r)==len(TRADING) for r in rows[1:] if r),"Malformed trading CSV")
            trades=[dict(zip(TRADING,r)) for r in rows[1:] if r];formats["trading"]+=1
        elif tuple(rows[0])==BANK:
            require(all(len(r)==len(BANK) for r in rows[1:] if r),"Malformed bank CSV")
            banks.extend(dict(zip(BANK,r)) for r in rows[1:] if r);formats["bank"]+=1
        elif rows[0]==["Income from Sells"] and len(rows)>1 and tuple(rows[1])==PNL:
            # PNL is a report of already-booked trades, never separate transactions.
            formats["pnl_report_only"]+=1
        else:
            raise InvalidJournal("Unrecognized Revolut CSV format")
    require(0<len(trades)<=500,"Trading account CSV is required (max 500 transactions)")
    return trades,banks,dict(formats)


def bank_evidence(rows, tz, trades):
    # Deduplicate identical statements, never assume that a same-day amount belongs to a trade.
    bank=[]
    for r in {tuple(sorted(x.items())):x for x in rows}.values():
        if r["State"]!="KLAR" or r["Valuta"] not in ("SEK","USD"):
            continue
        if r["Beskrivning"] not in ("Till investeringskonto","Växlat till USD"):
            continue
        at=datetime.fromisoformat(r["Slutfört datum"])
        require(at.tzinfo is None,"Unexpected bank timestamp")
        # Reject ambiguous/nonexistent local wall-clock timestamps (DST).
        a,b=at.replace(tzinfo=tz,fold=0),at.replace(tzinfo=tz,fold=1)
        require(a.utcoffset()==b.utcoffset(),"Ambiguous bank timestamp")
        bank.append({"at":a.astimezone(timezone.utc),"desc":r["Beskrivning"],"cur":r["Valuta"],
                     "amount":num(r["Belopp"]),"fee":num(r["Avgift"]),"balance":num(r["Saldo"])})
    out={}
    for t in trades:
        if t["kind"]!="deposit":
            continue
        near=[r for r in bank if r["desc"]=="Till investeringskonto" and r["amount"]<0 and r["fee"]==0 and abs((r["at"]-t["at"]).total_seconds())<=1]
        if len(near)!=1:
            continue
        r=near[0]; amount=None
        if r["cur"]=="SEK":
            # Statement confirms actual debit; sanity check the rounded report rate,
            # allowing at most 2% spread to block wrong currency/amount pair.
            if t["fx"] and abs((-r["amount"]*t["fx"])/t["cash"]-1)<=Decimal(".02"):
                amount=-r["amount"]
        elif -r["amount"]==t["cash"] and r["balance"]==0:
            previous=[x for x in bank if x["cur"]=="USD" and x["desc"]=="Växlat till USD" and x["amount"]==t["cash"]
                      and x["balance"]==t["cash"] and x["fee"]==0 and timedelta(0)<=r["at"]-x["at"]<=timedelta(days=1)]
            if len(previous)==1:
                between=[x for x in {tuple(sorted(v.items())):v for v in rows}.values()
                         if x["State"]=="KLAR" and x["Valuta"]=="USD"
                         and previous[0]["at"]<datetime.fromisoformat(x["Slutfört datum"]).replace(tzinfo=tz).astimezone(timezone.utc)<r["at"]]
                if between:continue
                debit=[x for x in bank if x["cur"]=="SEK" and x["desc"]=="Växlat till USD" and x["amount"]<0 and x["fee"]==0 and x["at"]==previous[0]["at"]]
                if len(debit)==1 and t["fx"] and abs((-debit[0]["amount"]*t["fx"])/t["cash"]-1)<=Decimal(".02"):
                    amount=-debit[0]["amount"]
        if amount is not None:
            out[t["ref"]]={"sek_amount":fmt(amount),"reference":"Revolut bank CSV · "+r["at"].isoformat(),"method":"matched_bank_cash_flow"}
    return out


def trade_rows(raw):
    out=[]
    for r in raw:
        require(r["Currency"]=="USD" and r["Type"] in TYPES,"Unsupported trading type or currency; no booking")
        at=datetime.fromisoformat(r["Date"])
        require(at.utcoffset() is not None,"Trading timestamp must include timezone")
        at=at.astimezone(timezone.utc)
        kind=TYPES[r["Type"]]
        require(r["Total Amount"].startswith("USD "),"Unexpected total amount currency")
        cash=num(r["Total Amount"][4:],True)
        ticker=r["Ticker"]; quantity=None
        if kind in ("buy","sell"):
            require(re.fullmatch(r"[A-Z0-9][A-Z0-9.:-]{0,20}",ticker) and r["Price per share"].startswith("USD "),"Invalid ticker or price")
            quantity=num(r["Quantity"],True)
            num(r["Price per share"][4:],True)
        else:
            require(not ticker and not r["Quantity"] and not r["Price per share"],"Unexpected security on cash flow")
        fx=num(r["FX Rate"],True) if r["FX Rate"] else None
        # Stable economic identity, independent of file name and statement date.
        ref=digest([utc(at),kind,ticker,fmt(cash.normalize()),fmt(quantity.normalize()) if quantity else None])
        out.append({"at":at,"kind":kind,"ticker":ticker,"quantity":quantity,"cash":cash,"fx":fx,"ref":ref})
    require(len({t["ref"] for t in out})==len(out),"Duplicate/indistinguishable statement rows")
    require(len({t["at"] for t in out})==len(out),"Simultaneous rows require independent review")
    return sorted(out,key=lambda t:t["at"])


def economic(e, catalog):
    pp=e["postings"]
    cash=[p for p in pp if p["asset"]=="cash:USD"]
    inst=[p for p in pp if catalog.get(p["asset"],{}).get("kind")=="equity"]
    require(e["kind"] in TYPES.values() and cash and len(cash)+len(inst)==len(pp)
            and all(p["account"]==e["scope"] for p in pp),"Existing account contains unsupported history")
    c=sum((Decimal(p["amount"]) for p in cash),Decimal(0))
    sign=1 if e["kind"] in ("deposit","sell") else -1
    require(c*sign>0,"Invalid cash direction")
    if inst:
        require(len(inst)==1 and e["kind"] in ("buy","sell"),"Ambiguous security in journal")
        asset=catalog[inst[0]["asset"]]
        q=Decimal(inst[0]["amount"])
        require(q*(-sign)>0,"Invalid security direction")
        return (e["kind"],asset["symbol"],abs(q),abs(c))
    require(e["kind"] in ("deposit","withdrawal"),"Missing security")
    return (e["kind"],"",None,abs(c))


def preview(ledger,files,timezone_name,mappings,available,journal,token=None,reviewed=False,fx_store=None,now=None):
    require(timezone_name in ("Europe/Stockholm","UTC"),"Unsupported statement timezone")
    require(isinstance(mappings,dict),"Invalid instrument mapping")
    raw,banks,formats=parse_files(files)
    trades=trade_rows(raw); tz=ZoneInfo(timezone_name)
    require(all(t["at"]<=(now or datetime.now(timezone.utc)) for t in trades),"Future transaction")
    evidence=bank_evidence(banks,tz,trades)
    acs=[a for a in journal["accounts"] if a["id"].startswith("pp:") or a["id"]==ACCOUNT]
    require(len(acs)<=1,"Multiple equity accounts; explicit mapping required")
    account=acs[0] if acs else {"id":ACCOUNT,"name":"Revolut stocks"}
    aid=account["id"]
    existing=[e for e in journal["events"] if any(p["account"]==aid for p in e["postings"])]
    require(all(e["source"] in ("portfolio_performance",SOURCE) for e in existing),"Non-imported entries in equity account")
    catalog={a["id"]:a for a in journal["assets"]}
    known={}
    for e in existing:
        for p in e["postings"]:
            a=catalog[p["asset"]]
            if a["kind"]=="equity":
                require(a["symbol"] not in known or known[a["symbol"]]["id"]==a["id"],"Ambiguous existing ticker")
                known[a["symbol"]]=a
    matched=set(); plan_events=[]; summaries=[]; flow_matches=[]; new_assets={"cash:USD":{"id":"cash:USD","name":"USD","symbol":"USD","kind":"cash"}}
    last=max((datetime.fromisoformat(e["at"]) for e in existing),default=None)
    candidates={}
    selected_mappings={}
    unresolved=set()
    for t in trades:
        econ=(t["kind"],t["ticker"],t["quantity"],t["cash"])
        matches=[]
        for e in existing:
            if economic(e,catalog)!=econ:
                continue
            at=datetime.fromisoformat(e["at"])
            if e["source"]==SOURCE:
                same=e["external_id"]==t["ref"]
            elif e["kind"] in ("deposit","withdrawal"):
                same=at.astimezone(tz).date()==t["at"].astimezone(tz).date()
            else:
                same=abs((at-t["at"]).total_seconds())<=60
            if same:matches.append(e)
        require(len(matches)<=1,"Ambiguous cross-source duplicate")
        if matches:
            e=matches[0]; key=event_key(e)
            require(key not in matched,"Multiple rows match same journal entry")
            matched.add(key); state="matched"
        else:
            require(last is None or t["at"]>last,"Unmatched historical row; import a complete statement and review")
            state="new"; kind=t["kind"]
            def leg(asset,qty):return {"account":aid,"asset":asset,"amount":fmt(qty),"role":"principal"}
            sign=1 if kind in ("deposit","sell") else -1
            posts=[leg("cash:USD",t["cash"]*sign)]
            if t["ticker"]:
                ticker=t["ticker"]
                if ticker in known:
                    asset=known[ticker]
                else:
                    options=sorted(available.get(ticker,[]))
                    candidates[ticker]=options
                    mapping=mappings.get(ticker)
                    if mapping is None and len(options)==1: mapping=options[0]
                    if mapping is not None:
                        require(mapping in options,"Invalid or unavailable market mapping")
                        selected_mappings[ticker]=mapping
                        asset={"id":"revstock:"+digest(mapping)[:32],"name":ticker,"symbol":ticker,"kind":"equity","market_id":mapping}
                    else:
                        # Placeholder is only used inside a rolled-back preview.
                        # It is never committed or exposed as a real identity.
                        unresolved.add(ticker)
                        asset={"id":"revstock:"+digest(["preview-unresolved",aid,ticker])[:32],"name":ticker,"symbol":ticker,"kind":"equity","market_id":None}
                    known[ticker]=asset;new_assets[asset["id"]]=asset
                posts.append(leg(asset["id"],-sign*t["quantity"]))
            e={"source":SOURCE,"scope":aid,"external_id":t["ref"],"kind":kind,"at":utc(t["at"]),"postings":posts}
            plan_events.append(e);key=event_key(e)
        summaries.append({"at":utc(t["at"]),"kind":t["kind"],"ticker":t["ticker"],"amount":fmt(t["cash"]),
                          "quantity":fmt(t["quantity"]) if t["quantity"] else None,"status":state,
                          "reported_fx":fmt(t["fx"]) if t["fx"] else None})
        if t["ref"] in evidence:
            flow_matches.append({"key":key,**evidence[t["ref"]],"usd_amount":fmt(t["cash"]),"at":utc(t["at"])})
    require(matched=={event_key(e) for e in existing},"Statement omits existing equity history; export complete period")
    running=Counter()
    for e in existing+plan_events:
        for p in e["postings"]:
            running[p["asset"]]+=Decimal(p["amount"])
        require(all(v>=0 for v in running.values()),"Negative position; missing opening balance or unsupported history")
    plan={"accounts":[account],"assets":list(new_assets.values()),"events":plan_events}
    expected=digest([plan,sorted(matched),summaries,flow_matches,journal["event_count"]])
    if token is not None:
        require(not unresolved,"Resolve all new instrument mappings before booking")
        require(reviewed is True and token==expected,"Review required or statement/journal changed")
    check_journal={**journal,"events":journal["events"]+plan_events}
    if fx_store:
        fx_store.match_flows(check_journal,flow_matches,preview=True)
    result=ledger.import_batch(plan,preview=token is None,expected_event_count=journal["event_count"])
    flow_status="preview"
    if token is not None and fx_store:
        # Journal and FX evidence are distinct persistent databases. If the second
        # write fails, journal remains immutable; safe all-matched replay repairs it.
        try:
            fx_store.match_flows(ledger.snapshot(include_events=True),flow_matches,preview=False)
            flow_status="confirmed"
        except (OSError,ValueError,InvalidJournal,sqlite3.Error):
            flow_status="retry_required"
    return {"preview_token":expected,"committed":token is not None,"new_count":sum(x["status"]=="inserted" for x in result),
            "matched_count":len(matched),"formats":formats,"account":account["name"],"rows":summaries,
            "flow_matches":flow_matches,"flow_status":flow_status,"candidates":candidates,"selected_mappings":selected_mappings,"unresolved":sorted(unresolved),"fee_breakdown":"not_reported_for_new_trades"}
