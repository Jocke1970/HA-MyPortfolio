"""Reviewed Swedish Nordnet transaction export. Amounts settle in SEK."""
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal, localcontext
from io import StringIO
import re
import sqlite3
from zoneinfo import ZoneInfo

from .ledger import InvalidJournal, digest
from .historical_fx import event_key

HEADER = ("Id|Bokföringsdag|Affärsdag|Likviddag|Depå|Transaktionstyp|Värdepapper|ISIN|Antal|Kurs|Ränta|"
          "Total Avgift|Valuta|Belopp|Valuta|Inköpsvärde|Valuta|Resultat|Valuta|Totalt antal|Saldo|"
          "Växlingskurs|Transaktionstext|Makuleringsdatum|Notanummer|Verifikationsnummer|Courtage|"
          "Valuta|Referensvalutakurs|Initial låneränta").split("|")
TYPES = {"REALTIDSINSÄTTNING":"deposit", "INSÄTTNING":"deposit", "UTTAG":"withdrawal",
         "KÖPT":"buy", "SÅLT":"sell"}
STOCKHOLM = ZoneInfo("Europe/Stockholm")
SYMBOLS = {"US80004C2008": "SNDK"}
# Verified with the user and the fund's published ISIN. Other instruments are
# not classified as funds by name or by a coincidental symbol.
FUNDS = {"IE00BNNLSK63": {"symbol":"0P0001M5YO.ST", "currency":"SEK"}}


def check(condition, message="Invalid Nordnet transaction export"):
    if not condition:
        raise InvalidJournal(message)


def number(raw, places=10):
    check(re.fullmatch(r"-?[0-9]{1,14}(?:,[0-9]{1,10})?", raw))
    value = Decimal(raw.replace(",", "."))
    check(value.as_tuple().exponent >= -places)
    return value


def statement(files):
    check(isinstance(files, list) and len(files)==1 and isinstance(files[0], str))
    try:
        reader = csv.reader(StringIO(files[0].lstrip("\ufeff")), delimiter="\t", strict=True)
        check(next(reader, None)==HEADER, "Select a Nordnet transactions and notes export")
        rows = [r for r in reader if r]
    except csv.Error:
        raise InvalidJournal("Invalid Nordnet transaction export") from None
    check(0 < len(rows) <= 500 and all(len(r)==len(HEADER) for r in rows))
    check(len({r[4] for r in rows})==1 and re.fullmatch("[0-9]{1,20}", rows[0][4]))
    check(len({r[0] for r in rows})==len(rows))
    return rows


def check_overlap(events, other):
    """Check both import directions, including PP accounts with different names."""
    def signatures(batch):
        return {(datetime.fromisoformat(e["at"]).astimezone(STOCKHOLM).date(), e["kind"],
                 sum(Decimal(p["amount"]) for p in e["postings"] if p["asset"]=="cash:SEK"))
                for e in batch if any(p["asset"]=="cash:SEK" for p in e["postings"])}
    check(not signatures(events) & signatures(other), "Possible PP and Nordnet overlap")


def preview(ledger, files, mappings, available, journal, token=None, reviewed=False, fx_store=None):
    with localcontext() as ctx:
        ctx.prec = 70
        return _preview(ledger, files, mappings, available, journal, token, reviewed, fx_store)


