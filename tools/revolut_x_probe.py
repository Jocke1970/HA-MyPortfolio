#!/usr/bin/env python3
"""Read-only, bounded diagnostics. No account data or credentials written to disk."""
import argparse
import base64
import getpass
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from uuid import UUID

BASE = "https://revx.revolut.com"
LIST_PATHS = ("/api/1.0/transactions", "/api/1.0/orders/historical")
FIXED = {"/api/1.0/balances", *LIST_PATHS}
DAY_MS = 86_400_000
WINDOW_DAYS = 7
DETAIL_PREFIXES = ("/api/1.0/transactions/", "/api/1.0/orders/fills/")


def allowed(path):
    if path in FIXED:
        return True
    for prefix in DETAIL_PREFIXES:
        if path.startswith(prefix):
            try:
                tail = path[len(prefix):]
                return str(UUID(tail)) == tail.lower()
            except ValueError:
                return False
    return False


def sign(key, timestamp, path, query):
    if not allowed(path):
        raise ValueError("Endpoint not allowlisted")
    msg = (timestamp + "GET" + path + query).encode("utf-8")
    return base64.b64encode(key.sign(msg)).decode("ascii")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class ProbeError(RuntimeError):
    pass


class Reader:
    def __init__(self, key_id, signing_key):
        if not re.fullmatch(r"[A-Za-z0-9]{64}", key_id):
            raise ValueError("Unexpected API key format")
        self.key_id = key_id
        self.signing_key = signing_key
        self.opener = build_opener(NoRedirect())

    def get(self, path, params=()):
        if not allowed(path):
            raise ValueError("Endpoint not allowlisted")
        query = urlencode(params)
        stamp = str(time.time_ns() // 1_000_000)
        req = Request(BASE + path + ("?" + query if query else ""), method="GET",
                      headers={"X-Revx-API-Key": self.key_id, "X-Revx-Timestamp": stamp,
                               "X-Revx-Signature": sign(self.signing_key, stamp, path, query),
                               "Accept": "application/json"})
        try:
            with self.opener.open(req, timeout=20) as res:
                raw = res.read(2_000_001)
                if len(raw) > 2_000_000:
                    raise ProbeError("Response exceeds probe limit")
                return json.loads(raw)
        except HTTPError as exc:
            code = exc.code
            exc.close()
            raise ProbeError(f"HTTP {code}; stopped without retry") from None
        except (URLError, TimeoutError, ValueError):
            raise ProbeError("Network or invalid response; stopped") from None


def pages(reader, path, start, end, max_pages):
    if path not in LIST_PATHS:
        raise ValueError("Unsupported paginated endpoint")
    rows, seen = [], set()
    cursor = None
    for _ in range(max_pages):
        params = [("start_date", start), ("end_date", end), ("limit", 20)]
        if cursor:
            params.append(("cursor", cursor))
        payload = reader.get(path, params)
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list) or not isinstance(payload.get("metadata"), dict):
            raise ProbeError("Unrecognized page shape")
        if any(not isinstance(row, dict) for row in payload["data"]):
            raise ProbeError("Unrecognized row shape")
        rows.extend(payload["data"])
        cursor = payload["metadata"].get("next_cursor")
        if not cursor:
            return rows, True
        if not isinstance(cursor, str) or len(cursor) > 2048 or cursor in seen:
            raise ProbeError("Invalid or repeated cursor")
        seen.add(cursor)
    return rows, False


def windows(start, end):
    """Fixed bounded subranges, with shared boundary to avoid millisecond gaps."""
    if type(start) is not int or type(end) is not int or not 0 <= start < end or end - start > 31 * DAY_MS:
        raise ValueError("Invalid probe range")
    while start < end:
        stop = min(start + WINDOW_DAYS * DAY_MS, end)
        yield start, stop
        start = stop


def windowed_pages(reader, path, start, end, max_pages):
    ranges = list(windows(start, end))
    rows, completed, processed = [], 0, 0
    for i, (left, right) in enumerate(ranges, 1):
        try:
            page_rows, complete = pages(reader, path, left, right, max_pages)
        except ProbeError as exc:
            return rows, {"windows_total": len(ranges), "windows_checked": processed,
                          "windows_complete": completed, "error": f"Window {i}: {exc}"}
        rows.extend(page_rows)
        processed += 1
        completed += int(complete)
    return rows, {"windows_total": len(ranges), "windows_checked": processed, "windows_complete": completed}


