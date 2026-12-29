from datetime import datetime, timezone
from decimal import Decimal
from tempfile import TemporaryDirectory
import unittest

from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key
from custom_components.my_portfolio.revolut_csv import preview
from custom_components.my_portfolio.revx_import import preview as crypto_preview
from test_b7 import evidence
from test_dashboard import balance

HEADER="Date,Ticker,Type,Quantity,Price per share,Total Amount,Currency,FX Rate\n"
BANK="Typ,Produkt,Startdatum,Slutfört datum,Beskrivning,Belopp,Avgift,Valuta,State,Saldo\n"
TRADES=HEADER+"""2020-01-02T09:00:00.123Z,,CASH TOP-UP,,,USD 20,USD,0.1
2020-01-02T09:05:00.123Z,,CASH TOP-UP,,,USD 30,USD,0.1
2020-01-02T10:00:15.123Z,DEMO,BUY - MARKET,2,USD 15,USD 31,USD,0.1
"""
BANK_SEK=BANK+"""Överföringen,Check,2020-01-02 10:00:00,2020-01-02 10:00:00,Till investeringskonto,-201.00,0.00,SEK,KLAR,500.00
Växling,Check,2020-01-02 10:03:00,2020-01-02 10:03:00,Växlat till USD,-303.00,0.00,SEK,KLAR,197.00
"""
BANK_USD=BANK+"""Växling,Check,2020-01-02 10:03:00,2020-01-02 10:03:00,Växlat till USD,30.00,0.00,USD,KLAR,30.00
Överföringen,Check,2020-01-02 10:05:00,2020-01-02 10:05:00,Till investeringskonto,-30.00,0.00,USD,KLAR,0.00
"""
ASSETS=[{"id":"cash:USD","name":"USD","kind":"cash","symbol":"USD"},{"id":"pp:security","name":"Demo","kind":"equity","symbol":"DEMO","market_id":"equity:XNAS:DEMO"}]
AC={"id":"pp:account","name":"Demo stock"}
NOW=datetime(2026,1,1,tzinfo=timezone.utc)

def leg(asset,amount,role="principal"):return {"account":AC["id"],"asset":asset,"amount":amount,"role":role}
def evt(id,kind,at,posts):return {"source":"portfolio_performance","scope":AC["id"],"external_id":id,"kind":kind,"at":at,"postings":posts}

