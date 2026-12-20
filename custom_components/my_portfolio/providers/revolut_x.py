"""GET-only Revolut X account adapter. No order placement or journal mutations."""
from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time
from urllib.parse import urlencode
from uuid import UUID

import aiohttp
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from yarl import URL

BASE = "https://revx.revolut.com"
BALANCES = "/api/1.0/balances"
TRANSACTIONS = "/api/1.0/transactions"
DAY_MS = 86_400_000
WINDOW_MS = 7 * DAY_MS
MAX_PAGES = 5
PAGE_SIZE = 20
DETAIL_LIMIT = 50
RESPONSE_BYTES = 2_000_000
CURRENCY = re.compile(r"[A-Z0-9][A-Z0-9._-]{0,15}\Z")
AMOUNT = re.compile(r"[0-9]{1,24}(?:\.[0-9]{1,24})?\Z")
SAFE_NAME = re.compile(r"[a-z0-9_]{1,48}\Z")


class RevxError(RuntimeError):
    """Sanitized error: no server body, identifier, account or credential."""
    def __init__(self, code, http_status=None):
        super().__init__(code)
        self.code = code
        self.http_status = http_status


def _uuid(value):
    if not isinstance(value, str):
        raise RevxError("invalid_transaction_id")
    try:
        if str(UUID(value)) != value.lower():
            raise ValueError
        return value.lower()
    except ValueError:
        raise RevxError("invalid_transaction_id") from None


def allowed(path):
    if path in (BALANCES, TRANSACTIONS):
        return True
    if isinstance(path, str) and path.startswith(TRANSACTIONS + "/"):
        try:
            _uuid(path[len(TRANSACTIONS) + 1:])
            return True
        except RevxError:
            pass
    return False


def sign(key, stamp, path, query):
    if not allowed(path):
        raise RevxError("endpoint_blocked")
    return base64.b64encode(key.sign((stamp + "GET" + path + query).encode())).decode("ascii")


