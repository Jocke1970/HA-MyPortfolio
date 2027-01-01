"""Fallbacks must never become verified quotes, trades or history."""
import asyncio
from contextlib import closing
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
import sys
from types import ModuleType

from custom_components.my_portfolio.dashboard import build_dashboard, Valuations
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.pricing import configure, enrich, settings, sensor_quote, market_insights_quote, apply, summarize
from custom_components.my_portfolio.revx_import import preview
from test_b7 import evidence
from test_dashboard import NOW, state, balance, dash


class PricingTest(unittest.IsolatedAsyncioTestCase):
    def test_user_reviewed_fund_sensor_requires_matching_symbol_currency_and_age(self):
        fund={"kind":"fund","symbol":"0P0001M5YO.ST","instrument_id":"fund:IE00BNNLSK63"}
        sensor=NS(state="303.79",entity_id="sensor.0p0001m5yo_st",last_updated=NOW,
                  attributes={"symbol":"0P0001M5YO.ST","currency":"SEK","unit_of_measurement":"SEK"})
        q=sensor_quote(sensor,fund,NOW)
        self.assertEqual((q["price"],q["currency"],q["kind"]),("303.79","SEK","sensor"))
        sensor.last_updated=NOW-timedelta(days=3)
        self.assertIsNotNone(sensor_quote(sensor,fund,NOW))
        sensor.last_updated=NOW-timedelta(days=8)
        self.assertIsNone(sensor_quote(sensor,fund,NOW))
        sensor.last_updated=NOW
        sensor.attributes["symbol"]="OTHER";self.assertIsNone(sensor_quote(sensor,fund,NOW))
        sensor.attributes["symbol"]=fund["symbol"];sensor.attributes["currency"]="USD"
        self.assertIsNone(sensor_quote(sensor,fund,NOW))

    async def test_fund_sensor_can_be_linked_and_valued(self):
        fund={"key":"nordnet:test:IE00BNNLSK63","kind":"fund","symbol":"0P0001M5YO.ST",
              "instrument_id":"fund:IE00BNNLSK63","quantity":"0.4","values":{"SEK":None,"USD":None},
              "rule":{},"cost_basis":{"currencies":{"SEK":{"invested":"100"}}}}
        self.sensor=NS(state="303.79",entity_id="sensor.0p0001m5yo_st",last_updated=NOW,
                       attributes={"symbol":"0P0001M5YO.ST","currency":"SEK","unit_of_measurement":"SEK"})
        body={"key":fund["key"],"sensor":self.sensor.entity_id,"price":"","currency":"SEK"}
        await configure(self.hass,self.runtime,body,{"holdings":[fund]},NOW)
        self.assertEqual(settings(self.store)[fund["key"]]["sensor"],self.sensor.entity_id)
        apply(fund,[],NOW,sensor_quote(self.sensor,fund,NOW),[],None)
        self.assertEqual(Decimal(fund["fallback"]["SEK"]["value"]),Decimal("121.516"))
        self.assertEqual(Decimal(fund["fallback"]["SEK"]["unrealized"]),Decimal("21.516"))
    def test_estimated_unrealized_does_not_depend_on_cash_flow_conversion(self):
        def case(scope=True, missing_basis=False):
            currencies=("SEK","USD")
            data={"totals":{c:{"priced_count":1,"priced_subtotal":"100"} for c in currencies},
                  "performance_summary":{c:{"scope_complete":scope,"net_invested":None,"cash_flow_complete":False} for c in currencies},
                  "holdings":[{"kind":"equity","values":{c:None for c in currencies},
                               "fallback":{c:{"value":"110","unrealized":None if missing_basis else "10"} for c in currencies}}],
                  "balances_available":True,"balances_stale":False}
            # One fallback replaces the missing quote, with no other holdings.
            for c in currencies:
                data["totals"][c]["priced_count"]=0
                data["totals"][c]["priced_subtotal"]="0"
            summarize(data)
            return data["performance_summary"]["USD"]
        result=case()
        self.assertEqual(Decimal(result["estimated_unrealized"]),Decimal("10"))
        self.assertNotIn("estimated_result",result)
        self.assertNotIn("estimated_unrealized",case(scope=False))
        self.assertNotIn("estimated_unrealized",case(missing_basis=True))

    def test_holdings_value_and_return_exclude_cash(self):
        data={"totals":{c:{"priced_count":2,"priced_subtotal":"160"} for c in ("SEK","USD")},
              "performance_summary":{c:{"scope_complete":True,"holdings_cost":"100","holdings_cost_estimated":False,
                                         "net_invested":None,"cash_flow_complete":False} for c in ("SEK","USD")},
              "holdings":[{"kind":"equity","values":{"SEK":"110","USD":"110"},"fallback":{}},
                          {"kind":"cash","values":{"SEK":"50","USD":"50"},"fallback":{}}],
              "balances_available":True,"balances_stale":False}
        summarize(data)
        self.assertEqual(Decimal(data["totals"]["SEK"]["holdings_value"]),Decimal("110"))
        self.assertEqual(Decimal(data["performance_summary"]["SEK"]["holdings_unrealized"]),Decimal("10"))
        self.assertEqual(Decimal(data["performance_summary"]["SEK"]["holdings_unrealized_pct"]),Decimal("10"))
        data["performance_summary"]["SEK"]["scope_complete"]=False
        summarize(data)
        self.assertEqual(Decimal(data["performance_summary"]["SEK"]["holdings_unrealized"]),Decimal("10"))
        self.assertTrue(data["performance_summary"]["SEK"]["holdings_unrealized_estimated"])
        self.assertFalse(data["performance_summary"]["SEK"]["scope_complete"])
        data["balances_stale"]=True
        summarize(data)
        self.assertNotIn("holdings_unrealized",data["performance_summary"]["SEK"])
        data["balances_stale"]=False
        data["holdings"][0]["values"]["SEK"]=None
        data["holdings"][0]["fallback"]["SEK"]={"value":"112","unrealized":"12"}
        summarize(data)
        self.assertEqual(Decimal(data["performance_summary"]["SEK"]["holdings_unrealized"]),Decimal("12"))
        self.assertTrue(data["performance_summary"]["SEK"]["holdings_unrealized_estimated"])
        data["holdings"][0]["fallback"].clear()
        summarize(data)
        self.assertIsNone(data["totals"]["SEK"]["holdings_value"])
        self.assertNotIn("holdings_unrealized",data["performance_summary"]["SEK"])

    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store=Valuations(tmp.name)
        self.runtime=NS(valuations=self.store)
        self.path=Path(tmp.name)/"test.sqlite"
        self.sensor=NS(state="5",entity_id="sensor.test",last_updated=NOW,attributes={"symbol":"ZKJ","unit_of_measurement":"SEK"})
        self.hass=NS(async_add_executor_job=asyncio.to_thread,states=NS(get=lambda k:self.sensor),
                     config_entries=NS(async_entries=lambda _: [NS(state=NS(value="loaded"),runtime_data=NS(store=NS(path=self.path)))]))
        self.balances=[balance("ZKJ","2"),balance("SEK","10")]
        self.body={"key":"revx:ZKJ","sensor":"","price":"4","currency":"SEK"}

    def cache(self, age):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("CREATE TABLE quotes(instrument,currency,source,observed,received,price)")
            at=(NOW-age).isoformat()
            db.execute("INSERT INTO quotes VALUES (?,?,?,?,?,?)",("crypto:polyhedra-network","SEK","coingecko",at,at,"3"))

    async def data(self,states=None,now=NOW):
        states=states or []
        return await enrich(self.hass,self.store,dash(self.balances,states,now),states,now)

    async def update(self, **kw):
        return await configure(self.hass,self.runtime,{**self.body,**kw},await self.data(),NOW)

    async def test_reviewed_market_insights_source_is_estimated_and_fresh(self):
        module = ModuleType("custom_components.market_insights.myportfolio_sources_api")
        mid = "equity:XNAS:DEMO"
        base = {"instrument_id": mid, "status": "available", "price": "12.30",
                "currency": "USD", "source_entity": "sensor.demo",
                "source_updated_at": NOW.isoformat(),
                "timestamp_kind": "ha_state_update_not_trade_time",
                "identity_status": "user_confirmed_unverified"}
        async def snapshot(hass, instrument, *, include_history=False):
            self.assertEqual(instrument, mid)
            return base, 200
        module.async_source_snapshot = snapshot
        with patch.dict(sys.modules, {module.__name__: module}):
            q = await market_insights_quote(self.hass, mid, NOW)
            self.assertEqual((q["price"], q["kind"]), ("12.30", "sensor"))
            for field, value in (("status", "unbound"), ("identity_status", "unverified"),
                                 ("timestamp_kind", "trade_time"), ("source_updated_at", (NOW-timedelta(days=1)).isoformat())):
                previous = base[field]; base[field] = value
                self.assertIsNone(await market_insights_quote(self.hass, mid, NOW))
                base[field] = previous

    async def test_dated_daily_close_is_only_an_estimate_with_strict_age_and_identity(self):
        module = ModuleType("custom_components.market_insights.myportfolio_sources_api")
        mid = "equity:XNYS:DEMO"
        h = {"status":"available", "source":"easy_stock_local_cache",
             "identity_status":"user_confirmed_unverified", "timeframe":"1d",
             "timestamp_kind":"exchange_date", "currency":"USD", "timezone":"America/New_York",
             "adjustment_status":"unknown", "points":[{"date":"2025-12-30", "close":"8.28"}]}
        data = {"instrument_id":mid, "status":"source_unavailable_or_stale", "history":h}
        async def snapshot(hass, instrument, *, include_history=False):
            self.assertTrue(include_history)
            return data, 200
        module.async_source_snapshot = snapshot
        with patch.dict(sys.modules, {module.__name__: module}):
            q = await market_insights_quote(self.hass, mid, NOW)
            self.assertEqual((q["kind"], q["price"], q["observed_date"]), ("daily_last", "8.28", "2025-12-30"))
            self.assertNotIn("at",q)
            row={"values":{"USD":None,"SEK":None},"quantity":"2", "cost_basis":{"currencies":{"USD":{"invested":"18"}}}}
            apply(row,[],NOW,q,[],None)
            self.assertEqual(row["fallback"]["USD"]["value"],"16.56")
            self.assertEqual(row["fallback"]["USD"]["unrealized"],"-1.44")
            self.assertNotIn("SEK",row["fallback"])  # no invented FX
            for field,value in (("identity_status","unverified"), ("source","other"),
                                ("timestamp_kind","trade_time"), ("currency","EUR"),
                                ("timezone","not/a-zone"), ("adjustment_status","adjusted")):
                before=h[field];h[field]=value
                self.assertIsNone(await market_insights_quote(self.hass,mid,NOW))
                h[field]=before
            for point in ({"date":"2025-12-24","close":"8.28"},
                          {"date":"2026-01-03","close":"8.28"},
                          {"date":"2025-12-30","close":"0"}):
                h["points"]=[point]
                self.assertIsNone(await market_insights_quote(self.hass,mid,NOW))
            h["points"]=[{"date":"2025-12-30","close":"8.28"}]
            data["status"]="source_identity_conflict"
            self.assertIsNone(await market_insights_quote(self.hass,mid,NOW))
            data["status"]="source_unavailable_or_stale";data["instrument_id"]="equity:XNYS:OTHER"
            self.assertIsNone(await market_insights_quote(self.hass,mid,NOW))

    async def test_dated_close_recorded_as_estimated_not_verified(self):
        d=await self.data()
        row=d["holdings"][-1]
        q={"kind":"daily_last","source":"easy_stock","value":"3", "observed_date":"2025-12-30"}
        row["fallback"]={"SEK":q}
        d["totals"]["SEK"]["indicative_subtotal"]="13"
        self.assertTrue(self.store.record(d))
        h=self.store.history("24H","SEK",NOW)
        self.assertEqual(h["points"],[])
        self.assertEqual(h["series"]["estimated"][0]["v"],"13")

    async def test_primary_quote_without_basis_does_not_count_as_basis(self):
        data=dash([balance("BTC","0.1")],[state("crypto:bitcoin","100","SEK",price_usd="10")])
        self.assertEqual(data["holdings"][0]["values"]["SEK"],"10.0")
        self.assertEqual(data["performance_summary"]["SEK"]["basis_count"],0)
        self.assertEqual(data["performance_summary"]["SEK"]["security_count"],1)

    async def test_order_and_removal(self):
        self.cache(timedelta(days=1))
        await self.update(sensor="sensor.test")
        d=await self.data()
        self.assertEqual(d["totals"]["SEK"]["estimated_value"],"20")
        self.assertIsNone(d["totals"]["SEK"]["value"])
        self.assertIsNone(d["performance_summary"]["SEK"].get("estimated_result"))
        self.assertEqual(d["totals"]["USD"]["missing_count"],2)
        d=await self.data([state("crypto:polyhedra-network","7","SEK")])
        self.assertEqual(d["totals"]["SEK"]["value"],"24")
        self.assertNotIn("estimated_value",d["totals"]["SEK"])
        self.sensor.state="unavailable"
        d=await self.data()
        self.assertEqual(d["totals"]["SEK"]["estimated_value"],"16")
        self.assertEqual(d["holdings"][-1]["fallback"]["SEK"]["kind"],"last")
        self.assertEqual((await self.data(now=NOW+timedelta(days=7)))["totals"]["SEK"]["estimated_value"],"18")
        self.assertNotIn("estimated_value",(await self.data(now=NOW+timedelta(days=8)))["totals"]["SEK"])
        await self.update(price="")
        self.assertFalse(settings(self.store))

    async def test_bad_data_and_no_future(self):
        self.cache(timedelta(days=-1))
        self.assertNotIn("estimated_value",(await self.data())["totals"]["SEK"])
        for bad in ["0","-1","1e10","NaN","inf",None]:
            with self.assertRaises(InvalidJournal):
                await self.update(price=bad)
        self.sensor.attributes["symbol"]="OTHER"
        with self.assertRaises(InvalidJournal):
            await self.update(sensor="sensor.test")
        self.sensor.attributes["symbol"]="ZKJ"
        self.sensor.last_updated=NOW-timedelta(hours=3)
        self.assertIsNone(sensor_quote(self.sensor,{"symbol":"ZKJ","instrument_id":None},NOW))
        self.sensor.last_updated=NOW
        self.sensor.attributes["currency"]="EUR"
        with self.assertRaises(InvalidJournal):
            await self.update(sensor="sensor.test")

    async def test_separate_series(self):
        self.assertTrue(self.store.record(await self.data()))
        await self.update()
        self.assertTrue(self.store.record(await self.data(now=NOW+timedelta(minutes=15))))
        self.assertTrue(self.store.record(await self.data([state("crypto:polyhedra-network","7","SEK")],NOW+timedelta(minutes=30))))
        h=self.store.history("24H","SEK",NOW+timedelta(minutes=30))
        self.assertEqual([x["v"] for x in h["points"]],["24"])
        self.assertEqual([x["v"] for x in h["series"]["estimated"]],["18"])
        self.assertEqual([x["v"] for x in h["series"]["partial"]],["10"])
        self.assertEqual(h["series"]["partial"][0]["missing"],["revx:ZKJ"])

    async def test_reconciled_result_is_estimate_only(self):
        self.balances=[balance("BTC","0.09")]
        ledger=Ledger(self.path.parent)
        status=dict(balance_stale=False,history_stale=False,history_complete=True,detail_complete=True)
        args=(ledger,self.balances,evidence(),status,dict(unique_transactions=1,references_with_revisions=0))
        preview(*args,preview(*args)["preview_token"],True)
        journal=ledger.snapshot(True)
        await self.update(key="revx:BTC",price="1200")
        d=build_dashboard(self.balances,status,[],NOW,args[-1],2,journal)
        await enrich(self.hass,self.store,d,[],NOW)
        perf=d["performance_summary"]["SEK"]
        # A known cost basis counts even when the primary quote is missing and
        # the unrealized result comes from a separately labelled fallback.
        self.assertEqual(perf["basis_count"],1)
        self.assertIsNone(d["holdings"][0]["cost_basis"]["currencies"]["SEK"]["unrealized"])
        # No historical FX means the cost basis in USD remains unavailable.
        self.assertEqual(d["performance_summary"]["USD"]["basis_count"],0)
        for k in ("estimated_result","estimated_pct","estimated_unrealized"):
            self.assertEqual(Decimal(perf[k]),Decimal("8"))
        self.assertIsNone(perf["total_result"])
        self.assertIsNone(perf["unrealized_holdings"])
        self.assertEqual(journal,ledger.snapshot(True))
