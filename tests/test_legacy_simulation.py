"""No production writes: simulate on synthetic events and read-only FX evidence."""
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
import json
import sqlite3
import unittest
from unittest.mock import patch
import custom_components.my_portfolio.legacy_simulation as sim_module
from custom_components.my_portfolio.ledger import Ledger
from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key
from custom_components.my_portfolio.legacy_simulation import simulate
from custom_components.my_portfolio.revolut_csv import preview
from test_revolut_csv import TRADES, BANK_SEK, BANK_USD, ASSETS, AC, evt, leg

NOW=datetime(2026,1,1,tzinfo=timezone.utc)
EXTRA=TRADES+"2020-01-03T10:00:00Z,ALT,BUY - MARKET,1,USD 5,USD 5.50,USD,0.1\n"

class SimulationTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.book=Ledger(tmp.name);self.fx=HistoricalFX(tmp.name)
        events=[evt('a','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','20')]),
                evt('b','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','30')]),
                evt('c','buy','2020-01-02T10:00:00+00:00',[leg('pp:security','2'),leg('cash:USD','-30'),leg('cash:USD','-1','fee')])]
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':events})
        journal=self.book.snapshot(True)
        self.fx.confirm_flow(journal,event_key(next(e for e in journal['events'] if e['external_id']=='a')),'201','test')
        self.fx.confirm_flow(journal,event_key(next(e for e in journal['events'] if e['external_id']=='b')),'303','test')
        buy=next(e for e in journal['events'] if e['kind']=='buy')
        with sqlite3.connect(self.fx.path) as db:
            db.execute('INSERT INTO evidence VALUES (?,?)',(event_key(buy),json.dumps({'rate':'10.1','source':'test','method':'prior_observed_reference','observed_at':'2020-01-02T09:59:45+00:00','received_at':'2020-01-02T09:59:45+00:00'})))
        args=(self.book,[EXTRA],'Europe/Stockholm',{}, {'DEMO':{'equity:XNAS:DEMO'},'ALT':{'equity:XNAS:ALT'}},journal)
        result=preview(*args,now=NOW)
        preview(*args,token=result['preview_token'],reviewed=True,now=NOW)

    def test_simulation_is_read_only_and_exposes_fee_basis_gap(self):
        journal=self.book.snapshot(True)
        with sqlite3.connect(self.fx.path) as db:
            before=(db.execute('SELECT * FROM evidence').fetchall(),db.execute('SELECT * FROM external_flow').fetchall())
        result=simulate([EXTRA,BANK_SEK,BANK_USD],'Europe/Stockholm',journal,self.fx.path,NOW)
        self.assertTrue(result['simulated']);self.assertTrue(result['read_only']);self.assertFalse(result['can_apply'])
        self.assertTrue(result['balances_unchanged']);self.assertEqual(len(result['changes']),3)
        self.assertIn('fee_excluded_basis_changed',result['blockers'])
        self.assertIn('fee_provenance_requires_review',result['blockers'])
        self.assertIn('fx_alias_and_atomicity_not_implemented',result['blockers'])
        self.assertEqual(self.book.snapshot(True),journal)
        with sqlite3.connect(self.fx.path) as db:
            self.assertEqual(before,(db.execute('SELECT * FROM evidence').fetchall(),db.execute('SELECT * FROM external_flow').fetchall()))

    def test_fx_observed_after_proposed_time_is_not_carried(self):
        statement=EXTRA.replace('2020-01-02T10:00:15.123Z','2020-01-02T09:59:30.000Z')
        result=simulate([statement],'Europe/Stockholm',self.book.snapshot(True),self.fx.path,NOW)
        self.assertTrue(result['simulated'])
        self.assertIn('fx_reference_incompatible',result['blockers'])
        # Matched cash funding can supply a cost basis independently, but the
        # incompatible market reference still blocks replacement.
        self.assertNotIn('cost_basis_unavailable',result['blockers'])
        self.assertFalse(result['can_apply'])

    def test_negative_intermediate_cash_is_reported(self):
        statement=(EXTRA.replace('2020-01-02T09:00:00.123Z','2020-01-02T10:30:00.123Z')
                        .replace('2020-01-02T09:05:00.123Z','2020-01-02T10:35:00.123Z'))
        result=simulate([statement],'Europe/Stockholm',self.book.snapshot(True),self.fx.path,NOW)
        self.assertTrue(result['simulated'])
        self.assertIn('negative_intermediate_balance',result['blockers'])
        self.assertFalse(result['can_apply'])

    def test_booked_broker_row_in_another_account_fails_closed(self):
        import copy
        journal=copy.deepcopy(self.book.snapshot(True))
        extra=next(e for e in journal['events'] if e['source']=='revolut_trading_csv')
        extra['scope']='pp:other'
        for p in extra['postings']:p['account']='pp:other'
        journal['accounts'].append({'id':'pp:other','name':AC['name']})
        result=simulate([EXTRA],'Europe/Stockholm',journal,self.fx.path,NOW)
        self.assertFalse(result['simulated']);self.assertIn('booked_rows_other_account',result['blockers'])

    def test_unknown_account_event_blocks_simulation(self):
        import copy
        journal=copy.deepcopy(self.book.snapshot(True))
        event=copy.deepcopy(journal['events'][-1]);event['source']='manual';event['external_id']='unreviewed'
        journal['events'].append(event)
        result=simulate([EXTRA],'Europe/Stockholm',journal,self.fx.path,NOW)
        self.assertFalse(result['simulated']);self.assertIn('unsupported_account_history',result['blockers'])
        self.assertFalse(result['can_apply'])

    def test_fx_change_between_reads_stops_simulation(self):
        import copy
        journal=self.book.snapshot(True)
        target=event_key(next(e for e in journal['events'] if e['source']=='portfolio_performance' and e['kind']=='buy'))
        original=sim_module._fx_status
        def changed(path,keys):
            value=copy.deepcopy(original(path,keys))
            value[target]['market_reference']=False
            value[target]['market']=None
            return value
        with patch.object(sim_module,'_fx_status',side_effect=changed):
            result=simulate([EXTRA],'Europe/Stockholm',journal,self.fx.path,NOW)
        self.assertFalse(result['simulated']);self.assertIn('fx_changed_during_simulation',result['blockers'])
        self.assertEqual(self.book.snapshot(True),journal)

    def test_invalid_fx_value_fails_closed_without_writes(self):
        journal=self.book.snapshot(True)
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            broken=HistoricalFX(directory)
            buy=next(e for e in journal['events'] if e['source']=='portfolio_performance' and e['kind']=='buy')
            with sqlite3.connect(broken.path) as db:
                db.execute('INSERT INTO evidence VALUES (?,?)',(event_key(buy),json.dumps({'rate':'NaN'})))
            result=simulate([EXTRA],'Europe/Stockholm',journal,broken.path,NOW)
            self.assertFalse(result['simulated']);self.assertIn('fx_evidence_invalid',result['blockers'])
            self.assertFalse(result['can_apply'])
        self.assertEqual(self.book.snapshot(True),journal)

    def test_missing_statement_or_fx_fails_closed(self):
        journal=self.book.snapshot(True)
        blocked=simulate([TRADES.replace('USD 31','USD 32')],'UTC',journal,self.fx.path,NOW)
        self.assertFalse(blocked['simulated']);self.assertFalse(blocked['can_apply'])
        self.assertIn('legacy_matches_incomplete',blocked['blockers'])
        blocked=simulate([EXTRA],'UTC',journal,self.fx.path.parent/'missing.sqlite',NOW)
        self.assertFalse(blocked['simulated']);self.assertIn('fx_store_unavailable',blocked['blockers'])

if __name__=='__main__':unittest.main()
