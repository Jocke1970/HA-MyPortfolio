"""Read-only inspection of Revolut X statements and related bank transfers."""
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
from io import StringIO
import re
from zoneinfo import ZoneInfo

from .ledger import InvalidJournal, digest
from .dashboard import COINS, FIAT

REVX = ('Symbol', 'Type', 'Quantity', 'Price', 'Value', 'Fees', 'Date')
BANK = ('Typ', 'Produkt', 'Startdatum', 'Slutfört datum', 'Beskrivning', 'Belopp', 'Avgift', 'Valuta', 'State', 'Saldo')


def amount(raw):
    raw = raw.strip()
    match = re.fullmatch(r'(?:\$([0-9]{1,20}(?:\.[0-9]{1,18})?)|([0-9]{1,20}(?:\.[0-9]{1,18})?) (SEK|USD))', raw)
    if not match:
        raise InvalidJournal('Unrecognized Revolut X amount')
    return {'amount': match.group(1) or match.group(2), 'currency': 'USD' if match.group(1) else match.group(3)}


def local_time(raw, fmt, zone):
    try:
        if fmt == '%d %b %Y, %H:%M:%S':
            match = re.fullmatch(r'(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4}), (\d{2}):(\d{2}):(\d{2})', raw)
            if not match:
                raise ValueError()
            day, month, year, hour, minute, second = match.groups()
            month_number = ('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec').index(month)+1
            dt = datetime(int(year), month_number, int(day), int(hour), int(minute), int(second))
        else:
            dt = datetime.strptime(raw, fmt)
        a, b = dt.replace(tzinfo=zone, fold=0), dt.replace(tzinfo=zone, fold=1)
        if a.utcoffset() != b.utcoffset():
            raise ValueError()
        return a.astimezone(timezone.utc)
    except (ValueError, TypeError):
        raise InvalidJournal('Invalid or ambiguous statement time') from None


def preview(files, timezone_name):
    """Never book: statement rows do not establish exchange direction or fee treatment."""
    if timezone_name not in ('Europe/Stockholm', 'UTC') or not isinstance(files, list) or not 1 <= len(files) <= 6 or not all(isinstance(s, str) for s in files) or sum(len(s.encode()) for s in files) > 480*1024:
        raise InvalidJournal('Invalid Revolut X statement request')
    zone = ZoneInfo(timezone_name)
    xrows, banks = None, []
    for raw in files:
        rows = list(csv.reader(StringIO(raw.lstrip('\ufeff'))))
        if not rows or len(rows) > 5000 or any(len(r) != len(rows[0]) for r in rows[1:] if r):
            raise InvalidJournal('Invalid Revolut X statement format')
        if tuple(rows[0]) == REVX and xrows is None:
            xrows = [dict(zip(REVX, r)) for r in rows[1:] if r]
        elif tuple(rows[0]) == BANK:
            banks.extend(dict(zip(BANK, r)) for r in rows[1:] if r)
        else:
            raise InvalidJournal('Unrecognized Revolut X statement format')
    if xrows is None or len(xrows) > 1000:
        raise InvalidJournal('Revolut X statement required')
    transfers = []
    for b in banks:
        if b['Typ'] != 'REVX_TRANSFER' or b['State'] != 'KLAR' or b['Valuta'] != 'SEK':
            continue
        try:
            value = Decimal(b['Belopp'])
            if not value.is_finite() or value >= 0:
                continue
        except (InvalidOperation, ValueError):
            continue
        transfers.append((local_time(b['Slutfört datum'], '%Y-%m-%d %H:%M:%S', zone), -value))
    result = []
    for r in xrows:
        if r['Type'] not in ('Other', 'Buy - Revolut X', 'Buy', 'Sell'):
            continue
        at = local_time(r['Date'], '%d %b %Y, %H:%M:%S', zone)
        value = amount(r['Value']); fee = amount(r['Fees'])
        row = {'at': at.isoformat(), 'symbol': r['Symbol'], 'type': r['Type'],
               'quantity': r['Quantity'], 'price': r['Price'], 'value': value, 'fee': fee}
        if r['Type'] == 'Other' and r['Symbol'] == 'SEK' and value['currency'] == 'SEK':
            matches = [(t, v) for t, v in transfers if abs(t-at) <= timedelta(seconds=2) and v == Decimal(value['amount'])]
            row['bank_transfer_match'] = len(matches) == 1
        if r['Type'] == 'Buy - Revolut X' and value['currency'] == fee['currency']:
            # The CSV amounts are rounded; treat their sum as indicative until
            # the user confirms the charged amount shown on the trade receipt.
            row['indicative_total'] = {
                'amount': format(Decimal(value['amount']) + Decimal(fee['amount']), 'f'),
                'currency': value['currency'],
            }
        result.append(row)
    return {'rows': result, 'read_only': True, 'bookable': False}


