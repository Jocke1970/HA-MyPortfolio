"""Read-only in-memory assessment; deliberately cannot apply journal changes."""
from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, localcontext
from zoneinfo import ZoneInfo

from .cost_basis import positions
from .historical_fx import event_key
from .ledger import InvalidJournal
from .legacy_compare import compare, _fx_status, _revolut_rows


def _decimal(value):
    return None if value is None else str(value.normalize())


def _basis(position):
    if position is None:
        return None
    last=position['series'][-1] if position['series'] else {}
    return {'quantity':_decimal(position['quantity']),
            'costs':{k:_decimal(v) for k,v in position['costs'].items()},
            'excluding_fees':last.get('average_ex_fees',{}),
            'market_fx':position['market_fx']}


def _balance(events):
    values=Counter()
    for e in events:
        for p in e['postings']:
            values[(p['account'],p['asset'])]+=Decimal(p['amount'])
    return {k:v for k,v in values.items() if v}


def _reference_usable(reference, event_at):
    """The proposed time must not precede the observed/received FX reference."""
    try:
        observed=datetime.fromisoformat(reference['observed_at'])
        if observed.utcoffset() is None or event_at.utcoffset() is None:
            return False
        method=reference.get('method')
        if method=='prior_observed_reference':
            received=datetime.fromisoformat(reference['received_at'])
            return (received.utcoffset() is not None and observed<=received<=event_at
                    and event_at-observed<=timedelta(hours=1))
        if method=='reviewed_historical_reference':
            return observed<=event_at and event_at-observed<=timedelta(days=4)
        return False
    except (ValueError,TypeError,KeyError):
        return False


