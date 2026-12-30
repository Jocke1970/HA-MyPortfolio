from decimal import Decimal
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import unittest
from custom_components.my_portfolio.dashboard import build_dashboard, Valuations
from custom_components.my_portfolio.frontend import ensure_resource, CARD_URL

NOW=datetime(2026,1,1,12,tzinfo=timezone.utc)
def state(id,value,unit,**extra):
    attrs={"instrument_id":id,"unit_of_measurement":unit,"observed_at":NOW.isoformat(),
           "received_at":NOW.isoformat(),"source":"test","interval_minutes":15,**extra}
    return ("test",SimpleNamespace(state=value,attributes=attrs))

def balance(symbol,total,available=None):
    return {"currency":symbol,"total":total,"available":available or total,"reserved":"0"}

def dash(b, states, now=NOW, stale=False):
    return build_dashboard(b,{"balance_stale":stale,"last_balance_success":NOW.isoformat()}, states, now,{},0)

class DashboardTest(unittest.TestCase):
    def test_easy_stock_preferred_quote_and_existing_fallback(self):
        states=[state("crypto:bitcoin","100","SEK",price_usd="10"),state("fx:USD:SEK","10","SEK")]
        preferred={"crypto:bitcoin":{"status":"observed","price":"20","currency":"USD",
                   "source":"easy_stock","observed_at":NOW.isoformat(),"session":"unknown"}}
        d=build_dashboard([balance("BTC","1")],{"balance_stale":False},states,NOW,{},0,preferred=preferred)
        self.assertEqual(d["holdings"][0]["values"]["USD"],"20")
        self.assertEqual(d["holdings"][0]["values"]["SEK"],"200")
        self.assertEqual(d["holdings"][0]["quote_source"],"easy_stock")
        self.assertEqual(dash([balance("BTC","1")],states)["holdings"][0]["values"]["USD"],"10")

    def test_exact_native_currency_and_usd_price(self):
        b=[balance("BTC","0.1"),balance("SEK","10","8")]
        states=[state("crypto:bitcoin","100","SEK",price_usd="10"),state("fx:USD:SEK","10","SEK")]
        d=dash(b,states)
        self.assertEqual(d["totals"]["SEK"]["value"],"20.0")
        self.assertEqual(d["totals"]["SEK"]["cash"],"8")
        self.assertEqual(d["totals"]["USD"]["value"],"2.0")
        self.assertFalse(d["performance_available"])
        self.assertEqual(d["scope"],"revolut_x")

    def test_partial_and_unmapped_not_zero(self):
        d=dash([balance("BTC","1"),balance("ABC","2"),balance("ETH","0")],[state("crypto:bitcoin","100","SEK")])
        self.assertIsNone(d["totals"]["SEK"]["value"])
        self.assertEqual(d["totals"]["SEK"]["priced_subtotal"],"100")
        self.assertIsNone(d["holdings"][0]["allocation"]["SEK"])
        self.assertEqual(d["holdings"][1]["quote_status"],"unmapped")

    def test_stale_and_duplicate_quotes(self):
        d=dash([balance("BTC","1")],[state("crypto:bitcoin","100","SEK")],NOW+timedelta(hours=1))
        self.assertEqual(d["holdings"][0]["quote_status"],"stale")
        self.assertIsNone(d["totals"]["SEK"]["value"])
        d=dash([balance("BTC","1")],[state("crypto:bitcoin","100","SEK"),state("crypto:bitcoin","101","SEK")])
        self.assertEqual(d["holdings"][0]["quote_status"],"ambiguous")

    def test_persistent_real_observations_only(self):
        with TemporaryDirectory() as tmp:
            v=Valuations(tmp)
            self.assertFalse(v.record(dash(None,[])))
            self.assertFalse(v.record(dash([balance("BTC","1")],[])))
            self.assertFalse(v.record(dash([balance("SEK","10")],[],stale=True)))
            self.assertTrue(v.record(dash([balance("SEK","10")],[])))
            self.assertFalse(v.record(dash([balance("SEK","20")],[])))
            self.assertTrue(v.record(dash([balance("SEK","20")],[],NOW+timedelta(minutes=15))))
            v=Valuations(tmp)
            self.assertEqual([x["v"] for x in v.history("7D","SEK",NOW+timedelta(hours=1))["points"]],["10","20"])
            self.assertEqual(v.history("7D","USD",NOW+timedelta(hours=1))["points"],[])
            self.assertEqual(v.path.stat().st_mode&0o777,0o600)

