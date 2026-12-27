"""Read-only broker comparison of legacy PP events; never changes the journal."""
from collections import Counter
from contextlib import closing
from datetime import datetime
from decimal import Decimal, localcontext
from pathlib import Path
import json
import sqlite3
from zoneinfo import ZoneInfo

from .ledger import InvalidJournal
from .historical_fx import event_key
from .revolut_csv import parse_files, trade_rows, bank_evidence
from .nordnet_csv import preview as nordnet_preview


class _PreviewLedger:
    def __init__(self):
        self.plan = None
    def import_batch(self, plan, **kwargs):
        if kwargs.get('preview') is not True:
            raise InvalidJournal('Comparison must be read only')
        self.plan = plan
        return [{'status':'inserted'} for _ in plan['events']]


def _nordnet_rows(files):
    sink = _PreviewLedger()
    empty = {'accounts':[], 'assets':[], 'events':[], 'event_count':0}
    nordnet_preview(sink, files, {}, {}, empty)
    assets = {x['id']:x for x in sink.plan['assets']}
    rows = []
    for e in sink.plan['events']:
        cash = sum((Decimal(p['amount']) for p in e['postings'] if p['asset']=='cash:SEK'), Decimal(0))
        sec = [p for p in e['postings'] if assets[p['asset']]['kind']=='equity']
        security = assets[sec[0]['asset']] if len(sec)==1 else None
        rows.append({'at':datetime.fromisoformat(e['at']), 'kind':e['kind'], 'cash':abs(cash),
                     'quantity':abs(Decimal(sec[0]['amount'])) if security else None,
                     'symbol':security['symbol'] if security else '',
                     'name':security['name'] if security else '',
                     'isin':security['id'].rsplit(':',1)[-1] if security else None,
                     'fee':sum((abs(Decimal(p['amount'])) for p in e['postings'] if p.get('role')=='fee'),Decimal(0)),
                     'ref':e['external_id'], 'scope':e['scope']})
    return rows


def _revolut_rows(files, tz):
    raw, banks, _ = parse_files(files)
    trades=trade_rows(raw)
    evidence=bank_evidence(banks,tz,trades)
    return [{**t, 'name':'', 'isin':None, 'symbol':t['ticker'], 'fee':None,
             'bank_match':evidence.get(t['ref'])} for t in trades]


def _pp_event(e, assets, currency):
    if e.get('kind') not in ('deposit','withdrawal','buy','sell'):
        return None
    posts=e.get('postings',[])
    if not posts or any(p.get('account')!=e.get('scope') for p in posts):
        return None
    cash=[p for p in posts if p.get('asset')=='cash:'+currency]
    sec=[p for p in posts if assets.get(p.get('asset'),{}).get('kind')=='equity']
    if not cash or len(cash)+len(sec)!=len(posts):
        return None
    total=sum((Decimal(p['amount']) for p in cash), Decimal(0))
    direction=1 if e['kind'] in ('deposit','sell') else -1
    if total*direction<=0 or (e['kind'] in ('buy','sell'))!=(len(sec)==1):
        return None
    security=assets[sec[0]['asset']] if sec else None
    qty=Decimal(sec[0]['amount']) if sec else None
    if qty is not None and qty*(-direction)<=0:
        return None
    at=datetime.fromisoformat(e['at'])
    if at.utcoffset() is None:
        return None
    return {'at':at,'kind':e['kind'],'cash':abs(total),'quantity':abs(qty) if qty is not None else None,
            'symbol':security['symbol'] if security else '', 'name':security['name'] if security else '',
            'fee_separate':any(p.get('role')=='fee' for p in posts),
            'fee':sum((abs(Decimal(p['amount'])) for p in posts if p.get('role')=='fee'),Decimal(0))}