def simulate(files, timezone_name, journal, fx_path, now):
    """Simulate one Revolut account; no writes, no migration token and no apply."""
    if timezone_name not in ('Europe/Stockholm','UTC') or now.utcoffset() is None:
        raise InvalidJournal('Invalid simulation')
    with localcontext() as ctx:
        ctx.prec=80
        comparison=compare(files,'revolut',timezone_name,journal,fx_path)
        events=journal['events']
        if len(events)>5000:
            raise InvalidJournal('Simulation row limit exceeded')
        legacy=[e for e in events if e.get('source')=='portfolio_performance' and e.get('scope','').startswith('pp:')]
        scopes={e['scope'] for e in legacy}
        issues=[]
        if len(scopes)!=1 or not legacy:issues.append('one_legacy_account_required')
        if any(r['status']!='candidate' for r in comparison['rows']):issues.append('legacy_matches_incomplete')
        if any(r['status']!='booked' for r in comparison['file_rows']):issues.append('statement_rows_not_booked')
        if comparison['counts']['conflict'] or comparison['counts']['ambiguous']:issues.append('ambiguous_or_duplicate')
        if not comparison['fx_evidence_available']:issues.append('fx_store_unavailable')
        if any(e.get('kind')=='reversal' for e in events):issues.append('reversal_requires_review')
        if issues:
            return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':sorted(set(issues))}
        scope=next(iter(scopes))
        account_events=[e for e in events if any(p.get('account')==scope for p in e.get('postings',[]))]
        if any(e.get('source') not in ('portfolio_performance','revolut_trading_csv')
               or e.get('scope')!=scope or e.get('kind') not in ('buy','sell','deposit','withdrawal')
               or any(p.get('account')!=scope for p in e['postings']) for e in account_events):
            return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['unsupported_account_history']}
        if any(datetime.fromisoformat(e['at'])>now for e in account_events):
            return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['future_account_event']}
        source=_revolut_rows(files,ZoneInfo(timezone_name))
        source_by_time={y['at'].isoformat():y for y in source}
        replacement={}
        changes=[]
        for e,row in zip(legacy,comparison['rows']):
            y=source_by_time.get(row.get('broker_at'))
            if not y or y['at']>now:
                raise InvalidJournal('Simulation source changed or future transaction')
            candidate={**deepcopy(e),'source':'revolut_trading_csv','external_id':y['ref'],'at':y['at'].isoformat()}
            old_key,new_key=event_key(e),event_key(candidate)
            if new_key in {item[0] for item in replacement.values()} or any(event_key(x)==new_key for x in events):
                raise InvalidJournal('Simulation identity conflict')
            replacement[old_key]=(new_key,candidate)
            changes.append({'kind':e['kind'],'symbol':row['symbol'],'old_at':e['at'],'broker_at':y['at'].isoformat(),
                            'net_amount':row['amount'],'currency':'USD','quantity':row['quantity'],
                            'fee_from_pp':row['pp_fee'],'fee_independently_verified':False,
                            'market_fx_attached':bool((row['fx_evidence'] or {}).get('market_reference')),
                            'external_flow_attached':bool((row['fx_evidence'] or {}).get('external_flow')),
                            'bank_matches_existing':row.get('bank_matches_existing')})
        migrated_refs={item[1]['external_id'] for item in replacement.values()}
        for y in source:
            if y['ref'] in migrated_refs:
                continue
            hits=[e for e in events if e.get('source')=='revolut_trading_csv' and e.get('external_id')==y['ref']]
            if len(hits)!=1 or hits[0].get('scope')!=scope:
                return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['booked_rows_other_account']}
        all_keys=[event_key(e) for e in events]+[v[0] for v in replacement.values()]
        fx=_fx_status(fx_path,all_keys)
        if fx is None:
            return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['fx_store_unavailable']}
        if any(row['fx_evidence']!=fx.get(event_key(e)) for e,row in zip(legacy,comparison['rows'])):
            return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['fx_changed_during_simulation']}
        original={'market':{},'external':{}}
        for key,data in fx.items():
            try:
                for category,field in (('market','rate'),('external','sek_amount')):
                    item=data[category]
                    if item is None:continue
                    value=Decimal(str(item[field]))
                    if not value.is_finite() or value<=0:raise ValueError('Invalid FX evidence')
                    original[category][key]=item
            except (KeyError,ValueError,TypeError,InvalidOperation):
                return {'schema':1,'read_only':True,'can_apply':False,'simulated':False,'blockers':['fx_evidence_invalid']}
        projected_fx=deepcopy(original)
        for old,(new,candidate) in replacement.items():
            for k in ('market','external'):
                if old in original[k]:
                    if new in original[k] and original[k][new]!=original[k][old]:issues.append('fx_identity_conflict')
                    if k=='market' and not _reference_usable(original[k][old],datetime.fromisoformat(candidate['at'])):
                        issues.append('fx_reference_incompatible')
                        continue
                    projected_fx[k][new]=deepcopy(original[k][old])
        projected=deepcopy(journal)
        projected['events']=[replacement.get(event_key(e),(None,deepcopy(e)))[1] for e in events]
        projected['events'].sort(key=lambda e:(datetime.fromisoformat(e['at']),event_key(e)))
        same_balance=_balance(events)==_balance(projected['events'])
        running=Counter();seen_times=set();negative_timeline=False
        for e in projected['events']:
            entries=[p for p in e['postings'] if p['account']==scope]
            if not entries:continue
            at=datetime.fromisoformat(e['at'])
            if at in seen_times:issues.append('simultaneous_events_require_review')
            seen_times.add(at)
            for p in entries:running[p['asset']]+=Decimal(p['amount'])
            if any(amount<0 for amount in running.values()):negative_timeline=True
        if negative_timeline:issues.append('negative_intermediate_balance')
        before=positions(journal,now,original)
        after=positions(projected,now,projected_fx)
        asset_names={a['id']:a['symbol'] for a in journal['assets']}
        keys=sorted(k for k in set(before)|set(after) if k[0]==scope)
        bases=[]
        for key in keys:
            b,a=_basis(before.get(key)),_basis(after.get(key))
            if b is None or a is None or b['quantity']!=a['quantity'] or b['costs']!=a['costs']:
                issues.append('cost_basis_changed')
            if b is None or a is None or any(v is None for v in b['costs'].values()) or any(v is None for v in a['costs'].values()):
                issues.append('cost_basis_unavailable')
            if b is not None and a is not None and b['excluding_fees']!=a['excluding_fees']:
                issues.append('fee_excluded_basis_changed')
            bases.append({'symbol':asset_names.get(key[1],key[1]),'before':b,'after':a})
        # Absence of a basis is not evidence that the basis was preserved.
        expected_assets={b['asset'] for b in journal.get('balances',[]) if b['account']==scope
                         and Decimal(b['amount'])>0 and b['asset'] in asset_names
                         and any(a['id']==b['asset'] and a['kind']=='equity' for a in journal['assets'])}
        if expected_assets!={k[1] for k in keys}:issues.append('cost_basis_unavailable')
        if not same_balance:issues.append('balance_changed')
        if any(c['fee_from_pp'] and Decimal(c['fee_from_pp'])>0 for c in changes):issues.append('fee_provenance_requires_review')
        if any(c['external_flow_attached'] and c['bank_matches_existing'] is False for c in changes):issues.append('bank_evidence_conflict')
        if any(c['external_flow_attached'] and c['bank_matches_existing'] is None for c in changes):issues.append('bank_evidence_requires_review')
        # FX aliasing here is hypothetical. Production replacement remains disabled.
        issues.extend(['fx_alias_and_atomicity_not_implemented','replacement_not_implemented'])
        return {'schema':1,'read_only':True,'can_apply':False,'simulated':True,'account':next(a['name'] for a in journal['accounts'] if a['id']==scope),
                'changes':changes,'balances_unchanged':same_balance,'bases':bases,'blockers':sorted(set(issues)),
                'fx_assumption':'hypothetical_alias_to_existing_evidence','cross_store_atomic':False}
