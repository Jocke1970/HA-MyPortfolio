"""Reviewed initial and incremental Revolut X external fiat purchases, not an automatic booking engine."""
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, localcontext

from .dashboard import COINS, FIAT
from .ledger import InvalidJournal, digest
from .revolut_inbox import fee_diagnostics

ACCOUNT = "revx:book"


def require(ok, message):
    if not ok:
        raise InvalidJournal(message)


def preview(ledger, balances, history, status, inbox, token=None, reviewed=False):
    require(balances is not None and history is not None and not status.get("balance_stale", True)
            and not status.get("history_stale", True) and not status.get("running"),
            "Fresh, complete Revolut X evidence is required")
    require(not inbox["references_with_revisions"], "Evidence revisions require independent review")
    journal=ledger.snapshot(include_events=True)
    existing=[e for e in journal["events"] if any(p["account"]==ACCOUNT for p in e["postings"])]
    require(all(e["source"]=="revolut_x" and e["scope"]==ACCOUNT
                and e["kind"] in ("buy","deposit") and e["external_id"].endswith(":buy" if e["kind"]=="buy" else ":funding")
                for e in existing),"Non-purchase journal history requires independent review")
    prior_buy={e["external_id"].removesuffix(":buy") for e in existing if e["kind"]=="buy"}
    prior_funding={e["external_id"].removesuffix(":funding") for e in existing if e["kind"]=="deposit"}
    require(prior_buy==prior_funding and len(existing)==2*len(prior_buy),"Incomplete booked purchase pairs")
    rows = history["rows"]
    coverage = history["coverage"]
    require(0 < len(rows) <= 250 and coverage["pagination_complete"] and coverage["details_complete"]
            and coverage["unique_count"] == len(rows),
            "Complete current transaction window required")
    current={r["reference"] for r in rows}
    require(len(current)==len(rows) and len(current|prior_buy)==inbox["unique_transactions"]
            and current|prior_buy==inbox.get("references",current|prior_buy),
            "Unreviewed evidence outside current window; manual review required")
    diag = fee_diagnostics(balances, history)
    require(diag["eligible_window_shape"], "Unsupported transaction shape")
    with localcontext() as ctx:
        ctx.prec = 80
        assets, events, totals, reviews = {}, [], Counter(), []
        for row in rows:
            d, l = row["detail"], row["list"]
            src, dst = d["source"], d["destination"]
            require(src["currency"] in FIAT and dst["currency"] in COINS and not d["order_id_present"]
                    and l["processed_date"] == d["processed_date"] and d["processed_date"] is not None
                    and coverage["start_ms"] <= d["processed_date"] <= coverage["end_ms"],
                    "Only verified completed external fiat purchases of mapped crypto are supported")
            require(all(l[k]["currency"] == d[k]["currency"] and Decimal(l[k]["amount"]) == Decimal(d[k]["amount"])
                        for k in ("source","destination")), "List/detail amount mismatch")
            cash, coin = "cash:"+src["currency"], "revx:"+dst["currency"]
            paid, received, fee = (Decimal(v) for v in (src["amount"],dst["amount"],dst["fee"]))
            if row["reference"] not in prior_buy:
                totals[dst["currency"]] += received
            name, market = COINS[dst["currency"]]
            assets[cash] = {"id":cash,"kind":"cash","name":src["currency"],"symbol":src["currency"]}
            assets[coin] = {"id":coin,"kind":"crypto","name":name,"symbol":dst["currency"],"market_id":market}
            at = datetime.fromtimestamp(d["processed_date"]/1000,timezone.utc).isoformat()
            ref = row["reference"]
            def leg(asset, value, role="principal"):
                return {"account":ACCOUNT,"asset":asset,"amount":format(value,"f"),"role":role}
            base = {"source":"revolut_x","scope":ACCOUNT,"at":at}
            # Fiat originated outside the tracked portfolio. Funding and purchase are
            # two journal events, not two broker transactions or an FX guess.
            events.append({**base,"external_id":ref+":funding","kind":"deposit","postings":[leg(cash,paid)]})
            postings = [leg(cash,-paid),leg(coin,received+fee)]
            if fee:
                postings.append(leg(coin,-fee,"fee"))
            events.append({**base,"external_id":ref+":buy","kind":"buy","postings":postings})
            reviews.append({"at":at,"currency":src["currency"],"paid":str(paid),"symbol":dst["currency"],
                            "received":str(received),"fee":str(fee)})
        by_asset={a["id"]:a for a in journal["assets"]}
        for b in journal["balances"]:
            if b["account"]==ACCOUNT and Decimal(b["amount"])!=0:
                a=by_asset[b["asset"]]
                totals[a["symbol"]]+=Decimal(b["amount"])
        actual = {b["currency"]:Decimal(b["total"]) for b in balances if Decimal(b["total"]) != 0}
        require({k:v for k,v in totals.items() if v!=0}==actual, "Net received amounts do not reconcile to all current nonzero balances")
        require(len({r["reference"] for r in rows})==len(rows),"Duplicate transaction reference")
        events.sort(key=lambda e:(e["at"],e["external_id"]))
        plan={"accounts":[{"id":ACCOUNT,"name":"Revolut X · reviewed initial history"}],
              "assets":sorted(assets.values(),key=lambda a:a["id"]),"events":events}
        # Bind exact plan, window and reconciled quantities, not a changing poll timestamp.
        expected = digest([plan,journal["event_count"],coverage["start_ms"],coverage["end_ms"],sorted((k,str(v)) for k,v in actual.items())])
        if token is not None:
            require(reviewed is True and token==expected,"Review required or import evidence changed; preview again")
        result=ledger.import_batch(plan,preview=token is None,expected_event_count=journal["event_count"])
        return {"preview_token":expected,"committed":token is not None,"event_count":len(events),
                "new_count":sum(x["status"]=="inserted" for x in result),"duplicate_count":sum(x["status"]=="duplicate" for x in result),
                "start_ms":coverage["start_ms"],"end_ms":coverage["end_ms"],"purchases":reviews,
                "basis":"reviewed_incremental_net_received" if prior_buy else "user_attested_zero_opening_and_net_received","incremental":bool(prior_buy),"lifetime_verified":False}
