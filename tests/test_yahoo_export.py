import csv
from io import StringIO
from decimal import Decimal
from unittest import TestCase
from custom_components.my_portfolio.yahoo_export import preview,csv_text,HEADER
from custom_components.my_portfolio.ledger import InvalidJournal

class YahooExportTest(TestCase):
    def setUp(self):
        self.j={'assets':[{'id':'cash:SEK','kind':'cash','symbol':'SEK'},{'id':'revx:SOL','kind':'crypto','symbol':'SOL','name':'Solana'}],
                'balances':[{'account':'revx:book','asset':'revx:SOL','amount':'0.15'}],
                'events':[{'kind':'buy','at':'2026-12-05T20:37:00+00:00','postings':[{'account':'revx:book','asset':'cash:SEK','amount':'-120','role':'principal'},{'account':'revx:book','asset':'revx:SOL','amount':'0.20','role':'principal'},{'account':'revx:book','asset':'revx:SOL','amount':'-0.05','role':'fee'}]}]}
        self.balances=[{'currency':'SOL','total':'0.15'}];self.status={'balance_stale':False}
        self.map={'revx:book|revx:SOL':{'symbol':'SOL-SEK','currency':'SEK'}}
    def test_exact_fee_basis_and_csv_format(self):
        p=preview(self.j,self.map,self.balances,self.status); self.assertTrue(p['complete'])
        row=list(csv.DictReader(StringIO(csv_text(p))))[0]
        self.assertEqual(list(row),list(HEADER));self.assertEqual(row['Trade Date'],'20261205');self.assertEqual(row['Quantity'],'0.15')
        self.assertAlmostEqual(Decimal(row['Purchase Price'])*Decimal(row['Quantity'])+Decimal(row['Commission']),Decimal('120'),places=9)
        self.assertEqual(row['Transaction Type'],'BUY')
    def test_missing_mapping_currency_and_sales_fail_closed(self):
        self.assertFalse(preview(self.j,{},self.balances,self.status)['complete'])
        with self.assertRaises(InvalidJournal):csv_text(preview(self.j,{},self.balances,self.status))
        self.map['revx:book|revx:SOL']['currency']='USD'
        self.assertFalse(preview(self.j,self.map,self.balances,self.status)['complete'])
        self.map['revx:book|revx:SOL']['symbol']='=DANGEROUS'
        self.assertIn('symbol_required',preview(self.j,self.map,self.balances,self.status)['items'][0]['reasons'])
        self.map['revx:book|revx:SOL']={'symbol':'SOL-SEK','currency':'SEK'}
        self.j['events'].append({'kind':'sell','at':'2026-12-06T00:00:00+00:00','postings':[{'account':'revx:book','asset':'revx:SOL','amount':'-0.01','role':'principal'}]})
        self.assertIn('unsupported_history',preview(self.j,self.map,self.balances,self.status)['items'][0]['reasons'])

    def test_unreconciled_broker_is_blocked(self):
        self.assertFalse(preview(self.j,self.map,None,self.status)['complete'])
        self.assertFalse(preview(self.j,self.map,[{'currency':'SOL','total':'1'}],self.status)['complete'])
        self.assertFalse(preview(self.j,self.map,self.balances,{'balance_stale':True})['complete'])
