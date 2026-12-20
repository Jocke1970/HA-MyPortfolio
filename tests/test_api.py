"""Contract tests with tiny HA HTTP stub; real HA runtime is an acceptance gate."""
import asyncio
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
    PortfolioView = importlib.import_module("custom_components.my_portfolio.api").PortfolioView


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

    def test_invalid_action_and_payload_size(self):
        req = Request(admin=True, body={"action":"trade","data":{}})
        response = asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status, 400)
        req.content_length = 524289
        response = asyncio.run(PortfolioView().post(req))
        self.assertEqual(response.status, 400)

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
