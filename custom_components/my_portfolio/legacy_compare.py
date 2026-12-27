"""Read-only broker comparison of legacy PP events; never changes the journal."""
from collections import Counter
from datetime import datetime
from decimal import Decimal, localcontext
from zoneinfo import ZoneInfo

from .ledger import InvalidJournal
from .revolut_csv import parse_files, trade_rows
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
                     'fee':sum((abs(Decimal(p['amount'])) for p in e['postings'] if p.get('role')=='fee'),Decimal(0))})
    return rows


def _revolut_rows(files):
    raw, _, _ = parse_files(files)
    return [{**t, 'name':'', 'isin':None, 'symbol':t['ticker'], 'fee':None} for t in trade_rows(raw)]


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


def compare(files, broker, timezone_name, journal):
    """Produce candidate matches only, never a migration plan or approval token."""
    if broker not in ('revolut','nordnet') or timezone_name not in ('Europe/Stockholm','UTC'):
        raise InvalidJournal('Invalid comparison')
    tz=ZoneInfo(timezone_name)
    with localcontext() as ctx:
        ctx.prec=80
        source=_revolut_rows(files) if broker=='revolut' else _nordnet_rows(files)
        currency='USD' if broker=='revolut' else 'SEK'
        assets={a['id']:a for a in journal['assets']}
        accounts={a['id']:a['name'] for a in journal['accounts'] if a['id'].startswith('pp:')}
        events=[e for e in journal['events'] if e.get('source')=='portfolio_performance' and e.get('scope') in accounts]
        if len(events)>5000:
            raise InvalidJournal('Comparison row limit exceeded')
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
                         'status':'unsupported' if not x else 'unmatched', 'candidates':len(matches)})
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
                row['fees_match']=Decimal(row['pp_fee'])==y['fee'] if y['fee'] is not None else None
            elif indices:
                row['status']='ambiguous'
        counts=Counter(r['status'] for r in rows)
        return {'schema':1,'broker':broker,'read_only':True,'can_replace':False,'rows':rows,
                'counts':{k:counts[k] for k in ('candidate','ambiguous','unmatched','unsupported')},
                'broker_rows':len(source),'broker_unmatched':len(source)-len(matched),
                'limitations':['identity_not_verified','fee_breakdown_not_verified','balances_not_reconciled','fx_evidence_not_migrated']}