class ResourceTest(unittest.IsolatedAsyncioTestCase):
    async def test_preserve_existing_and_idempotent(self):
        class R:
            loaded=False
            async def async_load(self):
                self.rows=[{"url":"/other.js","type":"module","id":"other"}]
            def async_items(self):
                assert self.loaded
                return self.rows
            async def async_create_item(self,row):
                self.rows.append({"url":row["url"],"type":row["res_type"],"id":"new"})
            async def async_update_item(self,id,row):
                assert id=="new"
                self.rows[1]["url"]=row["url"]
        r=R()
        self.assertEqual(await ensure_resource(r),"registered")
        self.assertEqual(await ensure_resource(r),"registered")
        self.assertEqual(len(r.rows),2)
        r.rows[1]["url"]="/my_portfolio/my-portfolio-card.js?v=old"
        await ensure_resource(r)
        self.assertEqual(r.rows[1]["url"],CARD_URL)
        self.assertEqual(r.rows[0]["url"],"/other.js")

class CombinedTest(unittest.TestCase):
    def test_holdings_history_marks_estimates_and_avoids_partial_cost_curve(self):
        data=dash([balance("BTC","1"),balance("SEK","50")],[],NOW)
        coin=next(r for r in data["holdings"] if r["kind"]=="crypto")
        coin["fallback"]={"SEK":{"kind":"last","source":"test","value":"110","at":NOW.isoformat()}}
        data["performance_summary"]["SEK"].update(scope_complete=True,holdings_cost="100",holdings_cost_estimated=False)
        data["totals"]["SEK"]["indicative_subtotal"]="160"
        with TemporaryDirectory() as tmp:
            v=Valuations(tmp);self.assertTrue(v.record(data))
            h=v.history("ALL","SEK",NOW,"revolut_x","holdings")
            self.assertEqual(h["points"],[])
            self.assertEqual((h["series"]["estimated"][0]["v"],h["series"]["estimated"][0]["basis"]),("110","100"))
            later=dict(data,valuation_as_of=(NOW+timedelta(minutes=15)).isoformat())
            later["holdings"]=[{**coin,"fallback":{}},next(r for r in data["holdings"] if r["kind"]=="cash")]
            # With no priced security there is no invented partial holdings point.
            self.assertTrue(v.record(later))
            h=v.history("ALL","SEK",NOW+timedelta(minutes=15),"revolut_x","holdings")
            self.assertEqual(h["series"]["partial"],[])

    def test_imported_separate_equity_and_cash(self):
        journal={"accounts":[{"id":"pp:one","name":"Equity USD"}],"assets":[
            {"id":"pp:security","name":"Example","symbol":"TEST","kind":"equity","market_id":"equity:XNAS:TEST"},
            {"id":"cash:USD","name":"USD","symbol":"USD","kind":"cash"}],
            "balances":[{"account":"pp:one","asset":"pp:security","amount":"2"},{"account":"pp:one","asset":"cash:USD","amount":"5"}]}
        states=[state("crypto:bitcoin","100","SEK"),state("equity:XNAS:TEST","5","USD"),state("fx:USD:SEK","10","SEK")]
        data=build_dashboard([balance("BTC","1")],{"balance_stale":False},states,NOW,{},3,journal)
        self.assertEqual(data["scope"],"combined")
        self.assertEqual(Decimal(data["totals"]["SEK"]["value"]),Decimal("250"))
        self.assertEqual(len(data["holdings"]),3)
        self.assertEqual({r["origin"] for r in data["holdings"]},{"pp","revx"})
        data["performance_summary"]["SEK"].update(scope_complete=True,holdings_cost="180",holdings_cost_estimated=True)
        with TemporaryDirectory() as tmp:
            v=Valuations(tmp)
            self.assertTrue(v.record(data))
            self.assertEqual(v.history("ALL","SEK",NOW,"revolut_x")["points"],[])
            self.assertEqual(len(v.history("ALL","SEK",NOW,"combined")["points"]),1)
            self.assertEqual(v.history("ALL","SEK",NOW,"combined","equity")["points"][0]["v"],"150")
            self.assertEqual(v.history("ALL","SEK",NOW,"combined","crypto")["points"][0]["v"],"100")
            h=v.history("ALL","SEK",NOW,"combined","holdings")["points"][0]
            self.assertEqual((h["v"],h["basis"],h["basis_estimated"]),("200","180",True))
            from copy import deepcopy
            later=deepcopy(data)
            later["valuation_as_of"]=(NOW+timedelta(minutes=15)).isoformat()
            cash=next(r for r in later["holdings"] if r["kind"]=="cash")
            cash["values"]["SEK"]="100"
            self.assertTrue(v.record(later))
            series=v.history("ALL","SEK",NOW+timedelta(minutes=15),"combined","holdings")["points"]
            self.assertEqual([x["v"] for x in series],["200","200"])
            self.assertEqual([x["basis"] for x in series],["180","180"])
            import sqlite3, json
            with sqlite3.connect(v.path) as db:
                for at,raw in db.execute("SELECT at,payload FROM observations").fetchall():
                    payload=json.loads(raw); payload.pop("parts")
                    db.execute("UPDATE observations SET payload=? WHERE at=?",(json.dumps(payload),at))
            self.assertEqual(len(v.history("ALL","SEK",NOW,"combined")["points"]),2)
            self.assertEqual(v.history("ALL","SEK",NOW,"combined","equity")["points"],[])
            self.assertEqual(v.history("ALL","SEK",NOW,"combined","holdings")["points"],[])
            with self.assertRaises(ValueError):
                v.history("ALL","SEK",NOW,"combined","unknown")

    def test_closed_equity_current_fx_and_separate_timestamps(self):
        journal={"accounts":[{"id":"pp:a","name":"Demo"}],"assets":[
            {"id":"pp:s","name":"Example","symbol":"TEST","kind":"equity","market_id":"equity:XNAS:TEST"},
            {"id":"cash:USD","name":"USD","symbol":"USD","kind":"cash"}],
            "balances":[{"account":"pp:a","asset":"pp:s","amount":"2"},{"account":"pp:a","asset":"cash:USD","amount":"5"}]}
        close=(NOW-timedelta(days=2)).isoformat()
        stock=state("equity:XNAS:TEST","5","USD",observed_at=close,received_at=close,market_session_state="closed")
        fx=state("fx:USD:SEK","10","SEK")
        def combined(states):
            return build_dashboard([],{"balance_stale":False},states,NOW,{},3,journal)
        data=combined([stock,fx])
        self.assertEqual(Decimal(data["totals"]["SEK"]["value"]),Decimal("150"))
        self.assertEqual(Decimal(data["totals"]["USD"]["value"]),Decimal("15"))
        eq=next(r for r in data["holdings"] if r["kind"]=="equity")
        self.assertEqual(eq["quote_at"],close)
        self.assertEqual(eq["fx"]["SEK"]["observed_at"],NOW.isoformat())
        self.assertEqual(eq["fx"]["SEK"]["rate"],"10")
        self.assertIsNone(eq["fx"]["USD"])
        # Missing or stale FX is not inferred, nor can FX rescue stale equity quotes.
        for bad in ([],[state("fx:USD:SEK","10","SEK",observed_at=close,received_at=close)]):
            self.assertFalse(combined([stock,*bad])["totals"]["SEK"]["complete"])
        stale_stock=state("equity:XNAS:TEST","5","USD",observed_at=close,received_at=close)
        self.assertFalse(combined([stale_stock,fx])["totals"]["USD"]["complete"])
        inverse=state("fx:SEK:USD","0.1","USD")
        self.assertEqual(Decimal(combined([stock,inverse])["totals"]["SEK"]["value"]),Decimal("150"))
