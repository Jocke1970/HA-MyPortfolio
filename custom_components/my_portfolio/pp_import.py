"""Conservative Portfolio Performance XML v70-style equity-account import."""
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import re
import uuid
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
from .ledger import InvalidJournal, digest

MAX_XML = 8*1024*1024
ISIN = re.compile(r"[A-Z]{2}[A-Z0-9]{9}[0-9]\Z")
STEP = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)(?:\[([1-9][0-9]*)\])?\Z")


def require(ok, message):
    if not ok:
        raise InvalidJournal(message)


def uid(node):
    try:
        return str(uuid.UUID(node.findtext("uuid") or ""))
    except (ValueError, AttributeError):
        raise InvalidJournal("Missing or invalid PP UUID") from None


def amount(text, scale):
    require(isinstance(text,str) and re.fullmatch(r"[0-9]{1,20}",text),"Invalid PP fixed-point amount")
    return Decimal(text).scaleb(-scale)


def fmt(n):
    return format(n,"f")


def at(text, tz):
    try:
        dt=datetime.fromisoformat(text)
        if dt.tzinfo is None:
            # Reject nonexistent/ambiguous wall times instead of silently shifting.
            a=dt.replace(tzinfo=tz,fold=0)
            b=dt.replace(tzinfo=tz,fold=1)
            require(a.utcoffset()==b.utcoffset(),"Ambiguous or nonexistent PP local timestamp")
            dt=a
        return dt.astimezone(timezone.utc).isoformat()
    except (ValueError,TypeError):
        raise InvalidJournal("Invalid PP transaction timestamp") from None


class Tree:
    def __init__(self, xml):
        require(isinstance(xml,str) and len(xml.encode("utf-8"))<=MAX_XML,"Invalid or oversized PP XML")
        require(not re.search(r"<!\s*(DOCTYPE|ENTITY)",xml,re.I),"XML declarations with entities are forbidden")
        try:
            self.root=ET.fromstring(xml)
        except ET.ParseError:
            raise InvalidJournal("Invalid PP XML") from None
        require(self.root.tag=="client" and self.root.findtext("version")=="70","Unsupported PP XML version (expected 70)")
        self.parents={child:p for p in self.root.iter() for child in p}
        require(len(self.parents)<=250000,"PP XML too complex")

    def resolve(self,node,seen=None):
        require(node is not None,"Missing PP reference")
        path=node.get("reference")
        if not path:return node
        seen=set() if seen is None else seen
        require(node not in seen and len(seen)<32,"Cyclic PP reference")
        seen.add(node)
        require(not path.startswith("/") and len(path)<2000,"Unsupported PP reference")
        target=node
        for part in path.split("/"):
            if part=="..":
                target=self.parents.get(target)
                require(target is not None,"Invalid PP reference")
            elif part==".":
                continue
            else:
                m=STEP.fullmatch(part)
                require(m is not None,"Unsupported PP reference")
                children=target.findall(m[1])
                ix=int(m[2] or 1)-1
                require(ix<len(children),"Unresolved PP reference")
                target=children[ix]
        return self.resolve(target,seen)

    def children(self,node,path):
        return [self.resolve(n) for n in node.findall(path)]


