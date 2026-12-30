"""Conservative moving-average cost basis, separate from tax or return calculations."""
from decimal import Decimal, localcontext
from collections import defaultdict
from datetime import datetime
from .historical_fx import converted, event_key


def revolut_funding_rates(journal, now, evidence):
    """Average SEK cost of the USD cash actually available before each purchase."""
    groups=defaultdict(list)
    for event in journal.get("events",[]):
        accounts={p.get("account") for p in event.get("postings",[])}
        if len(accounts)==1:
            groups[next(iter(accounts))].append(event)
    rates={}
    for account, events in groups.items():
        if not (account=="revstock:book" or account.startswith("pp:")):
            continue
        if not any(e.get("source")=="revolut_trading_csv" for e in events):
            continue
        if any(e.get("source") not in ("portfolio_performance","revolut_trading_csv") or e.get("scope")!=account for e in events):
            continue
        entries=sorted(events,key=lambda e:datetime.fromisoformat(e["at"]))
        count=defaultdict(int)
        for e in entries:
            count[e["at"]]+=1
        usd=Decimal(0); sek=Decimal(0); valid=True
        for e in entries:
            if datetime.fromisoformat(e["at"])>now:
                break
            cash=[p for p in e["postings"] if p.get("asset")=="cash:USD"]
            if not cash or any(p.get("asset","").startswith("cash:") and p["asset"]!="cash:USD" for p in e["postings"]):
                valid=False
                continue
            amount=sum((Decimal(p["amount"]) for p in cash),Decimal(0))
            kind=e["kind"]
            if kind=="deposit" and len(cash)==1 and amount>0:
                ref=evidence.get("external",{}).get(event_key(e))
                try:
                    value=Decimal(ref["sek_amount"]) if ref and ref.get("method") in ("matched_bank_cash_flow","user_confirmed_external_flow") else None
                    if value is None or not value.is_finite() or value<=0:
                        raise ValueError()
                except (KeyError,ValueError,TypeError,ArithmeticError):
                    valid=False
                    continue
                if valid:
                    usd+=amount; sek+=value
            elif kind in ("buy","withdrawal") and amount<0:
                if not valid or count[e["at"]]>1 or usd<=0 or -amount>usd:
                    valid=False
                    continue
                rate=sek/usd
                if kind=="buy":
                    rates[event_key(e)]={"rate":str(rate),"source":"revolut_cash_funding","method":"weighted_average_funding","pair":"USD/SEK"}
                usd+=amount; sek+=amount*rate
                if usd==0: sek=Decimal(0)
            else:
                # Sales and other cash movements require their own provenance.
                valid=False
    return rates