def _fx_status(path, keys):
    """Read existing evidence only; do not generate or insert FX references."""
    if path is None:
        return None
    try:
        uri=Path(path).resolve().as_uri()+"?mode=ro"
        with closing(sqlite3.connect(uri,uri=True,timeout=3)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            result={}
            for key in keys:
                market=db.execute("SELECT payload FROM evidence WHERE event_key=?",(key,)).fetchone()
                external=db.execute("SELECT payload FROM external_flow WHERE event_key=?",(key,)).fetchone()
                m=json.loads(market[0]) if market else None
                x=json.loads(external[0]) if external else None
                if (m is not None and not isinstance(m,dict)) or (x is not None and not isinstance(x,dict)):
                    raise ValueError("Invalid FX evidence")
                result[key]={"market_reference":market is not None,"external_flow":external is not None,
                    "market":{k:m.get(k) for k in ("rate","observed_at","received_at","source","method","pair","reference") } if m else None,
                    "external":{k:x.get(k) for k in ("sek_amount","reference","method")} if x else None}
            return result
    except (OSError, sqlite3.Error, ValueError, TypeError):
        return None


def compare(files, broker, timezone_name, journal, fx_path=None):
    """Produce candidate matches only, never a migration plan or approval token."""
    if broker not in ('revolut','nordnet') or timezone_name not in ('Europe/Stockholm','UTC'):
        raise InvalidJournal('Invalid comparison')
    tz=ZoneInfo(timezone_name)
    with localcontext() as ctx:
        ctx.prec=80
        source=_revolut_rows(files,tz) if broker=='revolut' else _nordnet_rows(files)
        currency='USD' if broker=='revolut' else 'SEK'
        assets={a['id']:a for a in journal['assets']}
        accounts={a['id']:a['name'] for a in journal['accounts'] if a['id'].startswith('pp:')}
        events=[e for e in journal['events'] if e.get('source')=='portfolio_performance' and e.get('scope') in accounts]
        if len(events)>5000:
            raise InvalidJournal('Comparison row limit exceeded')
        fx=_fx_status(fx_path,[event_key(e) for e in events])
        rows=[]; edges=[]
        for e in events:
            try:
                x=_pp_event(e,assets,currency)
            except (ValueError,TypeError,KeyError,ArithmeticError):
                x=None
            matches=[]
            if x:
                for i,y in enumerate(source):
                    if (x['kind'],x['cash'],x['quantity'])!=(y['kind'],y['cash'],y['quantity']):continue
                    if broker=='revolut':
                        same_time=(x['at'].astimezone(tz).date()==y['at'].astimezone(tz).date() if x['kind'] in ('deposit','withdrawal') else abs((x['at']-y['at']).total_seconds())<=60)
                        same_security=not x['symbol'] or x['symbol'].casefold()==y['symbol'].casefold()
                    else:
                        same_time=x['at'].astimezone(ZoneInfo('Europe/Stockholm')).date()==y['at'].astimezone(ZoneInfo('Europe/Stockholm')).date()
                        same_security=not x['symbol'] or x['symbol'].casefold()==y['symbol'].casefold() or bool(x['name'] and x['name'].casefold()==y['name'].casefold())
                    if same_time and same_security:matches.append(i)
            edges.append(matches)
            rows.append({'account':accounts[e['scope']], 'at':e['at'], 'kind':e['kind'],
                         'symbol':x['symbol'] if x else None, 'amount':str(x['cash']) if x else None,
                         'quantity':str(x['quantity']) if x and x['quantity'] is not None else None,
                         'currency':currency, 'separate_fee':x['fee_separate'] if x else None,
                         'pp_fee':str(x['fee']) if x else None,
                         'status':'unsupported' if not x else 'unmatched', 'candidates':len(matches),
                         'fx_evidence':fx.get(event_key(e)) if fx is not None else None})
        # A statement row without a PP candidate can already be in the journal
        # via a broker import. Never label it as a new/unbooked transaction.
        broker_source='revolut_trading_csv' if broker=='revolut' else 'nordnet_csv'
        account_names={a['id']:a['name'] for a in journal['accounts']}
        known={}
        reversal_targets={e.get('reverses') for e in journal['events'] if e.get('kind')=='reversal' and e.get('reverses')}
        for e in journal['events']:
            if e.get('source')==broker_source:
                known.setdefault(e.get('external_id'),[]).append(e)
        booked=[]
        for y in source:
            hits=known.get(y.get('ref'),[])
            if broker=='nordnet':hits=[e for e in hits if e.get('scope')==y.get('scope')]
            status='not_found'; account=None
            if len(hits)>1:
                status='ambiguous'
            elif len(hits)==1:
                e=hits[0]
                try:x=_pp_event(e,assets,currency)
                except (ValueError,TypeError,KeyError,ArithmeticError):x=None
                security_ok=(not y['quantity'] or (broker=='nordnet' and any(
                    p.get('asset')==e.get('scope', '')+':'+str(y.get('isin')) for p in e.get('postings',[])))
                    or (broker=='revolut' and x and x['symbol'].casefold()==y['symbol'].casefold()))
                if (x and (x['kind'],x['cash'],x['quantity'])==(y['kind'],y['cash'],y['quantity'])
                        and x['at']==y['at'] and security_ok):
                    status='reversed' if event_key(e) in reversal_targets else 'booked'
                    account=account_names.get(e.get('scope'))
                else:
                    status='conflict'
            booked.append({'status':status,'account':account})
        usage=Counter(i for m in edges for i in m)
        matched=set()
        for row,indices in zip(rows,edges):
            if len(indices)==1 and usage[indices[0]]==1:
                row['status']='candidate';matched.add(indices[0])
                y=source[indices[0]]
                row['broker_at']=y['at'].isoformat()
                row['broker_symbol']=y['symbol']
                row['broker_name']=y['name']
                row['broker_isin']=y['isin']
                row['broker_fee']=str(y['fee']) if y['fee'] is not None else None
                row['broker_journal_status']=booked[indices[0]]['status']
                if row['broker_journal_status']!='not_found':
                    row['status']='conflict'
                row['fees_match']=Decimal(row['pp_fee'])==y['fee'] if y['fee'] is not None else None
                bank=y.get('bank_match')
                row['bank_match']={k:bank.get(k) for k in ('sek_amount','reference')} if bank else None
                external=(row['fx_evidence'] or {}).get('external')
                try:
                    row['bank_matches_existing']=(Decimal(bank['sek_amount'])==Decimal(external['sek_amount'])
                        if bank and external and external.get('sek_amount') is not None else None)
                except (ValueError,TypeError,ArithmeticError):
                    row['bank_matches_existing']=None
            elif indices:
                row['status']='ambiguous'
        counts=Counter(r['status'] for r in rows)
        file_rows=[]
        for i,y in enumerate(source):
            if i in matched and booked[i]['status']=='not_found':continue
            file_rows.append({'at':y['at'].isoformat(),'kind':y['kind'],'symbol':y['symbol'],
                'quantity':str(y['quantity']) if y['quantity'] is not None else None,
                'amount':str(y['cash']),'currency':currency,'status':booked[i]['status'],
                'account':booked[i]['account'],'pp_candidate':i in matched})
        return {'schema':1,'broker':broker,'read_only':True,'can_replace':False,'rows':rows,
                'counts':{k:counts[k] for k in ('candidate','ambiguous','conflict','unmatched','unsupported')},
                'broker_rows':len(source),'broker_unmatched':len(source)-len(matched),'file_rows':file_rows,
                'fx_evidence_available':fx is not None, 'cross_store_atomic':False,
                'limitations':['identity_not_verified','fee_breakdown_not_verified','balances_not_reconciled','fx_evidence_not_migrated']}