class CsvTest(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.l=Ledger(self.tmp.name);self.fx=HistoricalFX(self.tmp.name)
        self.available={"DEMO":{"equity:XNAS:DEMO"}}
    def run_preview(self,trades=TRADES,token=None,reviewed=False,bank=True):
        return preview(self.l,[trades,*([BANK_SEK,BANK_USD] if bank else [])],"Europe/Stockholm",{},self.available,
                       self.l.snapshot(include_events=True),token,reviewed,self.fx,NOW)
    def pp(self):
        events=[evt("a","deposit","2020-01-01T23:00:00+00:00",[leg("cash:USD","20")]),
                evt("b","deposit","2020-01-01T23:00:00+00:00",[leg("cash:USD","30")]),
                evt("c","buy","2020-01-02T10:00:00+00:00",[leg("pp:security","2"),leg("cash:USD","-30"),leg("cash:USD","-1","fee")])]
        self.l.import_batch({"accounts":[AC],"assets":ASSETS,"events":events})
    def test_existing_pp_no_duplicate_bank_matches(self):
        self.pp();p=self.run_preview()
        self.assertEqual((p["new_count"],p["matched_count"],len(p["flow_matches"])),(0,3,2))
        self.assertEqual(self.fx.collect(self.l.snapshot(include_events=True),None,NOW)["external"],{})
        with self.assertRaises(InvalidJournal):self.run_preview(token=p["preview_token"])
        self.assertEqual(self.run_preview(token=p["preview_token"],reviewed=True)["flow_status"],"confirmed")
        self.assertEqual(self.l.snapshot()["event_count"],3)
        self.assertEqual({Decimal(x["sek_amount"]) for x in self.fx.collect(self.l.snapshot(include_events=True),None,NOW)["external"].values()},{Decimal("201"),Decimal("303")})
    def test_matched_broker_csv_flows_fund_existing_and_new_buys(self):
        from custom_components.my_portfolio.cost_basis import positions
        self.pp()
        statement=TRADES+"2020-01-03T10:00:00Z,DEMO,BUY - MARKET,1,USD 5,USD 5.50,USD,0.1\n"
        p=self.run_preview(statement)
        self.run_preview(statement,p["preview_token"],True)
        journal=self.l.snapshot(include_events=True)
        basis=positions(journal,NOW,self.fx.collect(journal,None,NOW))[(AC["id"],"pp:security")]
        self.assertEqual(basis["costs"]["USD"],Decimal("36.50"))
        self.assertEqual(basis["costs"]["SEK"],Decimal("36.50")*Decimal("10.08"))
        self.assertEqual(len(basis["series"]),2)
        self.assertTrue(all(x["fx_reference"]["source"]=="revolut_cash_funding" for x in basis["series"]))
    def test_new_and_incremental_csv(self):
        p=self.run_preview()
        self.assertEqual(p["new_count"],3)
        self.run_preview(token=p["preview_token"],reviewed=True)
        self.assertEqual(self.run_preview()["matched_count"],3)
        extra=TRADES+"2020-01-03T10:00:00Z,DEMO,BUY - MARKET,1,USD 5,USD 5.50,USD,0.1\n"
        p=self.run_preview(extra)
        self.assertEqual((p["matched_count"],p["new_count"]),(3,1))
        self.run_preview(extra,p["preview_token"],True)
        self.assertEqual(self.l.snapshot()["event_count"],4)
        self.assertEqual({b["asset"]:Decimal(b["amount"]) for b in self.l.snapshot()["balances"]}["cash:USD"],Decimal("13.50"))
    def test_omitted_ambiguous_and_unknown_rows_block(self):
        self.pp()
        for bad in (TRADES.replace("USD 31","USD 32"),HEADER+TRADES.splitlines()[-1]+"\n",
                    TRADES.replace("BUY - MARKET","DIVIDEND"),TRADES+TRADES.splitlines()[-1]+"\n"):
            with self.assertRaises(InvalidJournal):self.run_preview(bad)
        self.assertEqual(self.l.snapshot()["event_count"],3)
    def test_unresolved_instrument_preview_is_read_only_and_requires_mapping(self):
        self.available = {}
        before = self.l.snapshot(include_events=True)
        p = self.run_preview(bank=False)
        self.assertEqual(p["unresolved"], ["DEMO"])
        self.assertEqual(p["candidates"], {"DEMO": []})
        self.assertEqual(p["new_count"], 3)
        self.assertEqual(self.l.snapshot(include_events=True), before)
        with self.assertRaises(InvalidJournal):
            self.run_preview(token=p["preview_token"], reviewed=True, bank=False)
        self.assertEqual(self.l.snapshot(include_events=True), before)
        self.available = {"DEMO": {"equity:XNAS:DEMO"}}
        p = self.run_preview(bank=False)
        self.assertEqual(p["selected_mappings"], {"DEMO": "equity:XNAS:DEMO"})
        self.assertEqual(p["unresolved"], [])
        self.run_preview(token=p["preview_token"], reviewed=True, bank=False)
        self.assertEqual(self.run_preview(bank=False)["matched_count"], 3)
        self.assertEqual(self.l.snapshot()["event_count"], 3)

    def test_booked_revolut_event_identifies_legacy_account_without_changing_origin(self):
        from custom_components.my_portfolio.dashboard import build_dashboard
        self.pp()
        before=self.l.snapshot(include_events=True)
        old=build_dashboard([],{},[],NOW,{},before['event_count'],before)
        self.assertTrue(all(r.get('broker') is None for r in old['holdings']))
        extra=TRADES+"2020-01-03T10:00:00Z,DEMO,BUY - MARKET,1,USD 5,USD 5.50,USD,0.1\n"
        p=self.run_preview(extra,bank=False)
        self.run_preview(extra,p['preview_token'],True,bank=False)
        journal=self.l.snapshot(include_events=True)
        current=build_dashboard([],{},[],NOW,{},journal['event_count'],journal)
        self.assertTrue(all(r['broker']=='revolut' for r in current['holdings']))
        self.assertTrue(all(r['origin']=='pp' for r in current['holdings']))
        self.assertEqual(self.l.snapshot(include_events=True),journal)
        import copy
        conflict=copy.deepcopy(journal)
        conflict['events'].append({**copy.deepcopy(conflict['events'][-1]),'source':'nordnet_csv'})
        data=build_dashboard([],{},[],NOW,{},conflict['event_count'],conflict)
        self.assertTrue(all(r.get('broker') is None for r in data['holdings']))

    def test_no_bank_inference_from_report_fx(self):
        self.pp();p=self.run_preview(bank=False)
        self.assertEqual(p["flow_matches"],[])
    def test_append_negative_balance_blocked(self):
        self.pp()
        with self.assertRaises(InvalidJournal):
            self.run_preview(TRADES+"2020-01-03T10:00:00Z,DEMO,BUY - MARKET,10,USD 10,USD 100,USD,0.1\n")


class IncrementalCryptoTest(unittest.TestCase):
    def test_rolling_window_matches_existing_and_new(self):
        import copy
        with TemporaryDirectory() as d:
            l=Ledger(d);first=evidence()
            status={"balance_stale":False,"history_stale":False}
            one={"unique_transactions":1,"references_with_revisions":0,"references":{"a"*64}}
            p=crypto_preview(l,[balance("BTC","0.09")],first,status,one)
            crypto_preview(l,[balance("BTC","0.09")],first,status,one,p["preview_token"],True)
            second=copy.deepcopy(first);second["rows"][0]["reference"]="b"*64
            second["rows"][0]["detail"]["processed_date"]+=1
            second["rows"][0]["list"]["processed_date"]+=1
            both={"unique_transactions":2,"references_with_revisions":0,"references":{"a"*64,"b"*64}}
            p=crypto_preview(l,[balance("BTC","0.18")],second,status,both)
            self.assertTrue(p["incremental"])
            self.assertEqual(p["new_count"],2)
            crypto_preview(l,[balance("BTC","0.18")],second,status,both,p["preview_token"],True)
            self.assertEqual(l.snapshot()["event_count"],4)
            self.assertEqual(crypto_preview(l,[balance("BTC","0.18")],second,status,both)["duplicate_count"],2)
            with self.assertRaises(InvalidJournal):
                crypto_preview(l,[balance("BTC","0.18")],second,status,{**both,"references":{"a"*64,"c"*64}})
