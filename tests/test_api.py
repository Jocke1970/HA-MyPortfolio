"""Contract tests with tiny HA HTTP stub; real HA runtime is an acceptance gate."""
import asyncio
from datetime import datetime, timezone
import importlib
import json
from types import ModuleType, SimpleNamespace
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
from aiohttp import web

ha = ModuleType("homeassistant")
components = ModuleType("homeassistant.components")
http = ModuleType("homeassistant.components.http")
http.HomeAssistantView = type("HomeAssistantView", (), {})
with patch.dict(sys.modules, {"homeassistant": ha, "homeassistant.components": components,
                              "homeassistant.components.http": http}):
    api_module = importlib.import_module("custom_components.my_portfolio.api")
    PortfolioView = api_module.PortfolioView


class FundTransactionTest(unittest.TestCase):
    def test_fund_filter_includes_fund_trades(self):
        journal={"accounts":[{"id":"a","name":"Nordnet"}],
                 "assets":[{"id":"cash:SEK","kind":"cash","symbol":"SEK"},{"id":"f","kind":"fund","symbol":"0P0001M5YO.ST"}],
                 "events":[{"at":"2026-01-01T00:00:00+00:00","kind":"buy","source":"nordnet_csv","postings":[
                     {"account":"a","asset":"cash:SEK","amount":"-100","role":"principal"},
                     {"account":"a","asset":"f","amount":"0.4","role":"principal"}]}]}
        self.assertEqual(api_module.transaction_page(journal,0,"fund")["count"],1)
        self.assertEqual(api_module.transaction_page(journal,0,"equity")["count"],0)


class Request(dict):
    content_type = "application/json"
    content_length = 60
    query = {}

    def __init__(self, *, admin, loaded=True, body=None):
        super().__init__(hass_user=SimpleNamespace(is_admin=admin))
        self.ledger = SimpleNamespace(path=Path(tempfile.gettempdir()) / "nonexistent_my_portfolio_test_mapping_dir" / "ledger.sqlite3", append=lambda data: [{"status": "inserted"}],
                                      history=lambda **kwargs: [])
        entry = SimpleNamespace(state=SimpleNamespace(value="loaded" if loaded else "not_loaded"), runtime_data=SimpleNamespace(ledger=self.ledger, revx=SimpleNamespace(
                                              status=lambda: {"mode":"read_only_preview"},
                                              preview_snapshot=lambda: {"booked":False, "balances":None, "status":{"balance_stale":True}})))

        async def execute(fn, *args):
            return fn(*args)
        self.app = {"hass": SimpleNamespace(config_entries=SimpleNamespace(async_entries=lambda _: [entry]),
                                            async_add_executor_job=execute)}
        self.body = body
        self.ledger.add_account = lambda data: True
        self.ledger.add_asset = lambda data: True

    async def json(self):
        return self.body