def plan(xml, timezone_name, mappings=None):
    require(timezone_name in ("Europe/Stockholm","UTC"),"Select a supported PP timezone")
    require(isinstance(mappings or {},dict),"Invalid market mapping")
    mappings=mappings or {}
    tree=Tree(xml); tz=ZoneInfo(timezone_name)
    sec_list=tree.children(tree.root,"securities/security")
    securities={uid(s):s for s in sec_list}
    require(len(securities)==len(sec_list),"Duplicate PP security UUID")
    portfolios=tree.children(tree.root,"portfolios/portfolio")
    accounts=tree.children(tree.root,"accounts/account")
    require(len(set(accounts))==len(accounts) and len(set(portfolios))==len(portfolios),"Duplicate PP account or portfolio")
    result={"accounts":[],"assets":[],"events":[],"skipped_accounts":0,"securities":[],"timezone":timezone_name}
    assets={}
    for acct in accounts:
        linked=[p for p in portfolios if tree.resolve(p.find("referenceAccount")) is acct]
        if len(linked)!=1:
            result["skipped_accounts"]+=1
            continue
        p=linked[0]
        trades=tree.children(p,"transactions/portfolio-transaction")
        if not trades:
            result["skipped_accounts"]+=1
            continue
        sec_ids=[uid(tree.resolve(t.find("security"))) for t in trades]
        # Only distinct securities with an ISIN and non-crypto feed. Dedicated accounts only.
        if any(s not in securities or not ISIN.fullmatch(securities[s].findtext("isin") or "")
               or "COINGECKO" in (securities[s].findtext("feed") or "").upper() for s in sec_ids):
            result["skipped_accounts"]+=1
            continue
        ac_id="pp:"+uid(acct)
        currency=acct.findtext("currencyCode")
        require(isinstance(currency,str) and re.fullmatch("[A-Z]{3}",currency),"Unsupported PP cash currency")
        cash="cash:"+currency
        result["accounts"].append({"id":ac_id,"name":acct.findtext("name") or "PP equity account"})
        assets[cash]={"id":cash,"name":currency,"symbol":currency,"kind":"cash"}
        cash_tx=tree.children(acct,"transactions/account-transaction")
        require(len(set(cash_tx))==len(cash_tx) and len(set(trades))==len(trades),"Duplicate PP transaction reference")
        linked_cash=set()
        def leg(asset, value, role="principal"):
            return {"account":ac_id,"asset":asset,"amount":fmt(value),"role":role}
        def event(t,kind,postings):
            return {"source":"portfolio_performance","scope":ac_id,"external_id":uid(t),
                    "at":at(t.findtext("date"),tz),"kind":kind,"postings":postings}
        for t,sid in zip(trades,sec_ids):
            kind=t.findtext("type")
            require(kind in ("BUY","SELL"),"Unsupported PP portfolio transaction type")
            sec=securities[sid]; symbol=sec.findtext("tickerSymbol"); name=sec.findtext("name")
            require(isinstance(symbol,str) and bool(symbol.strip()) and isinstance(name,str) and bool(name.strip()),"Missing PP security name or ticker")
            aid="pp:"+sid
            market=mappings.get(sid)
            require(market is None or (isinstance(market,str) and re.fullmatch(r"equity:[A-Za-z0-9_.:-]{1,115}",market)),"Invalid equity mapping")
            assets[aid]={"id":aid,"name":name,"symbol":symbol,"kind":"equity","market_id":market}
            if not any(x["id"]==sid for x in result["securities"]):
                result["securities"].append({"id":sid,"name":name,"symbol":symbol,"isin":sec.findtext("isin"),"currency":sec.findtext("currencyCode"),"market_id":market})
            ce=tree.resolve(t.find("crossEntry"))
            require(ce.get("class")=="buysell","Unsupported PP cross entry")
            twin=tree.resolve(ce.find("accountTransaction"))
            require(twin in cash_tx and twin not in linked_cash and tree.resolve(ce.find("portfolioTransaction")) is t
                    and tree.resolve(ce.find("account")) is acct and tree.resolve(ce.find("portfolio")) is p,"Unmatched PP cash/trade pair")
            linked_cash.add(twin)
            require(all(t.findtext(k)==twin.findtext(k) for k in ("date","currencyCode","amount","type"))
                    and t.findtext("currencyCode")==currency and tree.resolve(twin.find("security")) is sec,
                    "Inconsistent PP trade/cash evidence")
            total=amount(t.findtext("amount"),2); quantity=amount(t.findtext("shares"),8)
            require(total>0 and quantity>0,"Invalid PP trade amount")
            fees=Counter()
            for u in t.findall("units/unit"):
                typ=u.get("type"); mon=u.find("amount")
                require(typ in ("FEE","TAX") and mon is not None and mon.get("currency")==currency
                        and u.find("forex") is None,"Unsupported PP FX or fee unit")
                fees[typ.lower()]+=amount(mon.get("amount"),2)
            # PP account amount is actual cash movement, inclusive of fees/tax.
            sign=1 if kind=="BUY" else -1
            principal=total-sign*sum(fees.values(),Decimal(0))
            require(principal>0,"Invalid PP gross trade amount")
            postings=[leg(aid,sign*quantity),leg(cash,-sign*principal)]
            postings.extend(leg(cash,-v,k) for k,v in sorted(fees.items()) if v)
            result["events"].append(event(t,kind.lower(),postings))
        for t in cash_tx:
            if t in linked_cash:continue
            kind=t.findtext("type")
            require(kind in ("DEPOSIT","REMOVAL"),"Unsupported cash transaction in selected PP account")
            require(t.findtext("currencyCode")==currency and t.find("crossEntry") is None and t.find("units") is None,
                    "Unsupported PP cash transfer or currency")
            n=amount(t.findtext("amount"),2)
            require(n>0,"Invalid PP cash amount")
            result["events"].append(event(t,"deposit" if kind=="DEPOSIT" else "withdrawal",[leg(cash,n if kind=="DEPOSIT" else -n)]))
    require(bool(result["events"]),"No isolated equity accounts suitable for import")
    require(len(result["events"])<=500,"PP import exceeds 500-event limit")
    require(set(mappings)<=set(s["id"] for s in result["securities"]),"Unknown PP mapping security")
    result["assets"]=list(assets.values())
    result["events"].sort(key=lambda e:(e["at"],e["external_id"]))
    # Reject incomplete opening balances/shorts rather than creating imaginary deposits.
    from itertools import groupby
    running=Counter()
    for _, events in groupby(result["events"],key=lambda e:e["at"]):
        for e in events:
            for post in e["postings"]:
                running[(post["account"],post["asset"])]+=Decimal(post["amount"])
        require(all(v>=0 for v in running.values()),"Negative PP balance; opening history or funding is incomplete")
    return result


def preview(ledger,xml,timezone_name,mappings=None,commit_token=None):
    p=plan(xml,timezone_name,mappings)
    snapshot=ledger.snapshot(include_events=True)
    require(not any(a["id"]=="revstock:book" for a in snapshot["accounts"]), "Direct Revolut stock account exists; PP import disabled to prevent duplicates")
    require(not any(e["source"]=="revolut_trading_csv" for e in snapshot["events"]), "Direct Revolut CSV history exists; continue with CSV")
    from .nordnet_csv import check_overlap
    check_overlap(p["events"], [e for e in snapshot["events"] if e["source"]=="nordnet_csv"])
    token=digest(p)
    if commit_token is not None:
        require(commit_token==token,"PP preview changed; preview again")
    result=ledger.import_batch(p,preview=commit_token is None,expected_event_count=snapshot["event_count"])
    return {"preview_token":token,"committed":commit_token is not None,"accounts":p["accounts"],"securities":p["securities"],
            "event_count":len(p["events"]),"event_types":dict(Counter(e["kind"] for e in p["events"])),
            "new_count":sum(x["status"]=="inserted" for x in result),"duplicate_count":sum(x["status"]=="duplicate" for x in result),
            "skipped_accounts":p["skipped_accounts"],"events":p["events"],"historical_fx":"not_imported"}
