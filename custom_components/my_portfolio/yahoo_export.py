"""Conservative Yahoo CSV preview; no account writes or external requests."""
import csv
from datetime import datetime
from decimal import Decimal, localcontext
from io import StringIO
import re
from zoneinfo import ZoneInfo
from .ledger import InvalidJournal

HEADER=('Symbol','Current Price','Date','Time','Change','Open','High','Low','Volume','Trade Date','Purchase Price','Quantity','Commission','High Limit','Low Limit','Comment','Transaction Type')
SAFE_SYMBOL=re.compile(r'[A-Za-z0-9][A-Za-z0-9.^=_-]{0,39}\Z')

def preview(journal,mappings,balances=None,status=None):
    if not isinstance(mappings,dict) or len(mappings)>200:
        raise InvalidJournal('Invalid Yahoo mappings')
    assets={a['id']:a for a in journal.get('assets',[])}
    positions=[b for b in journal.get('balances',[]) if b['asset'] in assets and assets[b['asset']]['kind'] in ('equity','crypto') and Decimal(b['amount'])!=0]
    status=status or {}
    broker=None if balances is None else {b['currency']:Decimal(b['total']) for b in balances if Decimal(b['total'])!=0}
    booked={assets[b['asset']]['symbol']:Decimal(b['amount']) for b in journal.get('balances',[]) if b['account']=='revx:book' and b['asset'] in assets and Decimal(b['amount'])!=0}
    broker_ok=broker is not None and not status.get('balance_stale',True) and broker==booked
    result=[]
    for pos in positions:
        aid,account=pos['asset'],pos['account']; asset=assets[aid]
        key=account+'|'+aid
        events=[e for e in journal.get('events',[]) if any(p['account']==account and p['asset']==aid for p in e['postings'])]
        mapping=mappings.get(key,{})
        symbol=mapping.get('symbol','') if isinstance(mapping,dict) else ''
        currency=mapping.get('currency','') if isinstance(mapping,dict) else ''
        reasons=[]; lots=[]
        if not SAFE_SYMBOL.fullmatch(symbol): reasons.append('symbol_required')
        if currency not in ('SEK','USD','EUR'): reasons.append('currency_required')
        if not events or any(e['kind']!='buy' for e in events): reasons.append('unsupported_history')
        with localcontext() as ctx:
            ctx.prec=70
            qty=Decimal(0)
            for e in events:
                if e['kind']!='buy': continue
                legs=[p for p in e['postings'] if p['account']==account and p['asset']==aid]
                cash=[p for p in e['postings'] if p['account']==account and p['asset'].startswith('cash:')]
                if len(cash)<1 or len(legs)+len(cash)!=len(e['postings']) or any(p['asset']!='cash:'+currency for p in cash):
                    reasons.append('currency_or_postings');continue
                principal=sum((Decimal(p['amount']) for p in legs if p['role']=='principal'),Decimal(0))
                net=sum((Decimal(p['amount']) for p in legs),Decimal(0))
                paid=-sum((Decimal(p['amount']) for p in cash),Decimal(0))
                cash_fee=-sum((Decimal(p['amount']) for p in cash if p['role'] in ('fee','tax')),Decimal(0))
                if principal<=0 or net<=0 or paid<=0 or cash_fee<0:
                    reasons.append('invalid_amounts');continue
                # Yahoo price excludes fee; crypto fee is converted at the implied execution price.
                price=(paid-cash_fee)/principal
                commission=cash_fee+(principal-net)*price
                if price<=0 or commission<0:
                    reasons.append('invalid_amounts');continue
                qty+=net
                at=datetime.fromisoformat(e['at']).astimezone(ZoneInfo('Europe/Stockholm'))
                lots.append({'date':at.strftime('%Y%m%d'),'price':format(price,'.12f').rstrip('0').rstrip('.'),'quantity':format(net,'f'),'commission':format(commission,'.12f').rstrip('0').rstrip('.') or '0','currency':currency})
            if qty!=Decimal(pos['amount']): reasons.append('balance_mismatch')
        result.append({'key':key,'asset':asset['symbol'],'name':asset['name'],'symbol':symbol,'currency':currency,'reasons':sorted(set(reasons)),'lots':lots})
    return {'items':result,'event_count':journal.get('event_count',len(journal.get('events',[]))),'broker_reconciled':broker_ok,'complete':broker_ok and bool(result) and all(not x['reasons'] for x in result),'warning':'Yahoo import and updates are not verified; test with a separate portfolio.'}

def csv_text(p):
    if not p['complete']:
        raise InvalidJournal('Yahoo export is incomplete')
    out=StringIO(newline='');w=csv.writer(out,lineterminator='\r\n');w.writerow(HEADER)
    for item in p['items']:
        for lot in item['lots']:
            row=['']*len(HEADER);row[0]=item['symbol'];row[9]=lot['date'];row[10]=lot['price'];row[11]=lot['quantity'];row[12]=lot['commission'];row[16]='BUY';w.writerow(row)
    return out.getvalue()
