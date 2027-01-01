"""Scoped journal totals, without pretending a value change is TWR or XIRR."""
from decimal import Decimal, localcontext
from datetime import datetime
from .historical_fx import converted, event_key

CURRENCIES=("SEK","USD")


def summary(journal,balances,status,inbox,rows,totals,evidence,now):
    accounts={a["id"] for a in journal.get("accounts",[]) if a["id"].startswith(("pp:","nordnet:")) or a["id"] in ("revx:book","revstock:book")}
    assets={a["id"]:a for a in journal.get("assets",[])}
    events=[e for e in journal.get("events",[]) if any(p["account"] in accounts for p in e["postings"])]
    # Only current tracked accounts are counted, never Championship/manual unrelated accounts.
    broker={b["currency"]:Decimal(b["total"]) for b in balances or [] if Decimal(b["total"])!=0}
    booked={assets[b["asset"]]["symbol"]:Decimal(b["amount"]) for b in journal.get("balances",[])
            if b["account"]=="revx:book" and b["asset"] in assets and Decimal(b["amount"])!=0}
    # Revolut X order fills can be supplied by reviewed CSV even where the
    # transaction endpoint reports only the earlier direct purchases.
    csv_events=[e for e in events if e.get("source")=="revolut_x_csv" and e.get("scope")=="revx:book"]
    csv_groups={}
    for e in csv_events:
        ref,sep,suffix=e.get("external_id","").rpartition(":")
        csv_groups.setdefault(ref,[]).append((suffix,e.get("kind")))
    csv_ok=all(sorted(group)==[("buy","buy"),("exchange","fx"),("funding","deposit")] for group in csv_groups.values())
    direct_count=inbox.get("booked_revx_purchases")
    inbox_count=inbox.get("unique_transactions")
    # CSV order IDs are not supplied by this statement, so matching on counts
    # alone cannot establish that the API observations are the same events.
    counts_ok=(inbox.get("csv_observations_match") is True if csv_groups
               else direct_count is not None and inbox_count==direct_count)
    revx_ok=(balances is not None and not status.get("balance_stale",True) and not status.get("history_stale",True)
              and status.get("history_complete") is True and status.get("detail_complete") is True
              and broker==booked and "revx:book" in accounts and csv_ok and counts_ok
              and inbox.get("references_with_revisions")==0)
    # First supported ledger scope: isolated external cash funding/trading only.
    valid=revx_ok and bool(events) and all((e["kind"] in ("buy","sell","deposit","withdrawal") or e["kind"]=="fx" and e.get("source")=="revolut_x_csv")
            and all(p["account"] in accounts for p in e["postings"]) and datetime.fromisoformat(e["at"])<=now
            for e in events)
    # Current PP quantities reflect imported records rather than live brokerage.
    securities=[r for r in rows if r["kind"]!="cash"]
    flows=[e for e in events if e["kind"] in ("deposit","withdrawal")]
    missing=[]; result={}
    with localcontext() as ctx:
        ctx.prec=70
        for c in CURRENCIES:
            net=Decimal(0); count=0; estimated=False
            for e in flows:
                p=e["postings"][0] if len(e["postings"])==1 else None
                if not p or assets.get(p["asset"],{}).get("kind")!="cash" or p["role"]!="principal":
                    continue
                value,reference=converted(p,e,c,evidence)
                if value is None:
                    if c=="SEK" and p["asset"]=="cash:USD" and e["source"] in ("portfolio_performance","revolut_trading_csv"):
                        missing.append({"key":event_key(e),"at":e["at"],"kind":e["kind"],"amount":p["amount"],"currency":"USD"})
                    continue
                count+=1
                net+=value
                estimated|=reference
            bases=[r.get("cost_basis",{}).get("currencies",{}).get(c) if r.get("cost_basis") else None for r in securities]
            known_basis=[b for b in bases if b and b.get("invested") is not None]
            known=[b for b in bases if b and b.get("unrealized") is not None]
            pnl_complete=revx_ok and bool(securities) and len(known)==len(securities)
            net_complete=valid and bool(flows) and count==len(flows)
            total_complete=net_complete and totals[c]["complete"]
            unrealized=sum((Decimal(b["unrealized"]) for b in known),Decimal(0))
            value=Decimal(totals[c]["value"]) if total_complete else None
            total=value-net if value is not None else None
            result[c]={"net_invested":str(net) if net_complete else None,
                       "net_flow_count":count,"flow_count":len(flows),
                       "unrealized_holdings":str(unrealized) if pnl_complete else None,
                       "basis_count":len(known_basis),"security_count":len(securities),
                       "holdings_cost":str(sum((Decimal(b["invested"]) for b in known_basis),Decimal(0))) if securities and len(known_basis)==len(securities) else None,
                       "holdings_cost_estimated":any(b.get("market_fx") for b in known_basis),
                       "total_result":str(total) if total is not None else None,
                       "total_result_pct":str(total/net*100) if total is not None and net>0 else None,
                       "market_fx":estimated or any(b.get("market_fx") for b in known),
                       "net_market_fx":estimated,"unrealized_market_fx":any(b.get("market_fx") for b in known),
                       "total_market_fx":estimated,
                       "scope_complete":valid,"cash_flow_complete":net_complete}
    return result,missing
