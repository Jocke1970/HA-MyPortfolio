import copy
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from tempfile import TemporaryDirectory
import unittest

from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.revx_import import preview, ACCOUNT
from custom_components.my_portfolio.cost_basis import positions, row_basis
from custom_components.my_portfolio.dashboard import build_dashboard
from test_dashboard import state, balance, NOW

AT = int((NOW-timedelta(days=1)).timestamp()*1000)

def evidence():
    src={"account_type":"revolut","currency":"SEK","amount":"100","fee":None,"fee_currency":None}
    dst={"account_type":"revolut_x","currency":"BTC","amount":"0.09","fee":"0.01","fee_currency":"BTC"}
    d={"type":"buy","status":"completed","created_date":AT,"processed_date":AT,"source":src,"destination":dst,"order_id_present":False}
    return {"rows":[{"reference":"a"*64,"detail":d,"list":copy.deepcopy(d)}],
            "coverage":{"pagination_complete":True,"details_complete":True,"unique_count":1,"start_ms":AT-1000,"end_ms":AT+1000}}

class ReviewedImportTest(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger=Ledger(self.tmp.name)
        self.balances=[balance("BTC","0.09")]
        self.history=evidence()
        self.status={"balance_stale":False,"history_stale":False}
        self.inbox={"references_with_revisions":0,"unique_transactions":1}

    def run_preview(self, token=None, reviewed=False):
        return preview(self.ledger,self.balances,self.history,self.status,self.inbox,token,reviewed)

    def test_preview_commit_idempotence_and_native_cost(self):
        p=self.run_preview()
        self.assertEqual(p["new_count"],2)
        self.assertEqual(self.ledger.snapshot()["event_count"],0)
        with self.assertRaises(InvalidJournal):
            self.run_preview(p["preview_token"])
        self.assertEqual(self.run_preview(p["preview_token"],True)["new_count"],2)
        self.assertEqual(self.run_preview()["duplicate_count"],2)
        j=self.ledger.snapshot(include_events=True)
        self.assertEqual(j["event_count"],2)
        self.assertEqual(j["negative_balances"],0)
        self.assertEqual({a["asset"]:Decimal(a["amount"]) for a in j["balances"]},{"cash:SEK":Decimal(0),"revx:BTC":Decimal(".09")})
        d=build_dashboard(self.balances,self.status,[state("crypto:bitcoin","1200","SEK",price_usd="120")],NOW,{},2,j)
        self.assertEqual(len(d["holdings"]),1)
        b=d["holdings"][0]["cost_basis"]
        self.assertEqual(Decimal(b["currencies"]["SEK"]["invested"]),Decimal("100"))
        self.assertEqual(Decimal(b["currencies"]["SEK"]["average_ex_fees"]),1000)
        self.assertIsNone(b["currencies"]["USD"]["average_ex_fees"])
        self.assertEqual(Decimal(b["currencies"]["SEK"]["unrealized"]),Decimal("8"))
        self.assertIsNone(b["currencies"]["USD"]["average"])
        self.assertEqual(len(b["timeline"]),1)
        self.assertEqual(d["inbox"]["booked_revx_purchases"],1)

    def test_mismatch_and_changed_review(self):
        p=self.run_preview()
        self.history["rows"][0]["detail"]["source"]["amount"]="101"
        self.history["rows"][0]["list"]["source"]["amount"]="101"
        with self.assertRaises(InvalidJournal):
            self.run_preview(p["preview_token"],True)
        self.balances=[balance("BTC","0.08")]
        with self.assertRaises(InvalidJournal):
            self.run_preview()
        self.assertEqual(self.ledger.snapshot()["event_count"],0)

    def test_reject_stale_revision_and_incomplete(self):
        for key in ("balance_stale","history_stale","running"):
            self.status[key]=True
            with self.assertRaises(InvalidJournal):
                self.run_preview()
            self.status[key]=False
        self.inbox["references_with_revisions"]=1
        with self.assertRaises(InvalidJournal):
            self.run_preview()
        self.inbox["references_with_revisions"]=0
        self.history["coverage"]["details_complete"]=False
        with self.assertRaises(InvalidJournal):
            self.run_preview()

    def test_extra_account_events_block_reimport(self):
        p=self.run_preview()
        self.run_preview(p["preview_token"],True)
        self.ledger.append([{"source":"manual","scope":ACCOUNT,"external_id":"other","kind":"deposit","at":NOW.isoformat(),
                             "postings":[{"account":ACCOUNT,"asset":"cash:SEK","amount":"1"}]}])
        with self.assertRaises(InvalidJournal):
            self.run_preview()


class CostBasisTest(unittest.TestCase):
    def test_unknown_fee_and_reentry(self):
        def event(day,kind,qty,paid,source):
            return {"at":(NOW+timedelta(days=day)).isoformat(),"source":source,"scope":"a","external_id":str(day),"kind":kind,
                    "postings":[{"account":"a","asset":"s","amount":qty,"role":"principal"},
                                {"account":"a","asset":"cash:USD","amount":paid,"role":"principal"}]}
        j={"assets":[{"id":"s","kind":"equity"},{"id":"cash:USD","kind":"cash"}],
           "events":[event(-4,"buy","1","-10","revolut_trading_csv"),
                     event(-3,"sell","-1","15","revolut_trading_csv"),
                     event(-1,"buy","2","-30","nordnet_csv")]}
        series=positions(j,NOW)[("a","s")]["series"]
        self.assertEqual([x["average_ex_fees"]["USD"] for x in series],[None,None,"15"])
        self.assertEqual([x["average"]["USD"] for x in series],["10",None,"15"])


    def test_stock_fees_and_moving_average_sales(self):
        def event(day,kind,qty,paid,fee):
            return {"at":(NOW+timedelta(days=day)).isoformat(),"kind":kind,"postings":[
                {"account":"pp:a","asset":"pp:s","amount":qty,"role":"principal"},
                {"account":"pp:a","asset":"cash:USD","amount":paid,"role":"principal","fx_to_sek":"10"},
                {"account":"pp:a","asset":"cash:USD","amount":fee,"role":"fee","fx_to_sek":"10"}]}
        j={"assets":[{"id":"pp:s","kind":"equity","symbol":"TEST"},{"id":"cash:USD","kind":"cash","symbol":"USD"}],
           "events":[event(-4,"buy","2","-10","-2"),event(-3,"buy","2","-20","-2"),event(-2,"sell","-1","12","-1")]}
        result=positions(j,NOW)[("pp:a","pp:s")]
        b=row_basis(result,Decimal(3),{"USD":"30","SEK":"300"})
        self.assertEqual(Decimal(b["currencies"]["USD"]["average"]),Decimal("8.5"))
        self.assertEqual(Decimal(b["currencies"]["SEK"]["invested"]),Decimal("255"))
        self.assertEqual(Decimal(b["currencies"]["USD"]["unrealized"]),Decimal("4.5"))
        self.assertEqual(len(b["timeline"]),3)
        self.assertEqual(Decimal(b["currencies"]["USD"]["average_ex_fees"]),Decimal("7.5"))
        self.assertEqual([Decimal(x["average_ex_fees"]["SEK"]) for x in b["timeline"]],[50,75,75])
        self.assertIsNone(row_basis(result,Decimal(2),{}))
        j["events"][-1]["kind"]="transfer"
        self.assertEqual(positions(j,NOW),{})
