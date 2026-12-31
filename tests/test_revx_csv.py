import unittest
from tempfile import TemporaryDirectory
from decimal import Decimal
from datetime import datetime, timezone
from custom_components.my_portfolio.cost_basis import positions
from custom_components.my_portfolio.dashboard import build_dashboard
from custom_components.my_portfolio.ledger import InvalidJournal
from custom_components.my_portfolio.ledger import Ledger
from custom_components.my_portfolio.revx_csv import preview, import_purchase

X = '''Symbol,Type,Quantity,Price,Value,Fees,Date
SEK,Other,,,800.00 SEK,0.00 SEK,"15 Dec 2026, 12:00:00"
SEK,Buy,,,740.00 SEK,0.00 SEK,"15 Dec 2026, 12:01:00"
USD,Sell,,,$70.00,0.00 SEK,"15 Dec 2026, 12:01:00"
SOL,Buy - Revolut X,0.8,$60.00,$48.00,$0.05,"15 Dec 2026, 12:01:00"
'''
B = '''Typ,Produkt,Startdatum,Slutfört datum,Beskrivning,Belopp,Avgift,Valuta,State,Saldo
REVX_TRANSFER,Check,2026-12-15 12:00:00,2026-12-15 12:00:00,SEK → Revolut X,-800.00,0.00,SEK,KLAR,6.11
'''

class StatementPreviewTest(unittest.TestCase):
    def test_matching_transfer_and_order_are_read_only(self):
        result = preview([X, B], 'Europe/Stockholm')
        self.assertTrue(result['read_only'])
        self.assertFalse(result['bookable'])
        self.assertEqual(len(result['rows']), 4)
        self.assertTrue(result['rows'][0]['bank_transfer_match'])
        self.assertEqual(result['rows'][-1]['value'], {'amount':'48.00', 'currency':'USD'})
        self.assertEqual(result['rows'][-1]['fee'], {'amount':'0.05', 'currency':'USD'})
        self.assertEqual(result['rows'][-1]['indicative_total'], {'amount':'48.05', 'currency':'USD'})

    def test_absent_or_ambiguous_evidence_is_not_matched(self):
        self.assertFalse(preview([X], 'UTC')['rows'][0]['bank_transfer_match'])
        self.assertFalse(preview([X, B, B], 'Europe/Stockholm')['rows'][0]['bank_transfer_match'])
        with self.assertRaises(InvalidJournal):
            preview([X.replace('$48.00', 'unknown')], 'UTC')

    def test_booking_cash_conversion_and_purchase_is_idempotent(self):
        with TemporaryDirectory() as tmp:
            ledger=Ledger(tmp)
            account={'id':'revx:book','name':'Revolut X'}
            assets=[{'id':'cash:SEK','name':'SEK','symbol':'SEK','kind':'cash'},
                    {'id':'revx:SOL','name':'Solana','symbol':'SOL','kind':'crypto','market_id':'crypto:solana'}]
            def post(asset, amount): return {'account':'revx:book','asset':asset,'amount':amount}
            events=[{'source':'revolut_x','scope':'revx:book','external_id':'old:funding','kind':'deposit','at':'2026-12-01T10:00:00+00:00','postings':[post('cash:SEK','100')]},
                    {'source':'revolut_x','scope':'revx:book','external_id':'old:buy','kind':'buy','at':'2026-12-01T10:00:00+00:00','postings':[post('cash:SEK','-100'),post('revx:SOL','0.2')]}]
            ledger.import_batch({'accounts':[account],'assets':assets,'events':events})
            balances=[{'currency':'SOL','total':'1.0'}, {'currency':'SEK','total':'60'}, {'currency':'USD','total':'21.95'}]
            def run(total='48.05', token=None, reviewed=False):
                return import_purchase(ledger,[X,B],'Europe/Stockholm',balances,{'balance_stale':False},total,token,reviewed)
            p=run()
            self.assertEqual(p['new_count'],3)
            self.assertEqual(ledger.snapshot()['event_count'],2)
            with self.assertRaises(InvalidJournal): run('48.05',p['preview_token'])
            self.assertEqual(run('48.05',p['preview_token'],True)['new_count'],3)
            self.assertEqual(run()['duplicate_count'],3)
            actual={r['asset']:Decimal(r['amount']) for r in ledger.snapshot()['balances']}
            self.assertEqual(actual['revx:SOL'],Decimal('1'))
            self.assertEqual(actual['cash:USD'],Decimal('21.95'))
            self.assertEqual(actual['cash:SEK'],Decimal('60'))
            basis=positions(ledger.snapshot(include_events=True),datetime(2026,12,16,tzinfo=timezone.utc))
            self.assertAlmostEqual(basis[('revx:book','revx:SOL')]['costs']['SEK'],Decimal('607.957142857142857'))
            journal=ledger.snapshot(include_events=True)
            status={'balance_stale':False,'history_stale':False,'history_complete':True,'detail_complete':True}
            inbox={'unique_transactions':1,'references_with_revisions':0}
            dashboard=build_dashboard(balances,status,[],datetime(2026,12,16,tzinfo=timezone.utc),inbox,journal['event_count'],journal)
            self.assertTrue(dashboard['performance_summary']['SEK']['scope_complete'])
            self.assertEqual(Decimal(dashboard['performance_summary']['SEK']['net_invested']),Decimal('900'))
            inbox['unique_transactions']=2
            dashboard=build_dashboard(balances,status,[],datetime(2026,12,16,tzinfo=timezone.utc),inbox,journal['event_count'],journal)
            self.assertFalse(dashboard['performance_summary']['SEK']['scope_complete'])
            with self.assertRaises(InvalidJournal): run('49.00')
            with self.assertRaises(InvalidJournal):
                import_purchase(ledger,[X,B],'Europe/Stockholm',balances,{'balance_stale':True},'48.05')

if __name__ == '__main__':
    unittest.main()
