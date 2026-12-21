"""Conservative moving-average cost basis, separate from tax or return calculations."""
from decimal import Decimal, localcontext
from collections import defaultdict
from datetime import datetime


def positions(journal, now):
    assets = {a["id"]:a for a in journal.get("assets",[])}
    events = defaultdict(list)
    for e in journal.get("events",[]):
        for key in {(p["account"],p["asset"]) for p in e["postings"] if assets.get(p["asset"],{}).get("kind") in ("crypto","equity")}:
            events[key].append(e)
    results = {}
    with localcontext() as ctx:
        ctx.prec = 70
        for (account,asset), entries in events.items():
            qty = Decimal(0)
            costs = {"SEK":Decimal(0),"USD":Decimal(0)}
            series = []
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
                if e["kind"]=="buy":
                    if delta<=0 or any(Decimal(p["amount"])>=0 for p in cash):
                        valid=False
                        break
                    for target in costs:
                        total=Decimal(0)
                        for p in cash:
                            cur=assets[p["asset"]]["symbol"]
                            rate=Decimal(1) if cur==target else Decimal(p["fx_to_sek"]) if target=="SEK" and p.get("fx_to_sek") else None
                            if rate is None:
                                total=None
                                break
                            total-=Decimal(p["amount"])*rate
                        costs[target]=costs[target]+total if costs[target] is not None and total is not None else None
                else:
                    if delta>=0 or before+delta<0 or before<=0:
                        valid=False
                        break
                    for target in costs:
                        costs[target]=costs[target]*(before+delta)/before if costs[target] is not None else None
                qty+=delta
                if qty==0:
                    costs={c:Decimal(0) for c in costs}
                series.append({"at":e["at"],"kind":e["kind"],"average":{c:format(v/qty,"f") if v is not None and qty>0 else None for c,v in costs.items()}})
            if valid and qty>0:
                results[(account,asset)]={"quantity":qty,"costs":costs,"series":series}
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
                  "unrealized":format(pnl,"f") if pnl is not None else None,
                  "unrealized_pct":format(pnl/cost*100,"f") if pnl is not None and cost>0 else None}
    return {"currencies":out,"timeline":position["series"],"method":"moving_average"}
