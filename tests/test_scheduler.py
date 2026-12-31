"""HA scheduling contract with callback dispatch stub; runtime HA still required."""
import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from custom_components.my_portfolio import async_setup_entry


class SchedulerTest(unittest.IsolatedAsyncioTestCase):
    async def test_interval_callbacks_run_on_loop_and_record_observations(self):
        loop = asyncio.get_running_loop()
        timers = {}
        polls = []
        cancelled = []
        tasks = []

        def callback(fn):
            fn._ha_callback = True
            return fn

        def track(hass, fn, interval):
            self.assertTrue(getattr(fn, "_ha_callback", False))
            timers[interval] = fn
            return lambda: cancelled.append(interval)

        def background(hass, coro, name):
            self.assertIs(asyncio.get_running_loop(), loop)
            task = asyncio.create_task(coro, name=name)
            tasks.append(task)
            return task

        async def executor(fn, *args):
            return await asyncio.to_thread(fn, *args)

        async def frontend(hass):
            return "registered"

        async def platforms(entry, names):
            pass

        class Sync:
            enabled = True
            balances = [{"currency": "SEK", "total": "10", "available": "10"}]

            def __init__(self, *args, **kwargs):
                pass

            def status(self):
                return {"balance_stale": False, "last_balance_success": datetime.now(timezone.utc).isoformat()}

            async def poll(self, *, manual=False):
                polls.append(manual)
                return True

        modules = {}
        for name, attrs in {
            "homeassistant.core": {"callback": callback},
            "homeassistant.exceptions": {"ConfigEntryNotReady": RuntimeError},
            "homeassistant.helpers.aiohttp_client": {"async_get_clientsession": lambda hass: None},
            "homeassistant.helpers.event": {"async_track_time_interval": track},
            "custom_components.my_portfolio.api": {"PortfolioView": object},
        }.items():
            mod = ModuleType(name)
            mod.__dict__.update(attrs)
            modules[name] = mod

        with TemporaryDirectory() as tmp, patch.dict(sys.modules, modules), \
                patch("custom_components.my_portfolio.revolut_sync.RevolutSync", Sync), \
                patch("custom_components.my_portfolio.dashboard.market_states", return_value=[]), \
                patch("custom_components.my_portfolio.frontend.async_register_frontend", frontend):
            hass = SimpleNamespace(config=SimpleNamespace(path=lambda _: tmp), data={},
                                   http=SimpleNamespace(register_view=lambda _: None),
                                   config_entries=SimpleNamespace(async_forward_entry_setups=platforms, async_entries=lambda domain: []),
                                   async_add_executor_job=executor)
            entry = SimpleNamespace(options={"revx_enabled": True}, async_create_background_task=background,
                                    async_on_unload=lambda _: None, add_update_listener=lambda _: None)
            await async_setup_entry(hass, entry)
            runtime = entry.runtime_data
            try:
                await asyncio.gather(*tasks)
                now = datetime.now(timezone.utc)
                self.assertEqual(polls, [False])
                self.assertEqual(runtime.valuations.history("ALL", "SEK", now)["observations"], 1)
                for interval, timer in timers.items():
                    timer(now)
                    timer(now)  # overlapping tick must not launch another task
                await asyncio.gather(*tasks)
                self.assertEqual(polls, [False, False])
                self.assertEqual(runtime.last_poll_timer, now.isoformat())
                self.assertEqual(runtime.last_valuation_timer, now.isoformat())
                self.assertEqual(len(tasks), 4)
                self.assertTrue(await runtime.manual_refresh())
                self.assertEqual(polls, [False, False, True])
            finally:
                await runtime.stop()
            self.assertCountEqual(cancelled, [timedelta(minutes=1), timedelta(minutes=15)])
