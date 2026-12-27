"""Read-only, deliberately conservative migration comparison."""
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
import sqlite3
import json
import unittest
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.legacy_compare import compare
from custom_components.my_portfolio.nordnet_csv import preview as nordnet_preview
from custom_components.my_portfolio.revolut_csv import preview as revolut_preview, parse_files, trade_rows
from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key
from test_revolut_csv import TRADES, BANK_SEK, BANK_USD, ASSETS, AC, evt, leg
from test_nordnet_csv import export, BUY, DEPOSIT, ISIN, MID


class LegacyCompareTest(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory();self.addCleanup(d.cleanup);self.book=Ledger(d.name)

    def test_revolut_candidates_and_no_mutation(self):
        events=[evt('a','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','20')]),
                evt('b','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','30')]),
                evt('c','buy','2020-01-02T10:00:00+00:00',[leg('pp:security','2'),leg('cash:USD','-30'),leg('cash:USD','-1','fee')])]
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':events})
        before=self.book.snapshot(True)
        result=compare([TRADES],'revolut','Europe/Stockholm',before)
        self.assertEqual(result['counts']['candidate'],3)
        self.assertEqual(result['broker_unmatched'],0)
        self.assertTrue(result['read_only']);self.assertFalse(result['can_replace'])
        self.assertTrue(next(x for x in result['rows'] if x['kind']=='buy')['separate_fee'])
        self.assertIsNone(next(x for x in result['rows'] if x['kind']=='buy')['fees_match'])
        self.assertEqual(self.book.snapshot(True),before)
        missing=compare([TRADES.replace('USD 31','USD 32')],'revolut','Europe/Stockholm',before)
        self.assertEqual(missing['counts']['unmatched'],1)

    def test_fx_and_bank_comparison_reads_existing_evidence_without_writes(self):
        events=[evt('a','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','20')]),
                evt('b','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','30')]),
                evt('c','buy','2020-01-02T10:00:00+00:00',[leg('pp:security','2'),leg('cash:USD','-30'),leg('cash:USD','-1','fee')])]
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':events})
        journal=self.book.snapshot(True)
        fx=HistoricalFX(self.book.path.parent)
        deposit=next(e for e in journal['events'] if e['external_id']=='a')
        fx.confirm_flow(journal,event_key(deposit),'201','test evidence')
        buy=next(e for e in journal['events'] if e['kind']=='buy')
        with sqlite3.connect(fx.path) as db:
            db.execute('INSERT INTO evidence VALUES (?,?)',(event_key(buy),json.dumps({'rate':'10.1','source':'test','observed_at':'2020-01-02T09:00:00+00:00'})))
            before=(db.execute('SELECT count(*) FROM evidence').fetchone()[0],db.execute('SELECT count(*) FROM external_flow').fetchone()[0])
        result=compare([TRADES,BANK_SEK,BANK_USD],'revolut','Europe/Stockholm',journal,fx.path)
        self.assertTrue(result['fx_evidence_available']);self.assertFalse(result['cross_store_atomic'])
        row=next(r for r in result['rows'] if r['amount']=='20')
        self.assertEqual(row['fx_evidence']['external']['sek_amount'],'201')
        self.assertEqual(row['bank_match']['sek_amount'],'201.00')
        self.assertTrue(row['bank_matches_existing'])
        purchase=next(r for r in result['rows'] if r['kind']=='buy')
        self.assertTrue(purchase['fx_evidence']['market_reference'])
        self.assertEqual(purchase['fx_evidence']['market']['rate'],'10.1')
        with sqlite3.connect(fx.path) as db:
            self.assertEqual(before,(db.execute('SELECT count(*) FROM evidence').fetchone()[0],db.execute('SELECT count(*) FROM external_flow').fetchone()[0]))
        self.assertEqual(journal,self.book.snapshot(True))
        unknown=compare([TRADES],'revolut','UTC',journal,fx.path.parent/'missing.sqlite')
        self.assertFalse(unknown['fx_evidence_available'])
        self.assertTrue(all(r['fx_evidence'] is None for r in unknown['rows']))

    def test_competing_rows_are_ambiguous(self):
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':[
            evt('a','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','20')]),
            evt('b','deposit','2020-01-01T23:01:00+00:00',[leg('cash:USD','20')])]})
        result=compare([TRADES],'revolut','Europe/Stockholm',self.book.snapshot(True))
        self.assertEqual(result['counts']['ambiguous'],2)
        self.assertEqual(result['counts']['candidate'],0)

    def test_nordnet_checks_name_day_cash_and_quantity(self):
        assets=[{'id':'cash:SEK','name':'SEK','kind':'cash','symbol':'SEK'},
                {'id':'pp:demo','name':'Demo','kind':'equity','symbol':'DEMO'}]
        events=[evt('a','deposit','2025-01-01T23:00:00+00:00',[leg('cash:SEK','250')]),
                evt('b','buy','2025-01-02T23:00:00+00:00',[leg('cash:SEK','-200.01'),leg('cash:SEK','-3','fee'),leg('pp:demo','2')])]
        self.book.import_batch({'accounts':[AC],'assets':assets,'events':events})
        before=self.book.snapshot(True)
        result=compare([export(BUY,DEPOSIT)],'nordnet','Europe/Stockholm',before)
        self.assertEqual(result['counts']['candidate'],2)
        self.assertTrue(next(x for x in result['rows'] if x['kind']=='buy')['fees_match'])
        self.assertIn('identity_not_verified',result['limitations'])
        self.assertEqual(self.book.snapshot(True),before)
        with self.assertRaises(InvalidJournal):compare([export(BUY)],'nordnet','UTC',before)

    def test_broker_row_without_pp_candidate_may_already_be_booked(self):
        events=[evt('a','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','20')]),
                evt('b','deposit','2020-01-01T23:00:00+00:00',[leg('cash:USD','30')]),
                evt('c','buy','2020-01-02T10:00:00+00:00',[leg('pp:security','2'),leg('cash:USD','-30'),leg('cash:USD','-1','fee')])]
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':events})
        extra=TRADES+"2020-01-03T10:00:00Z,DEMO,BUY - MARKET,1,USD 5,USD 5.50,USD,0.1\n"
        journal=self.book.snapshot(True)
        args=(self.book,[extra],'Europe/Stockholm',{}, {'DEMO':{MID}},journal)
        p=revolut_preview(*args,now=datetime(2026,1,1,tzinfo=timezone.utc))
        revolut_preview(*args,token=p['preview_token'],reviewed=True,now=datetime(2026,1,1,tzinfo=timezone.utc))
        journal=self.book.snapshot(True)
        result=compare([extra],'revolut','Europe/Stockholm',journal)
        self.assertEqual(result['counts']['candidate'],3)
        self.assertEqual(result['broker_unmatched'],1)
        self.assertEqual(len(result['file_rows']),1)
        self.assertEqual(result['file_rows'][0]['status'],'booked')
        self.assertEqual(result['file_rows'][0]['account'],AC['name'])
        self.assertEqual(journal,self.book.snapshot(True))

    def test_already_booked_row_that_also_matches_pp_is_conflict(self):
        import copy
        self.book.import_batch({'accounts':[AC],'assets':ASSETS,'events':[
            evt('a','buy','2020-01-02T10:00:00+00:00',[leg('pp:security','2'),leg('cash:USD','-30'),leg('cash:USD','-1','fee')])]})
        journal=self.book.snapshot(True)
        broker=next(t for t in trade_rows(parse_files([TRADES])[0]) if t['kind']=='buy')
        duplicate=copy.deepcopy(journal['events'][0]);duplicate['source']='revolut_trading_csv'
        duplicate['external_id']=broker['ref'];duplicate['at']=broker['at'].isoformat()
        journal['events'].append(duplicate)
        result=compare([TRADES],'revolut','UTC',journal)
        self.assertEqual(result['counts']['conflict'],1)
        self.assertEqual(next(r for r in result['rows'] if r['kind']=='buy')['broker_journal_status'],'booked')
        self.assertTrue(any(r['pp_candidate'] and r['status']=='booked' for r in result['file_rows']))

    def test_nordnet_booked_reference_survives_ticker_mapping_and_reversal_warning(self):
        files=[export(BUY,DEPOSIT)];journal=self.book.snapshot(True)
        args=(self.book,files,{ISIN:MID},{'DEMO':{MID}},journal)
        p=nordnet_preview(*args)
        nordnet_preview(*args,token=p['preview_token'],reviewed=True)
        journal=self.book.snapshot(True)
        result=compare(files,'nordnet','Europe/Stockholm',journal)
        self.assertEqual([r['status'] for r in result['file_rows']],['booked','booked'])
        import copy
        altered=copy.deepcopy(journal)
        altered['events'].append({'kind':'reversal','reverses':event_key(journal['events'][0]),'source':'manual','scope':'manual','external_id':'example','at':'2025-01-08T00:00:00+00:00','postings':[]})
        result=compare(files,'nordnet','Europe/Stockholm',altered)
        self.assertIn('reversed',[r['status'] for r in result['file_rows']])

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(InvalidJournal):compare([TRADES],'other','UTC',self.book.snapshot(True))
        with self.assertRaises(InvalidJournal):compare([TRADES],'revolut','wrong',self.book.snapshot(True))
