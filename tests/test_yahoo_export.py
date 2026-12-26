import csv
from io import StringIO
from decimal import Decimal
from unittest import TestCase
from custom_components.my_portfolio.yahoo_export import preview,csv_text,HEADER
from custom_components.my_portfolio.ledger import InvalidJournal
from custom_components.my_portfolio.historical_fx import event_key

class YahooExportTest(TestCase):
    def setUp(self):
        self.j={'assets':[{'id':'cash:SEK','kind':'cash','symbol':'SEK'},{'id':'revx:SOL','kind':'crypto','symbol':'SOL','name':'Solana'}],
                'balances':[{'account':'revx:book','asset':'revx:SOL','amount':'0.15'}],
                'events':[{'source':'revolut_x','scope':'revx:book','external_id':'synthetic-buy','kind':'buy','at':'2026-12-05T20:37:00+00:00','postings':[{'account':'revx:book','asset':'cash:SEK','amount':'-120','role':'principal'},{'account':'revx:book','asset':'revx:SOL','amount':'0.20','role':'principal'},{'account':'revx:book','asset':'revx:SOL','amount':'-0.05','role':'fee'}]}]}
        self.balances=[{'currency':'SOL','total':'0.15'}];self.status={'balance_stale':False}
        self.map={'revx:book|revx:SOL':{'symbol':'DEMO-SEK','currency':'SEK'}}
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
        self.map['revx:book|revx:SOL']={'symbol':'DEMO-SEK','currency':'SEK'}
        self.j['events'].append({'kind':'sell','at':'2026-12-06T00:00:00+00:00','postings':[{'account':'revx:book','asset':'revx:SOL','amount':'-0.01','role':'principal'}]})
        self.assertIn('unsupported_history',preview(self.j,self.map,self.balances,self.status)['items'][0]['reasons'])

    def test_unreconciled_broker_is_blocked(self):
        self.assertFalse(preview(self.j,self.map,None,self.status)['complete'])
        self.assertFalse(preview(self.j,self.map,[{'currency':'SOL','total':'1'}],self.status)['complete'])
        self.assertFalse(preview(self.j,self.map,self.balances,{'balance_stale':True})['complete'])

    def test_usd_historical_reference_is_estimated_and_missing_is_blocked(self):
        mapping={'revx:book|revx:SOL':{'symbol':'SOL-USD','currency':'USD'}}
        missing=preview(self.j,mapping,self.balances,self.status)
        self.assertIn('historical_fx_missing',missing['items'][0]['reasons'])
        self.assertFalse(missing['complete'])
        ref={'rate':'10','source':'market_insights:twelve_data','pair':'USD/SEK','observed_at':'2026-12-05T20:00:00+00:00','received_at':'2026-12-05T20:01:00+00:00'}
        evidence={'market':{event_key(self.j['events'][0]):ref}}
        result=preview(self.j,mapping,self.balances,self.status,evidence)
        self.assertTrue(result['complete'])
        lot=result['items'][0]['lots'][0]
        self.assertTrue(lot['market_fx']);self.assertEqual(lot['fx_reference'],ref)
        self.assertAlmostEqual(Decimal(lot['price'])*Decimal(lot['quantity'])+Decimal(lot['commission']),Decimal('12'),places=9)
        self.assertEqual(list(csv.DictReader(StringIO(csv_text(result))))[0]['Symbol'],'SOL-USD')
        bad={**ref,'observed_at':'2026-12-05T21:00:00+00:00'}
        self.assertFalse(preview(self.j,mapping,self.balances,self.status,{'market':{event_key(self.j['events'][0]):bad}})['complete'])
        mapping['revx:book|revx:SOL']['currency']='SEK'
        self.assertIn('symbol_currency_mismatch',preview(self.j,mapping,self.balances,self.status,evidence)['items'][0]['reasons'])