def import_purchase(ledger, files, timezone_name, balances, status, total, token=None, reviewed=False):
    """Review one bank-funded SEK→USD conversion and USD crypto purchase."""
    if not isinstance(total, str) or not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,2})?', total):
        raise InvalidJournal('Enter the total charged from the trade receipt')
    charged = Decimal(total)
    data = preview(files, timezone_name)
    rows = data['rows']
    deposits = [r for r in rows if r.get('bank_transfer_match')]
    trades = [r for r in rows if r['type'] == 'Buy - Revolut X' and r['value']['currency'] == 'USD']
    if len(deposits) != 1 or len(trades) != 1:
        raise InvalidJournal('Expected one matched transfer and one Revolut X buy')
    deposit, trade = deposits[0], trades[0]
    same = [r for r in rows if r['at'] == trade['at']]
    sek = [r for r in same if r['symbol'] == 'SEK' and r['type'] == 'Buy' and r['value']['currency'] == 'SEK']
    usd = [r for r in same if r['symbol'] == 'USD' and r['type'] == 'Sell' and r['value']['currency'] == 'USD']
    if len(sek) != 1 or len(usd) != 1 or trade['symbol'] not in COINS or trade['fee']['currency'] != 'USD':
        raise InvalidJournal('Could not identify one SEK and USD conversion pair')
    amount_sek, amount_usd = Decimal(sek[0]['value']['amount']), Decimal(usd[0]['value']['amount'])
    funding = Decimal(deposit['value']['amount']); fee = Decimal(trade['fee']['amount'])
    if not re.fullmatch(r'[0-9]{1,20}(?:\.[0-9]{1,18})?', trade['quantity']):
        raise InvalidJournal('Invalid Revolut X purchase quantity')
    quantity = Decimal(trade['quantity'])
    indicative = Decimal(trade['indicative_total']['amount'])
    if (not all(x.is_finite() and x > 0 for x in (charged, amount_sek, amount_usd, funding, quantity))
            or fee < 0 or charged <= fee or amount_sek > funding or charged > amount_usd
            or abs(charged-indicative) > Decimal('0.02') or deposit['at'] > trade['at']):
        raise InvalidJournal('Receipt total or cash conversion does not match the statement')
    if balances is None or status.get('balance_stale', True):
        raise InvalidJournal('Refresh the Revolut X balance first')
    journal = ledger.snapshot(include_events=True)
    account = next((a for a in journal['accounts'] if a['id'] == 'revx:book'), None)
    if not account:
        raise InvalidJournal('Import the existing Revolut X history first')
    asset_id = 'revx:' + trade['symbol']
    existing_assets = {a['id']: a for a in journal['assets']}
    existing = [e for e in journal['events'] if e['source'] == 'revolut_x_csv' and e['scope'] == 'revx:book']
    reference = digest([deposit['at'], funding.normalize().to_eng_string(), trade['at'], trade['symbol'], trade['quantity'], str(amount_sek), str(amount_usd)])
    already = [e for e in existing if e['external_id'].startswith(reference + ':')]
    if already and len(already) != 3:
        raise InvalidJournal('Incomplete prior CSV import')
    if not already:
        # A reviewed current balance must agree with the prior journal plus the
        # complete proposed transaction, including all other held assets.
        prior = {b['asset']: Decimal(b['amount']) for b in journal['balances'] if b['account'] == 'revx:book'}
        if any(prior.get('cash:'+c, Decimal(0)) != 0 for c in ('SEK','USD')):
            raise InvalidJournal('Existing cash needs separate reconciliation')
        for e in journal['events']:
            if e['kind'] == 'buy' and e['source'] != 'revolut_x_csv' and abs((datetime.fromisoformat(e['at'])-datetime.fromisoformat(trade['at'])).total_seconds()) <= 60 and any(p['asset'] == asset_id for p in e['postings']):
                raise InvalidJournal('Possible previously booked purchase')
        prior['cash:SEK'] = funding - amount_sek
        prior['cash:USD'] = amount_usd - charged
        prior[asset_id] = prior.get(asset_id, Decimal(0)) + quantity
        expected = {k:v for k,v in prior.items() if v != 0}
    else:
        expected = {b['asset']:Decimal(b['amount']) for b in journal['balances'] if b['account']=='revx:book' and Decimal(b['amount']) != 0}
    actual = {}
    for b in balances:
        symbol = b['currency']; value = Decimal(b['total'])
        if value:
            key = ('cash:' if symbol in FIAT else 'revx:') + symbol
            if key in actual:
                raise InvalidJournal('Ambiguous Revolut X balance')
            actual[key] = value
    if actual != expected:
        raise InvalidJournal('Revolut X balances differ; refresh and review')
    with localcontext() as ctx:
        ctx.prec = 70
        value = amount_sek / amount_usd
        if not Decimal('0.000000001') <= value <= Decimal('1000000000'):
            raise InvalidJournal('Unreasonable currency exchange rate')
        rate = format(value.quantize(Decimal('0.000000000000000001')), 'f')
    def leg(asset, value, role='principal', fx=False):
        p = {'account':'revx:book','asset':asset,'amount':str(value),'role':role}
        if fx:
            p.update(fx_to_sek=rate,fx_at=trade['at'],fx_source='Revolut X CSV: rounded matched SEK/USD conversion')
        return p
    def event(suffix, kind, at, posts):
        return {'source':'revolut_x_csv','scope':'revx:book','external_id':reference+':'+suffix,
                'kind':kind,'at':at,'postings':posts}
    events = [event('funding','deposit',deposit['at'],[leg('cash:SEK',funding)]),
              event('exchange','fx',trade['at'],[leg('cash:SEK',-amount_sek),leg('cash:USD',amount_usd)]),
              event('buy','buy',trade['at'],[leg('cash:USD',-(charged-fee),fx=True),leg(asset_id,quantity)] + ([leg('cash:USD',-fee,'fee',True)] if fee else []))]
    name, market = COINS[trade['symbol']]
    wanted = [{'id':'cash:SEK','name':'SEK','kind':'cash','symbol':'SEK'},
              {'id':'cash:USD','name':'USD','kind':'cash','symbol':'USD'},
              {'id':asset_id,'name':name,'kind':'crypto','symbol':trade['symbol'],'market_id':market}]
    assets = [existing_assets.get(a['id'],a) for a in wanted]
    plan = {'accounts':[account],'assets':assets,'events':events}
    verification = digest([plan, journal['event_count'], sorted((k,str(v)) for k,v in actual.items())])
    if token is not None and (not reviewed or token != verification):
        raise InvalidJournal('Review required or import evidence changed; preview again')
    result = ledger.import_batch(plan,preview=token is None,expected_event_count=journal['event_count'])
    return {'preview_token':verification,'new_count':sum(x['status']=='inserted' for x in result),
            'duplicate_count':sum(x['status']=='duplicate' for x in result),
            'funding':str(funding),'converted_sek':str(amount_sek),'converted_usd':str(amount_usd),
            'charged_usd':str(charged),'fee_usd':str(fee),'symbol':trade['symbol'],'quantity':str(quantity),
            'rate':rate,'approx_sek_cost':str((charged*Decimal(rate)).quantize(Decimal('0.01')))}
