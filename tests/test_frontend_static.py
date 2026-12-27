"""Logo routes are local and registered with the card."""
import asyncio
import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from custom_components.my_portfolio.frontend import async_register_frontend


class StaticRoutesTest(unittest.TestCase):
    def test_account_logo_routes(self):
        ha=ModuleType('homeassistant');components=ModuleType('homeassistant.components');http=ModuleType('homeassistant.components.http')
        http.StaticPathConfig=lambda url,path,cache:SimpleNamespace(url=url,path=path,cache=cache)
        captured=[]
        async def register(paths):captured.extend(paths)
        hass=SimpleNamespace(data={},http=SimpleNamespace(async_register_static_paths=register))
        with patch.dict(sys.modules,{'homeassistant':ha,'homeassistant.components':components,'homeassistant.components.http':http}):
            self.assertEqual(asyncio.run(async_register_frontend(hass)),'manual_required')
        by_url={p.url:p for p in captured}
        for url in ('/my_portfolio/nordnet.webp','/my_portfolio/revolut.svg'):
            self.assertIn(url,by_url)
            self.assertTrue(Path(by_url[url].path).is_file())
