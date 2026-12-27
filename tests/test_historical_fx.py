from datetime import datetime, timezone, timedelta
from decimal import Decimal
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key, utc, converted
from custom_components.my_portfolio.ledger import InvalidJournal
from custom_components.my_portfolio.cost_basis import positions, row_basis
from custom_components.my_portfolio.performance import summary
from test_dashboard import NOW, state, balance
from custom_components.my_portfolio.dashboard import build_dashboard

def example(kind,source,external_id,at,posts,scope="pp:a"):
    return {"source":source,"scope":scope,"external_id":external_id,"at":utc(at),"kind":kind,
            "postings":[{"account":scope,"asset":a,"amount":n,"role":"principal"} for a,n in posts]}

class HistoricalFXTest(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store=HistoricalFX(self.tmp.name)
        self.path=Path(self.tmp.name)/"market.sqlite3"
        self.at=NOW-timedelta(days=1)
        self.buy=example("buy","portfolio_performance","buy",self.at,[("cash:USD","-100"),("pp:s","1")])
        self.deposit=example("deposit","portfolio_performance","dep",self.at,[("cash:USD","100")])
        self.j={"events":[self.deposit,self.buy],"assets":[{"id":"cash:USD","symbol":"USD","kind":"cash"},{"id":"pp:s","symbol":"TEST","kind":"equity"}]}
        with sqlite3.connect(self.path) as db:
            db.execute("PRAGMA user_version=1")
            db.execute("CREATE TABLE quotes (instrument TEXT,currency TEXT,source TEXT,observed TEXT,received TEXT,price TEXT,PRIMARY KEY(instrument,currency,source,observed))")
            for age,receipt,rate in [(61,61,"9"),(30,29,"10"),(15,-1,"11"),(-1,-1,"12")]:
                db.execute("INSERT INTO quotes VALUES (?,?,?,?,?,?)",("fx:USD:SEK","SEK","twelve_data",utc(self.at-timedelta(minutes=age)),utc(self.at-timedelta(minutes=receipt)),rate))
    def test_prior_receipt_and_persistent_no_rewrite(self):
        e=self.store.collect(self.j,self.path,NOW)
        self.assertEqual(e["candidate_count"],1)
        self.assertEqual(e["market"][event_key(self.buy)]["rate"],"10")
        self.assertNotIn(event_key(self.deposit),e["market"])
        b=row_basis(positions(self.j,NOW,e)[("pp:a","pp:s")],Decimal("1"),{"SEK":"1100","USD":"110"})
        self.assertEqual(Decimal(b["currencies"]["SEK"]["invested"]),Decimal("1000"))
        self.assertTrue(b["currencies"]["SEK"]["market_fx"])
        self.assertFalse(b["currencies"]["USD"]["market_fx"])
        self.assertEqual(self.store.path.stat().st_mode&0o777,0o600)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM quotes").fetchone()[0],4)
            db.execute("DELETE FROM quotes")
        self.assertEqual(HistoricalFX(self.tmp.name).collect(self.j,self.path,NOW)["market"],e["market"])
        with sqlite3.connect(self.store.path) as db, self.assertRaises(sqlite3.IntegrityError):
            db.execute("DELETE FROM evidence")
    def test_missing_future_and_stale_not_used(self):
        e=example("buy","portfolio_performance","missing",self.at-timedelta(hours=2),[("cash:USD","-10"),("pp:s","1")])
        self.assertEqual(self.store.collect({"events":[e]},self.path,NOW)["market"],{})
        self.assertEqual(self.store.collect(self.j,Path(self.tmp.name)/"missing.db",NOW)["market"],{})
        self.assertFalse((Path(self.tmp.name)/"missing.db").exists())
    def test_revolut_x_reuses_available_historical_reference_for_purchase_and_flow(self):
        events=[example("deposit","revolut_x","fund",self.at,[("cash:SEK","100")],"revx:book"),
                example("buy","revolut_x","buy",self.at,[("cash:SEK","-100"),("revx:BTC","1")],"revx:book")]
        e=self.store.collect({"events":events},self.path,NOW)
        for event in events:
            self.assertEqual(e["market"][event_key(event)]["rate"],"10")
            self.assertEqual(converted(event["postings"][0],event,"USD",e)[0],Decimal(event["postings"][0]["amount"])/10)
        self.assertEqual(e["missing_reference_times"],[])

    def test_nordnet_date_only_does_not_invent_midnight_market_reference(self):
        event=example("buy","nordnet_csv","nordnet",self.at,[("cash:SEK","-100"),("nordnet:s","1")],"nordnet:a")
        data=self.store.collect({"events":[event]},self.path,NOW)
        self.assertEqual(data["candidate_count"],1)
        self.assertNotIn(event_key(event),data["market"])
        self.assertIsNone(converted(event["postings"][0],event,"USD",data)[0])

    def test_revolut_x_uses_nearby_later_reference_when_prior_missing(self):
        at=self.at-timedelta(hours=4)
        events=[example("deposit","revolut_x","fund",at,[('cash:SEK','100')],"revx:book"),
                example("buy","revolut_x","buy",at+timedelta(seconds=30),[('cash:SEK','-100'),('revx:BTC','1')],"revx:book")]
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO quotes VALUES (?,?,?,?,?,?)",("fx:USD:SEK","SEK","twelve_data",utc(at+timedelta(minutes=56)),utc(at+timedelta(minutes=57)),"10.36977"))
        evidence=self.store.collect({"events":events},self.path,NOW)
        self.assertEqual(evidence["missing_reference_times"],[])
        for event in events:
            ref=evidence["market"][event_key(event)]
            self.assertEqual(ref["method"],"later_observed_reference")
            self.assertEqual(ref["rate"],"10.36977")
            self.assertTrue(converted(event["postings"][0],event,"USD",evidence)[1])

    def test_later_reference_is_not_used_beyond_one_hour(self):
        at=self.at-timedelta(hours=6)
        event=example("buy","revolut_x","buy",at,[("cash:SEK","-100"),("revx:BTC","1")],"revx:book")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO quotes VALUES (?,?,?,?,?,?)",("fx:USD:SEK","SEK","twelve_data",utc(at+timedelta(minutes=61)),utc(at+timedelta(minutes=62)),"10"))
        self.assertEqual(self.store.collect({"events":[event]},self.path,NOW)["missing_reference_times"],[utc(at)])

    def test_actual_deposit_confirmation_exact_and_immutable(self):
        k=event_key(self.deposit)
        self.assertTrue(self.store.confirm_flow(self.j,k,"1050.33","Reviewed bank statement")["confirmed"])
        self.assertTrue(self.store.confirm_flow(self.j,k,"1050.33","Reviewed bank statement")["duplicate"])
        with self.assertRaises(InvalidJournal):
            self.store.confirm_flow(self.j,k,"1050","Changed amount")
        with self.assertRaises(InvalidJournal):
            self.store.confirm_flow(self.j,event_key(self.buy),"1000","Not a deposit")
        e=self.store.collect(self.j,self.path,NOW)
        self.assertEqual(converted(self.deposit["postings"][0],self.deposit,"SEK",e),(Decimal("1050.33"),False))

class AggregateTest(unittest.TestCase):
    def test_combined_totals_require_full_reconciliation_and_fx(self):
        at=NOW-timedelta(days=1)
        ppdep=example("deposit","portfolio_performance","dep",at,[("cash:USD","100")])
        ppbuy=example("buy","portfolio_performance","buy",at,[("cash:USD","-80"),("pp:s","1")])
        re=example("deposit","revolut_x","fund",at,[("cash:SEK","100")],"revx:book")
        rb=example("buy","revolut_x","buy",at,[("cash:SEK","-100"),("revx:BTC","1")],"revx:book")
        j={"accounts":[{"id":"pp:a","name":"Demo"},{"id":"revx:book","name":"Crypto"}],
           "assets":[{"id":"cash:USD","symbol":"USD","kind":"cash","name":"USD"},{"id":"cash:SEK","symbol":"SEK","kind":"cash","name":"SEK"},
                     {"id":"pp:s","symbol":"TEST","kind":"equity","name":"Test","market_id":"equity:XNAS:TEST"},
                     {"id":"revx:BTC","symbol":"BTC","kind":"crypto","name":"BTC"}],
           "events":[ppdep,ppbuy,re,rb],"balances":[{"account":"pp:a","asset":"pp:s","amount":"1"},{"account":"pp:a","asset":"cash:USD","amount":"20"},{"account":"revx:book","asset":"revx:BTC","amount":"1"}]}
        evidence={"market":{event_key(e):{"rate":"10"} for e in (ppbuy,re,rb)},"external":{}}
        fresh={"balance_stale":False,"history_stale":False,"history_complete":True,"detail_complete":True}
        inbox={"unique_transactions":1,"references_with_revisions":0}
        states=[state("equity:XNAS:TEST","90","USD"),state("crypto:bitcoin","110","SEK",price_usd="11"),state("fx:USD:SEK","10","SEK")]
        def dash(status=fresh, balances=None):
            return build_dashboard(balances if balances is not None else [balance("BTC","1")],status,states,NOW,inbox,4,j,evidence)
        d=dash()
        sek,usd=d["performance_summary"]["SEK"],d["performance_summary"]["USD"]
        self.assertEqual(sek["unrealized_holdings"],"110")
        self.assertIsNone(sek["net_invested"])
        self.assertEqual(len(d["missing_external_flows"]),1)
        self.assertEqual(Decimal(usd["net_invested"]),Decimal("110"))
        self.assertEqual(Decimal(usd["total_result"]),Decimal("11"))
        self.assertEqual(Decimal(usd["total_result_pct"]),Decimal("10"))
        evidence["external"][event_key(ppdep)]={"sek_amount":"1050"}
        sek=dash()["performance_summary"]["SEK"]
        self.assertEqual(Decimal(sek["net_invested"]),Decimal("1150"))
        self.assertEqual(Decimal(sek["total_result"]),Decimal("60"))
        self.assertIsNone(dash({**fresh,"balance_stale":True})["performance_summary"]["SEK"]["total_result"])
        self.assertIsNone(dash(balances=[balance("BTC","2")])["performance_summary"]["SEK"]["unrealized_holdings"])

class ReviewedReferenceTest(unittest.TestCase):
    def test_grouped_reviewed_reference_persists_without_rewriting(self):
        at=NOW-timedelta(days=1)
        events=[example("deposit","revolut_x","fund",at,[("cash:SEK","100")],"revx:book"),
                example("buy","revolut_x","buy",at,[("cash:SEK","-100"),("revx:BTC","1")],"revx:book")]
        j={"events":events}
        with TemporaryDirectory() as tmp:
            store=HistoricalFX(tmp)
            self.assertEqual(store.collect(j,None,NOW)["missing_reference_times"],[utc(at)])
            for observed in (utc(at+timedelta(seconds=1)),utc(at-timedelta(days=5))):
                with self.assertRaises(InvalidJournal):
                    store.confirm_reference(j,utc(at),"10",observed,"Demo historical source",NOW)
            self.assertEqual(store.confirm_reference(j,utc(at),"10",utc(at-timedelta(hours=2)),"Demo historical source",NOW)["confirmed"],2)
            result=HistoricalFX(tmp).collect(j,None,NOW)
            self.assertEqual(result["missing_reference_times"],[])
            for e in events:
                self.assertEqual(converted(e["postings"][0],e,"USD",result),(Decimal(e["postings"][0]["amount"])/10,True))
            with self.assertRaises(InvalidJournal):
                store.confirm_reference(j,utc(at),"11",utc(at),"Demo",NOW)
            self.assertEqual(store.confirm_reference(j,utc(at),"10",utc(at),"Demo",NOW)["confirmed"],0)