def safe_counts(rows, field, known):
    seen, counts = set(), {}
    for row in rows:
        identity = row.get("id") or row.get("venue_order_id")
        if isinstance(identity, str):
            if identity in seen:
                continue
            seen.add(identity)
        value = row.get(field)
        bucket = value if isinstance(value, str) and value in known else "other_or_missing"
        counts[bucket] = counts.get(bucket, 0) + 1
    return counts


def summarize(rows, complete):
    # Counts and field names only; never identifiers, amount, balance or source account.
    keys = sorted({k for row in rows for k in row})
    ids = [row.get("id") or row.get("venue_order_id") for row in rows]
    valid = [i for i in ids if isinstance(i, str)]
    return {"rows": len(rows), "pagination_complete_in_requested_window": complete,
            "rows_with_id": len(valid), "unique_ids": len(set(valid)), "observed_fields": keys}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-key", required=True, type=Path)
    parser.add_argument("--days", type=int, default=7, choices=range(1, 32), metavar="1–31")
    parser.add_argument("--max-pages", type=int, default=2, choices=range(1, 6), metavar="1–5")
    args = parser.parse_args()
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    try:
        if args.private_key.stat().st_mode & 0o077:
            raise ValueError("Private key file permissions must be 0600 or stricter")
        key = load_pem_private_key(args.private_key.read_bytes(), password=None)
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("Expected Ed25519 key")
        reader = Reader(getpass.getpass("Revolut X read-only API key: ").strip(), key)
    except (OSError, ValueError, TypeError):
        print("Key setup failed; check key type, permissions and API key format.", file=sys.stderr)
        return 2
    end = int(time.time() * 1000)
    start = end - args.days * DAY_MS
    report = {"requested_days": args.days, "window_days": WINDOW_DAYS, "results": {}}
    stage = "balances"
    try:
        balances = reader.get("/api/1.0/balances")
        if not isinstance(balances, list) or any(not isinstance(row, dict) for row in balances):
            raise ProbeError("Unrecognized balance shape")
        report["results"]["balances"] = summarize(balances, True)
        for label, path in (("transactions", LIST_PATHS[0]), ("historical_orders", LIST_PATHS[1])):
            stage = label
            rows, coverage = windowed_pages(reader, path, start, end, args.max_pages)
            complete = coverage["windows_complete"] == coverage["windows_total"]
            result = summarize(rows, complete)
            result.update(coverage)
            if label == "transactions":
                result["type_counts"] = safe_counts(rows, "type", {"buy", "sell", "receive", "send", "stake", "un_stake", "reward", "deposit", "withdrawal", "transfer"})
                result["status_counts"] = safe_counts(rows, "status", {"completed", "pending", "cancelled", "failed", "reverted"})
            report["results"][label] = result
            if "error" in coverage:
                raise ProbeError(coverage["error"])
            prefix = DETAIL_PREFIXES[0 if label == "transactions" else 1]
            for row in rows:
                identifier = row.get("id") or row.get("venue_order_id")
                if isinstance(identifier, str) and allowed(prefix + identifier):
                    stage = label + "_detail"
                    detail = reader.get(prefix + identifier)
                    info = {"fields": sorted(detail) if isinstance(detail, dict) else [], "response_type": type(detail).__name__}
                    if isinstance(detail, dict):
                        for leg in ("source", "destination"):
                            if isinstance(detail.get(leg), dict):
                                info[leg + "_fields"] = sorted(detail[leg])
                        fills = detail.get("data")
                        if isinstance(fills, list):
                            info["fill_count"] = len(fills)
                            info["fill_fields"] = sorted({k for f in fills if isinstance(f, dict) for k in f})
                    report["results"][label + "_detail"] = info
                    break
    except ProbeError as exc:
        report["stopped"] = f"{stage}: {exc}"
    print(json.dumps(report, indent=2))
    return 1 if "stopped" in report else 0


if __name__ == "__main__":
    sys.exit(main())