def positions(journal, now, evidence=None):
    evidence=evidence or {}
    assets = {a["id"]:a for a in journal.get("assets",[])}
    events = defaultdict(list)
    for e in journal.get("events",[]):
        for key in {(p["account"],p["asset"]) for p in e["postings"] if assets.get(p["asset"],{}).get("kind") in ("crypto","equity","fund")}:
            events[key].append(e)
    results = {}
    with localcontext() as ctx:
        ctx.prec = 70
        funding_rates=revolut_funding_rates(journal,now,evidence)
        for (account,asset), entries in events.items():
            qty = Decimal(0)
            costs = {"SEK":Decimal(0),"USD":Decimal(0)}
            excluding = costs.copy()
            series = []
            estimated = {"SEK":False,"USD":False}
            valid = True
            times = set()
            for e in entries:
                at = datetime.fromisoformat(e["at"])
                if at > now:
                    valid=False
                    break
                posts = e["postings"]
                inst = [p for p in posts if p["account"]==account and p["asset"]==asset]
                cash = [p for p in posts if assets.get(p["asset"],{}).get("kind")=="cash"]
                if (e["kind"] not in ("buy","sell") or not cash or len({p["asset"] for p in cash})!=1
                    or any(p["account"]!=account for p in posts) or len(posts)!=len(cash)+len(inst)
                    or at in times):
                    valid=False
                    break
                times.add(at)
                delta=sum((Decimal(p["amount"]) for p in inst),Decimal(0))
                before=qty
                trade_fee=None
                if e["kind"]=="buy":
                    if delta<=0 or any(Decimal(p["amount"])>=0 for p in cash):
                        valid=False
                        break
                    # A crypto fee may be withheld in units. Spread the original
                    # execution price over only the units actually retained.
                    gross=sum((Decimal(p["amount"]) for p in inst if p.get("role","principal")=="principal"),Decimal(0))
                    split_known = e.get("source")!="revolut_trading_csv" and gross>=delta
                    fee_record=None
                    if (e.get("source")=="revolut_trading_csv" and len(posts)==2 and len(cash)==1 and len(inst)==1
                            and cash[0]["asset"]=="cash:USD" and cash[0].get("role")=="principal" and inst[0].get("role")=="principal"):
                        key=event_key(e);raw=evidence.get("confirmed_trade_fees",{}).get(key)
                        trade_fee={"key":key,"currency":"USD","total":str(-Decimal(cash[0]["amount"])),"amount":raw}
                        try:
                            value=Decimal(raw) if raw is not None else None
                            if value is not None and value.is_finite() and Decimal(0)<=value<=-Decimal(cash[0]["amount"]):
                                fee_record=value;split_known=True
                        except (ValueError,TypeError,ArithmeticError):
                            pass
                    for target in costs:
                        total=Decimal(0)
                        principal=Decimal(0)
                        for p in cash:
                            funding=funding_rates.get(event_key(e)) if target=="SEK" and p["asset"]=="cash:USD" and not p.get("fx_to_sek") else None
                            value,reference=(Decimal(p["amount"])*Decimal(funding["rate"]),True) if funding else converted(p,e,target,evidence)
                            if value is None:
                                total=None
                                break
                            total-=value
                            if p.get("role")!="fee":
                                principal-=value
                            estimated[target] |= reference
                        if fee_record is not None and total is not None:
                            principal=total*(Decimal(1)-fee_record/-Decimal(cash[0]["amount"]))
                        costs[target]=costs[target]+total if costs[target] is not None and total is not None else None
                        if split_known and total is not None and excluding[target] is not None:
                            excluding[target]+=principal*delta/gross
                        else:
                            excluding[target]=None
                else:
                    if delta>=0 or before+delta<0 or before<=0:
                        valid=False
                        break
                    for target in costs:
                        costs[target]=costs[target]*(before+delta)/before if costs[target] is not None else None
                        if excluding[target] is not None:
                            excluding[target]=excluding[target]*(before+delta)/before
                qty+=delta
                if qty==0:
                    costs={c:Decimal(0) for c in costs}
                    excluding=costs.copy()
                    estimated={c:False for c in costs}
                ref=None
                if all(k in e for k in ("source","scope","external_id")):
                    if e["kind"]=="buy" and any(p["asset"]=="cash:USD" and not p.get("fx_to_sek") for p in cash):
                        ref=funding_rates.get(event_key(e))
                    ref=ref or evidence.get("market",{}).get(event_key(e))
                series.append({"at":e["at"],"kind":e["kind"],"average":{c:format(v/qty,"f") if v is not None and qty>0 else None for c,v in costs.items()},
                               "average_ex_fees":{c:format(v/qty,"f") if v is not None and qty>0 else None for c,v in excluding.items()},
                               "fx_reference":ref,"trade_fee":trade_fee})
            if valid and qty>0:
                results[(account,asset)]={"quantity":qty,"costs":costs,"series":series,"market_fx":estimated}
    return results


def row_basis(position, units, values):
    if position is None or position["quantity"]!=units:
        return None
    costs=position["costs"]
    out={}
    for cur,cost in costs.items():
        value=values.get(cur)
        pnl=Decimal(value)-cost if cost is not None and value is not None else None
        out[cur]={"invested":format(cost,"f") if cost is not None else None,
                  "average":format(cost/units,"f") if cost is not None else None,
                  "average_ex_fees":position["series"][-1]["average_ex_fees"][cur],
                  "unrealized":format(pnl,"f") if pnl is not None else None,
                  "unrealized_pct":format(pnl/cost*100,"f") if pnl is not None and cost>0 else None,
                  "market_fx":position["market_fx"][cur]}
    return {"currencies":out,"timeline":position["series"],"method":"moving_average"}