def _preview(ledger, files, mappings, available, journal, token, reviewed, fx_store):
    rows = statement(files)
    check(isinstance(mappings, dict))
    account = "nordnet:" + digest(rows[0][4])[:32]
    name = "Nordnet · …" + rows[0][4][-4:]
    assets = {"cash:SEK":dict(id="cash:SEK", name="SEK", symbol="SEK", kind="cash")}
    known = {a["id"]:a for a in journal["assets"]}
    options = {mid:sym for sym, mids in available.items() for mid in mids}
    events, summaries, choices = [], [], {}
    cash, holdings = Decimal(0), Counter()
    today = datetime.now(STOCKHOLM).date()
    # The export runs newest first. Also accept an ascending export.
    if rows[0][2] > rows[-1][2] or (rows[0][2]==rows[-1][2] and number(rows[0][20])!=number(rows[0][13])):
        rows.reverse()
    for r in rows:
        kind = TYPES.get(r[5])
        check(kind and not r[23], "Unsupported or cancelled Nordnet transaction")
        check(re.fullmatch("[0-9]{1,30}", r[0]) and r[14]=="SEK" and not number(r[10] or "0"))
        try:
            day = datetime.strptime(r[2], "%Y-%m-%d").replace(tzinfo=STOCKHOLM)
        except ValueError:
            raise InvalidJournal("Invalid Nordnet transaction export") from None
        check(day.year>=1970 and day.date()<=today and (not events or day.isoformat()>=events[-1]["at"]))
        amount, fee = number(r[13],2), number(r[11] or "0",2)
        check(fee>=0 and fee==number(r[26] or "0",2) and (not fee or r[12]==r[27]=="SEK"))
        check(amount>0 if kind in ("deposit","sell") else amount+fee<0)
        cash += amount
        check(cash>=0 and cash==number(r[20],2), "Nordnet balance mismatch or incomplete history")
        def leg(asset, value, role="principal"):
            return dict(account=account, asset=asset, amount=format(value,"f"), role=role)
        posts = [leg("cash:SEK", amount+fee)]
        if fee:
            posts.append(leg("cash:SEK", -fee, "fee"))
        summary = dict(date=r[2], at=day.isoformat(), kind=kind, ticker="", amount=str(amount),
                       balance=str(cash), fee=str(fee))
        if kind in ("buy","sell"):
            isin = r[7]
            check(re.fullmatch("[A-Z]{2}[A-Z0-9]{9}[0-9]", isin) and r[6].strip())
            qty, price = number(r[8]), number(r[9])
            rate = number(r[21] or "1")
            check(qty>0 and price>0 and rate>0 and r[16] in ("USD","SEK"))
            check((r[16]=="SEK" and rate==1) or (r[16]=="USD" and r[21]))
            # Rounded FX is only a cross-check. The settled net cash is authoritative.
            check(abs(qty*price*rate-abs(amount+fee)) <= Decimal(".01")+qty*price*Decimal(".00005"),
                  "Nordnet price or FX mismatch")
            delta = qty if kind=="buy" else -qty
            holdings[isin] += delta
            check(holdings[isin]>=0 and holdings[isin]==number(r[19]), "Nordnet balance mismatch or incomplete history")
            aid = account+":"+isin
            if aid in known:
                assets[aid] = known[aid]
            elif aid not in assets:
                fund=FUNDS.get(isin)
                if fund:
                    check(r[16]==fund["currency"], "Fund currency does not match verified identity")
                    check(isin not in mappings, "Invalid instrument mapping")
                    assets[aid] = dict(id=aid, name=r[6], symbol=fund["symbol"], kind="fund", market_id="fund:"+isin)
                    choices[isin] = dict(name=r[6], options=[], currency=r[16], symbol=fund["symbol"], kind="fund")
                else:
                    symbol = SYMBOLS.get(isin)
                    candidates = sorted(mid for mid,sym in options.items() if not symbol or sym==symbol) if r[16]=="USD" else []
                    mapping = mappings.get(isin)
                    check(mapping is None or isinstance(mapping,str) and mapping in candidates, "Invalid instrument mapping")
                    if r[16] == "USD":
                        choices[isin] = dict(name=r[6], options=candidates, currency=r[16], symbol=symbol)
                    assets[aid] = dict(id=aid, name=r[6], symbol=options.get(mapping,symbol or isin),
                                       kind="equity", market_id=mapping)
            posts.append(leg(aid, delta))
            summary.update(ticker=r[6], isin=isin, quantity=str(qty), price=str(price),
                           currency=r[16], rate=str(rate), market_id=assets[aid].get("market_id"), asset_kind=assets[aid]["kind"])
        else:
            check(not fee and not any(r[6:10]))
        events.append(dict(source="nordnet_csv",scope=account,external_id=digest([account,r[0]]),
                           kind=kind,at=day.isoformat(),postings=posts))
        summaries.append(summary)
    for isin, mapping in mappings.items():
        aid = account+":"+isin
        check(aid in assets and isinstance(mapping,str) and assets[aid].get("market_id")==mapping,
              "Invalid instrument mapping")
    check_overlap(events, [e for e in journal["events"] if e["source"]=="portfolio_performance"])
    plan = dict(accounts=[dict(id=account,name=name)],assets=list(assets.values()),events=events)
    expected = digest([plan,summaries,journal["event_count"]])
    if token is not None:
        check(reviewed is True and token==expected, "Review required or statement/journal changed")
    rates=[{"key":event_key(e),"rate":row["rate"],"trade_date":row["date"]}
           for e,row in zip(events,summaries) if row.get("currency")=="USD"]
    if fx_store:
        check_journal={**journal,"events":journal["events"]+events}
        fx_store.match_nordnet_rates(check_journal,rates,preview=True)
    result = ledger.import_batch(plan,preview=token is None,exclusive_account=account,
                                 expected_event_count=journal["event_count"])
    fx_status="preview" if fx_store else "unavailable"
    if token is not None and fx_store:
        try:
            fx_store.match_nordnet_rates(ledger.snapshot(include_events=True),rates,preview=False)
            fx_status="confirmed"
        except (OSError,ValueError,InvalidJournal,sqlite3.Error):
            fx_status="retry_required"
    for row, receipt in zip(summaries,result):
        row["status"] = "new" if receipt["status"]=="inserted" else "matched"
    new = sum(r["status"]=="new" for r in summaries)
    return dict(nordnet=True,account=name,rows=summaries,choices=choices,flow_matches=[],
                preview_token=expected,committed=token is not None,new_count=new,matched_count=len(rows)-new,
                fx_status=fx_status,fx_reference_count=len(rates))