class ApiTest(unittest.TestCase):
    def test_denies_nonadmin_reads_and_writes(self):
        for method in (PortfolioView().get, PortfolioView().post):
            with self.assertRaises(web.HTTPForbidden):
                asyncio.run(method(Request(admin=False)))

    def test_unloaded(self):
        with self.assertRaises(web.HTTPServiceUnavailable):
            asyncio.run(PortfolioView().get(Request(admin=True, loaded=False)))

    def test_admin_manual_write(self):
        req = Request(admin=True, body={"action":"append","data":[]})
        response = asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(response.text), {"result":[{"status":"inserted"}]})

    def test_fee_confirmation_requires_admin_and_review(self):
        from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key
        from test_revolut_funding import RevolutFundingTest
        example=RevolutFundingTest();example.setUp()
        with tempfile.TemporaryDirectory() as directory:
            key=event_key(example.nok)
            body={"action":"confirm_trade_fee","data":{"key":key,"amount":"0.95","reviewed":True}}
            req=Request(admin=True,body=body);req.ledger.snapshot=lambda include_events=False: example.j
            rt=req.app["hass"].config_entries.async_entries(None)[0].runtime_data;rt.historical_fx=HistoricalFX(directory)
            with self.assertRaises(web.HTTPForbidden):
                asyncio.run(PortfolioView().post(Request(admin=False,body=body)))
            req.body={"action":"confirm_trade_fee","data":{**body["data"],"reviewed":False}}
            self.assertEqual(asyncio.run(PortfolioView().post(req)).status,400)
            req.body=body
            self.assertEqual(asyncio.run(PortfolioView().post(req)).status,200)
            self.assertEqual(rt.historical_fx.collect(example.j,None,datetime.now(timezone.utc))["confirmed_trade_fees"][key],"0.95")

    def test_invalid_action_and_payload_size(self):
        req = Request(admin=True, body={"action":"trade","data":{}})
        response = asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status, 400)
        req.content_length = 524289
        response = asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status, 400)

    def test_new_pp_import_actions_are_retired(self):
        for action in ("pp_preview", "pp_commit"):
            req = Request(admin=True, body={"action":action,"data":{}})
            response=asyncio.run(PortfolioView().post(req))
            self.assertEqual(response.status,400)
            self.assertEqual(json.loads(response.text)["error"],"Unknown action")

    def test_legacy_comparison_is_admin_and_read_only(self):
        from test_revolut_csv import TRADES
        journal={"accounts":[],"assets":[],"events":[],"event_count":0}
        body={"action":"legacy_compare","data":{"files":[TRADES],"broker":"revolut","timezone":"UTC"}}
        req=Request(admin=True,body=body)
        req.ledger.snapshot=lambda include_events=False: journal
        response=asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status,200)
        result=json.loads(response.text)
        self.assertTrue(result["read_only"]);self.assertFalse(result["can_replace"])
        self.assertEqual(journal["events"],[])
        with self.assertRaises(web.HTTPForbidden):
            asyncio.run(PortfolioView().post(Request(admin=False,body=body)))

    def test_legacy_simulation_is_admin_and_cannot_apply(self):
        from test_revolut_csv import TRADES
        journal={"accounts":[],"assets":[],"events":[],"event_count":0}
        body={"action":"legacy_simulate","data":{"files":[TRADES],"timezone":"UTC"}}
        req=Request(admin=True,body=body);req.ledger.snapshot=lambda include_events=False: journal
        response=asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status,200)
        result=json.loads(response.text)
        self.assertTrue(result["read_only"]);self.assertFalse(result["can_apply"])
        self.assertEqual(journal["events"],[])
        with self.assertRaises(web.HTTPForbidden):
            asyncio.run(PortfolioView().post(Request(admin=False,body=body)))
        req=Request(admin=True,body={"action":"legacy_simulate","data":{"files":[TRADES],"timezone":"UTC","apply":True}})
        self.assertEqual(asyncio.run(PortfolioView().post(req)).status,400)

    def test_nordnet_review_stores_statement_fx_without_rebooking(self):
        from tempfile import TemporaryDirectory
        from custom_components.my_portfolio.ledger import Ledger
        from custom_components.my_portfolio.historical_fx import HistoricalFX
        from test_nordnet_csv import export, BUY, DEPOSIT
        with TemporaryDirectory() as directory:
            book=Ledger(directory);fx=HistoricalFX(directory)
            request=Request(admin=True,body={"action":"nordnet_csv_preview","data":{"files":[export(BUY,DEPOSIT)],"timezone":"Europe/Stockholm","mappings":{}}})
            rt=request.app["hass"].config_entries.async_entries(None)[0].runtime_data
            rt.ledger=book;rt.historical_fx=fx
            with patch.dict(PortfolioView.post.__globals__,{'market_states':lambda hass: []}):
                first=json.loads(asyncio.run(PortfolioView().post(request)).text)
                self.assertEqual(first["fx_reference_count"],1)
                request.body={"action":"nordnet_csv_commit","data":{**request.body["data"],"preview_token":first["preview_token"],"reviewed":True}}
                saved=json.loads(asyncio.run(PortfolioView().post(request)).text)
            self.assertEqual(saved["fx_status"],"confirmed")
            self.assertEqual(book.snapshot()["event_count"],2)
            self.assertEqual(len(fx.collect(book.snapshot(True),None,datetime.now(timezone.utc))["market"]),1)

    def test_private_status_and_preview(self):
        for view, expected in (("revolut_x_status", {"mode":"read_only_preview"}),
                               ("revolut_x_preview", {"booked":False, "balances":None, "status":{"balance_stale":True}, "reconciliation":{"status":"not_configured","rows":[]}})):
            req = Request(admin=True)
            req.query = {"view": view}
            response = asyncio.run(PortfolioView().get(req))
            self.assertEqual(response.status, 200)
            self.assertEqual(json.loads(response.text), expected)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            req = Request(admin=False)
            req.query = {"view": view}
            with self.assertRaises(web.HTTPForbidden):
                asyncio.run(PortfolioView().get(req))


    def test_manual_balance_api_only_admin_and_cooldown(self):
        for started in (True, False):
            req = Request(admin=True, body={"action":"revx_refresh_balance","data":{}})
            runtime = req.app["hass"].config_entries.async_entries(None)[0].runtime_data
            async def refresh():
                return started
            runtime.manual_refresh = refresh
            resp = asyncio.run(PortfolioView().post(req))
            self.assertEqual(resp.status, 200 if started else 409)
            self.assertEqual(json.loads(resp.text)["started"], started)
        req = Request(admin=True, body={"action":"revx_refresh_balance","data":{"force":True}})
        self.assertEqual(asyncio.run(PortfolioView().post(req)).status, 400)
        with self.assertRaises(web.HTTPForbidden):
            asyncio.run(PortfolioView().post(Request(admin=False, body={"action":"revx_refresh_balance","data":{}})))

    def test_inbox_and_fee_diagnostics_admin(self):
        for view in ("revolut_x_inbox", "revolut_x_fee_diagnostics", "revolut_x_inbox_evidence"):
            req = Request(admin=True)
            req.query = {"view":view}
            rt = req.app["hass"].config_entries.async_entries(None)[0].runtime_data
            rt.revx.inbox = SimpleNamespace(summary=lambda: {"unique_transactions":4}, page=lambda **kwargs: [])
            rt.revx.balances = rt.revx.preview = None
            self.assertEqual(asyncio.run(PortfolioView().get(req)).status, 200)
            req = Request(admin=False)
            req.query = {"view":view}
            with self.assertRaises(web.HTTPForbidden):
                asyncio.run(PortfolioView().get(req))

    def test_journal_filters_and_net_received(self):
        req=Request(admin=True)
        items=[{"id":"cash","symbol":"SEK","kind":"cash"},{"id":"coin","symbol":"BTC","kind":"crypto"}]
        posts=[{"account":"a","asset":"cash","amount":"-100","role":"principal"},{"account":"a","asset":"coin","amount":"0.100001","role":"principal"},{"account":"a","asset":"coin","amount":"-0.000001","role":"fee"}]
        req.ledger.snapshot=lambda **kwargs:{"accounts":[{"id":"a","name":"Demo"}],"assets":items,"events":[
            {"at":"2026-01-01T00:00:00Z","kind":"deposit","source":"demo","postings":[{"account":"a","asset":"cash","amount":"100","role":"principal"}]},
            {"at":"2026-01-01T00:00:01Z","kind":"buy","source":"demo","postings":posts}]}
        req.query={"view":"journal_transactions","filter":"crypto"}
        resp=asyncio.run(PortfolioView().get(req))
        self.assertEqual(resp.status,200)
        d=json.loads(resp.text)
        self.assertEqual(d["count"],1)
        self.assertEqual(d["rows"][0]["net_received"],[{"asset":"BTC","amount":"0.100000"}])
        req.query["filter"]="deposit"
        self.assertEqual(json.loads(asyncio.run(PortfolioView().get(req)).text)["count"],1)
        req.query["filter"]="invalid"
        self.assertEqual(asyncio.run(PortfolioView().get(req)).status,400)
