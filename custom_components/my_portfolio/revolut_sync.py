"""Bounded read-only synchronization; persist only non-secret status metadata."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import time

from .providers.revolut_x import Client, DAY_MS, RevxError, history, load_credentials, normalize_balances, BALANCES

DEFAULT_OPTIONS = {"revx_enabled": False, "revx_poll_minutes": 15, "revx_history_days": 31}
PUBLIC_FIELDS = {"last_balance_attempt", "last_balance_success", "last_history_attempt", "last_history_success",
                 "balance_count", "nonzero_balance_count", "history_count", "history_complete", "detail_complete", "last_error", "error_stage", "http_status"}


def normalized_options(options):
    enabled = options.get("revx_enabled", False)
    poll = options.get("revx_poll_minutes", 15)
    days = options.get("revx_history_days", 31)
    if type(enabled) is not bool or type(poll) is not int or not 15 <= poll <= 120 or type(days) is not int or not 1 <= days <= 31:
        raise ValueError("Invalid Revolut X settings")
    return {"revx_enabled": enabled, "revx_poll_minutes": poll, "revx_history_days": days}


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
                 *, storage_ok=True, now_ms=None, monotonic=None):
        self.options = normalized_options(options)
        self._meta = dict(initial_status)
        self._store = store
        self._executor = executor
        self._client_factory = client_factory
        self._now_ms = now_ms or (lambda: time.time_ns() // 1_000_000)
        self._mono = monotonic or time.monotonic
        self.storage_ok = storage_ok
        self.balances = None
        self.preview = None
        self._last_history_attempt_mono = None
        self._last_balance_attempt_mono = None
        self._blocked = False
        self._balance_stale = True
        self._history_stale = True
        self._lock = asyncio.Lock()

    @property
    def enabled(self):
        return self.options["revx_enabled"]

    def status(self):
        return {"schema": 1, **self.options, **self._meta,
                "mode": "read_only_preview", "blocked_until_reload": self._blocked,
                "running": self._lock.locked(), "status_storage_ok": self.storage_ok,
                "balances_available_in_memory": self.balances is not None,
                "history_available_in_memory": self.preview is not None,
                "balance_stale": self._balance_stale,
                "history_stale": self._history_stale,
                "ledger_reconciliation": "explicit_mapping_required_see_preview",
                "history_poll_minutes": max(60, self.options["revx_poll_minutes"])}

    def preview_snapshot(self):
        return {"status": self.status(), "balances": self.balances, "history": self.preview,
                "booked": False, "notes": "List amounts and detail amounts are separate provider evidence; no fee or cash-flow inference."}

    def _error(self, stage, error):
        self._meta.update(last_error=error.code, error_stage=stage, http_status=error.http_status)
        if stage in ("credentials", "balances"):
            self._balance_stale = True
        self._history_stale = True
        if error.http_status in (401, 403):
            self._blocked = True

    async def poll(self):
        if not self.enabled or self._blocked or self._lock.locked():
            return False
        async with self._lock:
            now = self._mono()
            if self._last_balance_attempt_mono is not None and now - self._last_balance_attempt_mono < self.options["revx_poll_minutes"] * 60 - 1:
                return False
            self._last_balance_attempt_mono = now
            self._meta["last_balance_attempt"] = utc_now()
            stage = "credentials"
            try:
                client = await self._client_factory()
                stage = "balances"
                balances = normalize_balances(await client.get(BALANCES))
                self.balances = balances
                self._balance_stale = False
                self._meta.update(last_balance_success=utc_now(), balance_count=len(balances),
                                  nonzero_balance_count=sum(Decimal(row["total"]) != 0 for row in balances))
                if self._meta.get("error_stage") in (None, "credentials", "balances"):
                    self._meta.update(last_error=None, error_stage=None, http_status=None)
                if (self._last_history_attempt_mono is None or
                        now - self._last_history_attempt_mono >= max(60, self.options["revx_poll_minutes"]) * 60 - 1):
                    stage = "history"
                    self._last_history_attempt_mono = now
                    self._meta["last_history_attempt"] = utc_now()
                    end = self._now_ms()
                    result = await history(client, end - self.options["revx_history_days"] * DAY_MS, end)
                    self.preview = result
                    cov = result["coverage"]
                    self._history_stale = not cov["pagination_complete"]
                    self._meta.update(last_history_success=utc_now(), history_count=cov["unique_count"],
                                      history_complete=cov["pagination_complete"], detail_complete=cov["details_complete"],
                                      last_error=None, error_stage=None, http_status=None)
            except RevxError as error:
                self._error(stage, error)
            finally:
                # A failed write does not touch the private transaction journal.
                try:
                    await self._executor(self._store.write, dict(self._meta))
                    self.storage_ok = True
                except (OSError, ValueError):
                    self.storage_ok = False
        return True
