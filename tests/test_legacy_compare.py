"""Read-only, deliberately conservative migration comparison."""
from tempfile import TemporaryDirectory
import unittest
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.legacy_compare import compare
from test_revolut_csv import TRADES, ASSETS, AC, evt, leg
from test_nordnet_csv import export, BUY, DEPOSIT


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

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(InvalidJournal):compare([TRADES],'other','UTC',self.book.snapshot(True))
        with self.assertRaises(InvalidJournal):compare([TRADES],'revolut','wrong',self.book.snapshot(True))
