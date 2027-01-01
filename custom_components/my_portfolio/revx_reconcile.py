"""Match observed Revolut X activity to already-booked CSV events, read-only."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation


def _number(value):
    try:
        n = Decimal(str(value))
        return n if n.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _leg(row, name):
    leg = row.get(name)
    return leg if isinstance(leg, dict) else {}


def _matches(event, observation):
    detail, listing = observation.get('detail'), observation.get('list')
    if not isinstance(detail, dict) or not isinstance(listing, dict):
        return False
    # private_preview already binds list and detail to the same API ID.
    # The list can omit legs or differ in fee presentation; detailed legs are
    # checked exactly against the reviewed journal below.
    if detail.get('status') != 'completed' or listing.get('status') != 'completed' or detail.get('type') != listing.get('type'):
        return False
    try:
        at = datetime.fromisoformat(event['at'])
        ms = detail.get('processed_date')
        if at.utcoffset() is None or type(ms) is not int:
            return False
        if abs((datetime.fromtimestamp(ms / 1000, timezone.utc) - at).total_seconds()) > 60:
            return False
    except (ValueError, KeyError, TypeError, OverflowError, OSError):
        return False
    source, dest = _leg(detail, 'source'), _leg(detail, 'destination')
    if dest.get('account_type') != 'revolut_x':
        return False
    posts = event.get('postings', [])
    if not posts or any(p.get('account') != 'revx:book' for p in posts):
        return False
    principal = [p for p in posts if p.get('role') == 'principal']
    fees = [p for p in posts if p.get('role') == 'fee']
    if len(principal) != (1 if event['kind'] == 'deposit' else 2) or any(p.get('role') not in ('principal', 'fee') for p in posts):
        return False
    try:
        principal_amounts = [(p, Decimal(p['amount'])) for p in principal]
        fee_amounts = [(p, Decimal(p['amount'])) for p in fees]
        if any(not n.is_finite() for _, n in principal_amounts + fee_amounts):
            return False
        credits = [(p, n) for p, n in principal_amounts if n > 0]
        debits = [(p, n) for p, n in principal_amounts if n < 0]
        if len(credits) != 1 or len(debits) != (0 if event['kind'] == 'deposit' else 1):
            return False
        credit, credit_n = credits[0]
        expected_dest = credit['asset'].split(':', 1)[1]
        if dest.get('currency') != expected_dest or _number(dest.get('amount')) != credit_n or _number(dest.get('fee') or '0') != 0:
            return False
        if event['kind'] == 'deposit':
            return (detail.get('type') == 'receive' and detail.get('order_id_present') is False
                    and source.get('account_type') == 'revolut' and source.get('currency') == expected_dest
                    and _number(source.get('amount')) == credit_n and _number(source.get('fee') or '0') == 0 and not fees)
        debit, debit_n = debits[0]
        expected_source = debit['asset'].split(':', 1)[1]
        if any(p.get('asset') != debit['asset'] or n >= 0 for p, n in fee_amounts):
            return False
        fee = -sum((n for _, n in fee_amounts), Decimal(0))
        if (detail.get('type') != 'buy' or source.get('account_type') != 'revolut_x'
                or source.get('currency') != expected_source or _number(source.get('amount')) != -debit_n + fee
                or _number(source.get('fee') or '0') != fee):
            return False
        if fee and source.get('fee_currency') != expected_source:
            return False
        if event['kind'] == 'fx':
            return detail.get('order_id_present') is False and not fees and credit['asset'].startswith('cash:')
        if event['kind'] == 'buy':
            return detail.get('order_id_present') is True and credit['asset'].startswith('revx:')
    except (InvalidOperation, KeyError, TypeError, ValueError, ArithmeticError):
        return False
    return False


def match_observations(journal, observations):
    """Every extra reference must uniquely match one reviewed CSV event."""
    try:
        rows = {r['reference']: r for r in observations}
        if len(rows) != len(observations):
            return False
        events = journal.get('events', [])
        direct = {e['external_id'].removesuffix(':buy') for e in events
                  if e.get('source') == 'revolut_x' and e.get('scope') == 'revx:book'
                  and e.get('kind') == 'buy' and e['external_id'].endswith(':buy')}
        csv_events = [e for e in events if e.get('source') == 'revolut_x_csv' and e.get('scope') == 'revx:book']
        if not csv_events or not direct.issubset(rows):
            return False
        used = set()
        for ref in rows.keys() - direct:
            candidates = [i for i, event in enumerate(csv_events) if _matches(event, rows[ref])]
            if len(candidates) != 1 or candidates[0] in used:
                return False
            used.add(candidates[0])
        return True
    except (TypeError, KeyError, ValueError):
        return False
