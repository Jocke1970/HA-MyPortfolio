"""Conservative Yahoo CSV preview; no account writes or external requests."""
import csv
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from io import StringIO
import re
from zoneinfo import ZoneInfo
from .ledger import InvalidJournal
from .historical_fx import converted, event_key

HEADER=('Symbol','Current Price','Date','Time','Change','Open','High','Low','Volume','Trade Date','Purchase Price','Quantity','Commission','High Limit','Low Limit','Comment','Transaction Type')
SAFE_SYMBOL=re.compile(r'[A-Za-z0-9][A-Za-z0-9.^=_-]{0,39}\Z')

def valid_market_reference(ref,event):
    """Only previously accepted, causal references may be exported."""
    try:
        if ref.get('pair')!='USD/SEK' or ref.get('source') not in ('market_insights:twelve_data','user_reviewed_reference'):
            return False
        at=datetime.fromisoformat(event['at']);observed=datetime.fromisoformat(ref['observed_at'])
        rate=Decimal(ref['rate'])
        if at.utcoffset() is None or observed.utcoffset() is None or not rate.is_finite() or rate<=0:
            return False
        limit=timedelta(minutes=60) if ref['source']=='market_insights:twelve_data' else timedelta(days=4)
        if not at-limit<=observed<=at:
            return False
        if ref['source']=='market_insights:twelve_data':
            received=datetime.fromisoformat(ref['received_at'])
            if received.utcoffset() is None or not observed<=received<=at:
                return False
        return True
    except (ValueError,TypeError,KeyError,ArithmeticError,AttributeError):
        return False


def preview(journal,mappings,balances=None,status=None,evidence=None):
    evidence=evidence or {}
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
        if asset['kind']=='crypto' and SAFE_SYMBOL.fullmatch(symbol) and currency and not symbol.upper().endswith('-'+currency): reasons.append('symbol_currency_mismatch')
        if not events or any(e['kind']!='buy' for e in events): reasons.append('unsupported_history')
        with localcontext() as ctx:
            ctx.prec=70
            qty=Decimal(0)
            for e in events:
                if e['kind']!='buy': continue
                legs=[p for p in e['postings'] if p['account']==account and p['asset']==aid]
                cash=[p for p in e['postings'] if p['account']==account and p['asset'].startswith('cash:')]
                if len(cash)<1 or len(legs)+len(cash)!=len(e['postings']) or len({p['asset'] for p in cash})!=1:
                    reasons.append('currency_or_postings');continue
                if currency not in ('SEK','USD','EUR'):
                    continue
                converted_cash=[]; market_fx=False
                try:
                    for cash_leg in cash:
                        value, estimated=converted(cash_leg,e,currency,evidence)
                        if value is None or not value.is_finite():
                            break
                        converted_cash.append((cash_leg,value));market_fx|=estimated
                except (ArithmeticError,KeyError,ValueError,TypeError):
                    converted_cash=[]
                if len(converted_cash)!=len(cash):
                    reasons.append('historical_fx_missing');continue
                ref=evidence.get('market',{}).get(event_key(e)) if market_fx else None
                if market_fx and not valid_market_reference(ref,e):
                    reasons.append('historical_fx_missing');continue
                if not market_fx and any(p['asset']!='cash:'+currency for p in cash):
                    source=cash[0]
                    ref={'rate':source.get('fx_to_sek'),'source':source.get('fx_source'),
                         'observed_at':source.get('fx_at'),'pair':'USD/SEK'}
                principal=sum((Decimal(p['amount']) for p in legs if p['role']=='principal'),Decimal(0))
                net=sum((Decimal(p['amount']) for p in legs),Decimal(0))
                paid=-sum((value for p,value in converted_cash),Decimal(0))
                cash_fee=-sum((value for p,value in converted_cash if p['role'] in ('fee','tax')),Decimal(0))
                if principal<=0 or net<=0 or paid<=0 or cash_fee<0:
                    reasons.append('invalid_amounts');continue
                # Yahoo price excludes fee; crypto fee is converted at the implied execution price.
                price=(paid-cash_fee)/principal
                commission=cash_fee+(principal-net)*price
                if price<=0 or commission<0:
                    reasons.append('invalid_amounts');continue
                qty+=net
                at=datetime.fromisoformat(e['at']).astimezone(ZoneInfo('Europe/Stockholm'))
                lots.append({'date':at.strftime('%Y%m%d'),'price':format(price,'.12f').rstrip('0').rstrip('.'),'quantity':format(net,'f'),'commission':format(commission,'.12f').rstrip('0').rstrip('.') or '0','currency':currency,'market_fx':market_fx,'fx_reference':ref})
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
