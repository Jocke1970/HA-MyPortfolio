"""Bounded read-only synchronization; persist only non-secret status metadata."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone, timedelta
from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import sqlite3
import time

from .providers.revolut_x import Client, DAY_MS, RevxError, history, load_credentials, normalize_balances, BALANCES

BALANCE_MINUTES = 360
HISTORY_MINUTES = 720
MANUAL_MINUTES = 60
DEFAULT_OPTIONS = {"revx_enabled": False, "revx_poll_minutes": BALANCE_MINUTES, "revx_history_days": 31}
PUBLIC_FIELDS = {"last_balance_attempt", "last_balance_success", "last_history_attempt", "last_history_success",
                 "balance_count", "nonzero_balance_count", "history_count", "history_complete", "detail_complete", "last_error", "error_stage", "http_status", "schedule_version"}


def normalized_options(options):
    enabled = options.get("revx_enabled", False)
    days = options.get("revx_history_days", 31)
    if type(enabled) is not bool or type(days) is not int or not 1 <= days <= 31:
        raise ValueError("Invalid Revolut X settings")
    return {"revx_enabled": enabled, "revx_poll_minutes": BALANCE_MINUTES, "revx_history_days": days}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class StatusStore:
    """Atomic 0600 status file. Never store broker IDs, amounts or raw responses."""
    def __init__(self, directory):
        self.path = Path(directory) / "revx_status.json"

    def read(self):
        try:
            with self.path.open("rb") as stream:
                raw = stream.read(16385)
            if len(raw) > 16384:
                return {}, False
            data = json.loads(raw)
            if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("status"), dict):
                return {}, False
            # whitelist expected shape; avoid serving arbitrary file content
            return {k: v for k, v in data["status"].items()
                    if k in PUBLIC_FIELDS and (type(v) in (int, bool, str) or v is None)
                    and (not isinstance(v, str) or len(v) <= 64)}, True
        except FileNotFoundError:
            return {}, True
        except (OSError, ValueError):
            return {}, False

    def write(self, status):
        filtered = {k: v for k, v in status.items() if k in PUBLIC_FIELDS}
        fd, tmp = tempfile.mkstemp(prefix=".revx-status-", dir=self.path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump({"schema": 1, "status": filtered}, stream, allow_nan=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)


class RevolutSync:
    def __init__(self, options, initial_status, store, executor, client_factory,
                 *, storage_ok=True, now_ms=None, monotonic=None, inbox=None, cached=None):
        self.options = normalized_options(options)
        self._meta = dict(initial_status)
        self._store = store
        self._executor = executor
        self._client_factory = client_factory
        self._now_ms = now_ms or (lambda: time.time_ns() // 1_000_000)
        self.inbox = inbox
        self.storage_ok = storage_ok
        cache = cached or {}
        self.balances = cache.get("balances", {}).get("data")
        self.preview = cache.get("history", {}).get("data")
        self._balance_stale = self.balances is None or cache.get("balances", {}).get("at") != self._meta.get("last_balance_success")
        self._history_stale = self.preview is None or cache.get("history", {}).get("at") != self._meta.get("last_history_success")
        if self._meta.get("error_stage") in ("credentials", "balances", "storage"):
            self._balance_stale = True
        if self._meta.get("error_stage") in ("credentials", "history", "storage") or not self._meta.get("history_complete") or not self._meta.get("detail_complete"):
            self._history_stale = True
        self._blocked = False
        self._lock = asyncio.Lock()

    @property
    def enabled(self):
        return self.options["revx_enabled"]

    def _now(self):
        return datetime.fromtimestamp(self._now_ms() / 1000, timezone.utc)

    def _next(self, stage, minutes):
        # One-time upgrade bootstrap: b2 did not retain actual evidence.
        if self._meta.get("schedule_version") != 3:
            return None
        value = self._meta.get("last_" + stage + "_attempt")
        if not value:
            return None
        try:
            dt = datetime.fromisoformat(value)
            if dt.utcoffset() is None:
                return None
            return dt + timedelta(minutes=minutes)
        except (ValueError, TypeError, OverflowError):
            return None

    def _due(self, stage, minutes):
        next_at = self._next(stage, minutes)
        return next_at is None or self._now() >= next_at

    def _next_text(self, stage, minutes):
        value = self._next(stage, minutes)
        return value.isoformat() if value is not None else None

    def _stale(self, stage, minutes):
        if not self.enabled or getattr(self, "_" + stage + "_stale"):
            return True
        value = self._meta.get("last_" + stage + "_success")
        try:
            return self._now() >= datetime.fromisoformat(value) + timedelta(minutes=minutes)
        except (ValueError, TypeError):
            return True

    def status(self):
        return {"schema": 1, **self.options, **self._meta,
                "mode": "read_only_preview", "blocked_until_reload": self._blocked,
                "running": self._lock.locked(), "status_storage_ok": self.storage_ok,
                "balances_available_in_memory": self.balances is not None,
                "history_available_in_memory": self.preview is not None,
                "balance_stale": self._stale("balance", BALANCE_MINUTES),
                "history_stale": self._stale("history", HISTORY_MINUTES),
                "ledger_reconciliation": "explicit_mapping_required_see_preview",
                "history_poll_minutes": HISTORY_MINUTES, "manual_poll_minutes": MANUAL_MINUTES,
                "next_balance_poll": self._next_text("balance", BALANCE_MINUTES),
                "next_manual_balance_poll": self._next_text("balance", MANUAL_MINUTES),
                "next_history_poll": self._next_text("history", HISTORY_MINUTES),
                "manual_balance_available": self.enabled and not self._blocked and not self._lock.locked() and self._due("balance", MANUAL_MINUTES)}

    def preview_snapshot(self):
        return {"status": self.status(), "balances": self.balances, "history": self.preview,
                "booked": False, "notes": "List amounts and detail amounts are separate provider evidence; no fee or cash-flow inference."}

    def _error(self, stage, error):
        self._meta.update(last_error=error.code, error_stage=stage, http_status=error.http_status)
        if stage in ("credentials", "balances") or stage == "storage":
            self._balance_stale = True
        if stage in ("credentials", "history", "storage"):
            self._history_stale = True
        if error.http_status in (401, 403):
            self._blocked = True

    async def _persist(self):
        try:
            await self._executor(self._store.write, dict(self._meta))
            self.storage_ok = True
            return True
        except (OSError, ValueError):
            self.storage_ok = False
            return False

    async def poll(self, manual=False):
        if not self.enabled or self._blocked or self._lock.locked():
            return False
        async with self._lock:
            do_balance = self._due("balance", MANUAL_MINUTES if manual else BALANCE_MINUTES)
            do_history = not manual and self._due("history", HISTORY_MINUTES)
            if not do_balance and not do_history:
                return False
            if self._meta.get("schedule_version") != 3:
                # A manual bootstrap must not inherit the b2 hourly history timestamp.
                self._meta.pop("last_balance_attempt", None)
                self._meta.pop("last_history_attempt", None)
                self._meta["schedule_version"] = 3
            # Reserve all due attempts durably BEFORE touching the provider. A crash
            # or reload cannot bypass the limiter, even if an HTTP request fails.
            if do_balance:
                self._meta["last_balance_attempt"] = self._now().isoformat()
            if do_history:
                self._meta["last_history_attempt"] = self._now().isoformat()
            if not await self._persist():
                self._error("storage", RevxError("status_storage_unavailable"))
                return False
            stage = "credentials"
            try:
                client = await self._client_factory()
                if do_balance:
                    stage = "balances"
                    balances = normalize_balances(await client.get(BALANCES))
                    at = self._now().isoformat()
                    if self.inbox is not None:
                        await self._executor(self.inbox.save, "balances", balances, at)
                    self.balances = balances
                    self._balance_stale = False
                    self._meta.update(last_balance_success=at, balance_count=len(balances),
                                      nonzero_balance_count=sum(Decimal(row["total"]) != 0 for row in balances))
                    if self._meta.get("error_stage") in (None, "credentials", "balances", "storage"):
                        self._meta.update(last_error=None, error_stage=None, http_status=None)
                if do_history:
                    stage = "history"
                    end = self._now_ms()
                    result = await history(client, end - self.options["revx_history_days"] * DAY_MS, end)
                    at = self._now().isoformat()
                    if self.inbox is not None:
                        await self._executor(self.inbox.save, "history", result, at)
                    self.preview = result
                    cov = result["coverage"]
                    self._history_stale = not (cov["pagination_complete"] and cov["details_complete"])
                    self._meta.update(last_history_success=at, history_count=cov["unique_count"],
                                      history_complete=cov["pagination_complete"], detail_complete=cov["details_complete"],
                                      last_error=None, error_stage=None, http_status=None)
            except RevxError as error:
                self._error(stage, error)
            except (OSError, sqlite3.Error, ValueError):
                self._error(stage, RevxError("private_storage_unavailable"))
            finally:
                await self._persist()
        return True