def _secret(path, limit):
    # Fixed local filenames, no symlinks, no group/world permissions.
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            st = os.fstat(stream.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_mode & 0o077:
                raise RevxError("credential_permissions")
            data = stream.read(limit + 1)
            if not data or len(data) > limit:
                raise RevxError("credential_format")
            return data
    except OSError:
        raise RevxError("credentials_unavailable") from None


@dataclass(frozen=True, repr=False)
class Credentials:
    key_id: str
    private_key: Ed25519PrivateKey


def load_credentials(directory):
    root = Path(directory)
    try:
        key_id = _secret(root / "revx-api.key", 256).decode("ascii").strip()
        if not re.fullmatch(r"[A-Za-z0-9]{64}", key_id):
            raise RevxError("credential_format")
        private = load_pem_private_key(_secret(root / "revx-private.pem", 4096), password=None)
        if not isinstance(private, Ed25519PrivateKey):
            raise RevxError("credential_format")
    except (ValueError, TypeError, UnsupportedAlgorithm):
        raise RevxError("credential_format") from None
    return Credentials(key_id, private)


class Client:
    def __init__(self, session, credentials):
        self._session = session
        self._credentials = credentials
        self._last_request = None
        self._request_lock = asyncio.Lock()

    async def get(self, path, params=()):
        if not allowed(path):
            raise RevxError("endpoint_blocked")
        query = urlencode(params)
        url = URL(BASE + path + ("?" + query if query else ""), encoded=True)
        async with self._request_lock:
            # At most ten starts/second, below the documented budget.
            if self._last_request is not None:
                pause = 0.1 - (time.monotonic() - self._last_request)
                if pause > 0:
                    await asyncio.sleep(pause)
            self._last_request = time.monotonic()
            stamp = str(time.time_ns() // 1_000_000)
            headers = {"X-Revx-API-Key": self._credentials.key_id,
                       "X-Revx-Timestamp": stamp,
                       "X-Revx-Signature": sign(self._credentials.private_key, stamp, path, query),
                       "Accept": "application/json"}
            try:
                async with self._session.get(url, headers=headers, allow_redirects=False,
                                             timeout=aiohttp.ClientTimeout(total=20)) as response:
                    if response.status != 200:
                        raise RevxError("http_error", response.status)
                    raw = bytearray()
                    async for chunk in response.content.iter_chunked(65536):
                        raw.extend(chunk)
                        if len(raw) > RESPONSE_BYTES:
                            raise RevxError("response_too_large")
                    return json.loads(raw)
            except (aiohttp.ClientError, TimeoutError, ValueError):
                raise RevxError("network_or_invalid_json") from None


def _currency(value):
    if not isinstance(value, str) or not CURRENCY.fullmatch(value):
        raise RevxError("invalid_currency")
    return value


def _amount(value):
    if not isinstance(value, str) or not AMOUNT.fullmatch(value):
        raise RevxError("invalid_amount")
    return value


def _code(value):
    if not isinstance(value, str) or not SAFE_NAME.fullmatch(value):
        raise RevxError("invalid_code")
    return value


def _millis(value):
    if type(value) is not int or not 0 <= value <= 253402300799999:
        raise RevxError("invalid_timestamp")
    return value


def normalize_balances(payload):
    if not isinstance(payload, list) or len(payload) > 2000:
        raise RevxError("invalid_balances")
    out = {}
    for row in payload:
        if not isinstance(row, dict):
            raise RevxError("invalid_balance")
        currency = _currency(row.get("currency"))
        if currency in out:
            raise RevxError("ambiguous_currency_balance")
        amounts = {k: _amount(row.get(k)) for k in ("available", "reserved", "total")}
        if row.get("staked") is not None:
            amounts["staked"] = _amount(row["staked"])
        # Diagnostics only: do not infer missing components or repair totals.
        out[currency] = {"currency": currency, **amounts}
    return sorted(out.values(), key=lambda row: row["currency"])


def _leg(row):
    if row is None:
        return None
    if not isinstance(row, dict):
        raise RevxError("invalid_leg")
    account = row.get("account")
    if account is not None and not isinstance(account, dict):
        raise RevxError("invalid_account")
    acct_type = account.get("type") if account else None
    leg = {"currency": _currency(row.get("currency")), "amount": _amount(row.get("amount")),
           "account_type": _code(acct_type) if acct_type is not None else None}
    # Missing fee means unknown, not zero. Preserve list and detail independently.
    fee = row.get("fee")
    fee_currency = row.get("fee_currency")
    if (fee is None) != (fee_currency is None):
        raise RevxError("incomplete_fee")
    leg.update(fee=_amount(fee) if fee is not None else None,
               fee_currency=_currency(fee_currency) if fee_currency is not None else None)
    return leg


def normalize_transaction(row):
    if not isinstance(row, dict):
        raise RevxError("invalid_transaction")
    identity = _uuid(row.get("id"))
    created = _millis(row.get("created_date"))
    processed = row.get("processed_date")
    return {"id": identity, "type": _code(row.get("type")), "status": _code(row.get("status")),
            "created_date": created, "processed_date": _millis(processed) if processed is not None else None,
            "source": _leg(row.get("source")), "destination": _leg(row.get("destination")),
            "order_id_present": row.get("order_id") is not None}


def private_preview(summary, detail=None):
    """Only private admin preview; account names/addresses/broker IDs omitted."""
    if detail is not None and (summary["id"], summary["type"], summary["status"]) != (detail["id"], detail["type"], detail["status"]):
        raise RevxError("transaction_changed")
    def redact(source):
        if source is None:
            return None
        return {key: value for key, value in source.items() if key != "id"}
    return {"reference": hashlib.sha256(summary["id"].encode()).hexdigest(),
            "list": redact(summary), "detail": redact(detail),
            "booking_status": "preview_only"}


def windows(start, end):
    if type(start) is not int or type(end) is not int or not 0 <= start < end or end - start > 31 * DAY_MS:
        raise RevxError("invalid_history_range")
    while start < end:
        right = min(start + WINDOW_MS, end)
        yield start, right
        start = right


async def history(client, start, end):
    ranges = list(windows(start, end))
    unique = {}
    raw_count = completed = 0
    for left, right in ranges:
        cursor = None
        seen = set()
        for _ in range(MAX_PAGES):
            params = [("start_date", left), ("end_date", right), ("limit", PAGE_SIZE)]
            if cursor:
                params.append(("cursor", cursor))
            payload = await client.get(TRANSACTIONS, params)
            if not isinstance(payload, dict) or not isinstance(payload.get("data"), list) or not isinstance(payload.get("metadata"), dict):
                raise RevxError("invalid_transaction_page")
            if len(payload["data"]) > PAGE_SIZE:
                raise RevxError("oversized_transaction_page")
            for raw in payload["data"]:
                row = normalize_transaction(raw)
                raw_count += 1
                old = unique.get(row["id"])
                if old is not None and old != row:
                    raise RevxError("conflicting_transaction_snapshot")
                unique[row["id"]] = row
            cursor = payload["metadata"].get("next_cursor")
            if cursor is None or cursor == "":
                completed += 1
                break
            if not isinstance(cursor, str) or len(cursor) > 2048 or cursor in seen:
                raise RevxError("invalid_cursor")
            seen.add(cursor)
    ordered = sorted(unique.values(), key=lambda r: (r["processed_date"] or r["created_date"], r["id"]), reverse=True)
    # Fetch details for newest bounded sample. Never infer fees for the remaining rows.
    preview = []
    for idx, row in enumerate(ordered):
        detail = None
        if idx < DETAIL_LIMIT:
            raw = await client.get(TRANSACTIONS + "/" + row["id"])
            detail = normalize_transaction(raw)
        preview.append(private_preview(row, detail))
    counts = {}
    for row in ordered:
        counts[row["type"]] = counts.get(row["type"], 0) + 1
    return {"rows": preview, "coverage": {"windows_total": len(ranges), "windows_complete": completed,
             "pagination_complete": completed == len(ranges), "raw_count": raw_count,
             "unique_count": len(ordered), "details_count": min(DETAIL_LIMIT, len(ordered)),
             "details_complete": len(ordered) <= DETAIL_LIMIT, "type_counts": counts,
             "start_ms": start, "end_ms": end}}
