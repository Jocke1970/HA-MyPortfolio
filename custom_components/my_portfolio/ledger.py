"""Append-only actual portfolio journal. No market data or simulated orders."""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
import re
import sqlite3

SCHEMA = 1
KINDS = {"deposit", "withdrawal", "buy", "sell", "fx", "transfer", "dividend", "fee", "tax", "reversal"}
ROLES = {"principal", "fee", "tax"}
IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
FIAT = re.compile(r"[A-Z]{3}\Z")


class InvalidJournal(ValueError):
    """Invalid or conflicting input; messages intentionally omit private data."""


def ident(value):
    if not isinstance(value, str) or not IDENT.fullmatch(value):
        raise InvalidJournal("Invalid identifier")
    return value


def label(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 160:
        raise InvalidJournal("Invalid label")
    return value.strip()


def decimal_text(value):
    if not isinstance(value, str) or not re.fullmatch(r"[+-]?[0-9]{1,20}(?:\.[0-9]{1,18})?", value):
        raise InvalidJournal("Exact decimal string required (max 20+18 digits)")
    try:
        n = Decimal(value)
    except InvalidOperation:
        raise InvalidJournal("Invalid decimal") from None
    if not n:
        raise InvalidJournal("Zero posting is not allowed")
    return format(n, "f").rstrip("0").rstrip(".") if "." in format(n, "f") else format(n, "f")


def timestamp(value):
    if not isinstance(value, str) or len(value) > 40:
        raise InvalidJournal("Timezone-aware timestamp required")
    try:
        dt = datetime.fromisoformat(value)
        if dt.utcoffset() is None:
            raise ValueError()
        return dt.astimezone(timezone.utc).isoformat(timespec="microseconds")
    except (ValueError, OverflowError):
        raise InvalidJournal("Timezone-aware timestamp required") from None


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() or obj.keys() - set(required) - set(optional):
        raise InvalidJournal("Invalid object fields")


def normalize_account(row):
    fields(row, ("id", "name"))
    return {"id": ident(row["id"]), "name": label(row["name"])}


def normalize_asset(row):
    fields(row, ("id", "name", "symbol", "kind"), ("market_id",))
    kind = row["kind"]
    if kind not in ("cash", "equity", "crypto", "fund"):
        raise InvalidJournal("Invalid asset class")
    aid, symbol = ident(row["id"]), label(row["symbol"])
    market = row.get("market_id")
    if kind == "cash":
        if not FIAT.fullmatch(symbol) or aid != "cash:" + symbol or market is not None:
            raise InvalidJournal("Cash identity must be cash:ISO")
    elif market is not None:
        ident(market)
        if not market.startswith(kind + ":"):
            raise InvalidJournal("Market identity must match asset class")
    return {"id": aid, "name": label(row["name"]), "symbol": symbol, "kind": kind, "market_id": market}


def normalize_event(row):
    fields(row, ("source", "scope", "external_id", "kind", "at", "postings"), ("reverses",))
    kind = row["kind"]
    if kind not in KINDS:
        raise InvalidJournal("Unsupported transaction type")
    raw = row["postings"]
    if not isinstance(raw, list) or not 1 <= len(raw) <= 32:
        raise InvalidJournal("Invalid number of postings")
    posts = []
    for p in raw:
        fields(p, ("account", "asset", "amount"), ("role", "fx_to_sek", "fx_at", "fx_source"))
        role = p.get("role", "principal")
        if role not in ROLES:
            raise InvalidJournal("Invalid posting role")
        fx = p.get("fx_to_sek")
        if fx is not None:
            fx = decimal_text(fx)
            if Decimal(fx) <= 0 or not p.get("fx_at") or not p.get("fx_source"):
                raise InvalidJournal("FX requires positive rate, timestamp and source")
            fx_at, fx_source = timestamp(p["fx_at"]), label(p["fx_source"])
        else:
            if "fx_at" in p or "fx_source" in p:
                raise InvalidJournal("Incomplete FX evidence")
            fx_at = fx_source = None
        posts.append({"account": ident(p["account"]), "asset": ident(p["asset"]),
                      "amount": decimal_text(p["amount"]), "role": role,
                      "fx_to_sek": fx, "fx_at": fx_at, "fx_source": fx_source})
    if len({(p["account"], p["asset"], p["role"]) for p in posts}) != len(posts):
        raise InvalidJournal("Combine identical posting roles into one leg")
    at = timestamp(row["at"])
    if any(p["fx_at"] and p["fx_at"] > at for p in posts):
        raise InvalidJournal("FX observation cannot follow transaction")
    reverse = row.get("reverses")
    if (kind == "reversal") != (reverse is not None):
        raise InvalidJournal("Reversal requires original event id")
    return {"source": ident(row["source"]), "scope": ident(row["scope"]),
            "external_id": ident(row["external_id"]), "kind": kind, "at": at,
            "reverses": ident(reverse) if reverse is not None else None,
            "postings": sorted(posts, key=lambda p: (p["account"], p["asset"], p["role"]))}


class Ledger:
    def __init__(self, directory):
        root = Path(directory)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = root / "ledger.sqlite3"
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, SCHEMA):
                raise RuntimeError("Unsupported ledger schema")
            if version == 0:
                if db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchone():
                    raise RuntimeError("Unrecognized database; no changes made")
                for sql in (
                    "CREATE TABLE accounts (id TEXT PRIMARY KEY, payload TEXT NOT NULL)",
                    "CREATE TABLE assets (id TEXT PRIMARY KEY, payload TEXT NOT NULL)",
                    """CREATE TABLE events (
                        id TEXT PRIMARY KEY, source TEXT NOT NULL, scope TEXT NOT NULL,
                        external_id TEXT NOT NULL, at TEXT NOT NULL, fingerprint TEXT NOT NULL,
                        reverses TEXT UNIQUE REFERENCES events(id), payload TEXT NOT NULL,
                        UNIQUE(source, scope, external_id))""",
                    "CREATE INDEX event_fingerprint ON events(fingerprint)",
                    "CREATE INDEX event_time ON events(at,id)",
                    """CREATE TABLE postings (
                        event_id TEXT NOT NULL REFERENCES events(id), ordinal INTEGER NOT NULL,
                        account TEXT NOT NULL REFERENCES accounts(id), asset TEXT NOT NULL REFERENCES assets(id),
                        amount TEXT NOT NULL, PRIMARY KEY(event_id,ordinal))""",
                ):
                    db.execute(sql)
                for table in ("accounts", "assets", "events", "postings"):
                    for action in ("UPDATE", "DELETE"):
                        db.execute(f"CREATE TRIGGER immutable_{table}_{action.lower()} BEFORE {action} ON {table} BEGIN SELECT RAISE(ABORT,'immutable journal'); END")
                db.execute(f"PRAGMA user_version={SCHEMA}")
        self.path.chmod(0o600)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def _catalog(self, table, row):
        payload = canonical(row)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute(f"SELECT payload FROM {table} WHERE id=?", (row["id"],)).fetchone()
            if old:
                if old[0] != payload:
                    raise InvalidJournal("Catalog identity already exists with different metadata")
                return False
            db.execute(f"INSERT INTO {table} VALUES (?,?)", (row["id"], payload))
            return True

    def add_account(self, row):
        return self._catalog("accounts", normalize_account(row))

    def add_asset(self, row):
        return self._catalog("assets", normalize_asset(row))

    def append(self, rows):
        """Atomic batch; duplicates are skipped, ambiguous overlaps reject entire batch."""
        events = self._normalize_batch(rows)
        with closing(self.connect()) as db, db, localcontext() as ctx:
            ctx.prec = 80
            db.execute("BEGIN IMMEDIATE")
            return self._append_events(db, events)

    @staticmethod
    def _normalize_batch(rows):
        if not isinstance(rows, list) or not 1 <= len(rows) <= 500:
            raise InvalidJournal("Batch must contain 1–500 events")
        return [normalize_event(row) for row in rows]

    def import_batch(self, plan, *, preview=False, exclusive_account=None, expected_event_count=None):
        """Use identical validation for preview and commit, including catalogs."""
        accounts = [normalize_account(r) for r in plan["accounts"]]
        assets = [normalize_asset(r) for r in plan["assets"]]
        events = self._normalize_batch(plan["events"]) if plan["events"] else []
        with closing(self.connect()) as db, db, localcontext() as ctx:
            ctx.prec = 80
            db.execute("BEGIN IMMEDIATE")
            if expected_event_count is not None and db.execute("SELECT COUNT(*) FROM events").fetchone()[0]!=expected_event_count:
                raise InvalidJournal("Journal changed; preview again")
            for table, rows in (("accounts",accounts),("assets",assets)):
                for row in rows:
                    payload = canonical(row)
                    old = db.execute(f"SELECT payload FROM {table} WHERE id=?", (row["id"],)).fetchone()
                    if old is not None and old[0] != payload:
                        raise InvalidJournal("Catalog identity already exists with different metadata")
                    if old is None:
                        db.execute(f"INSERT INTO {table} VALUES (?,?)", (row["id"],payload))
            if exclusive_account is not None:
                planned = {digest([e[k] for k in ("source","scope","external_id")]) for e in events}
                existing = {r[0] for r in db.execute("SELECT DISTINCT event_id FROM postings WHERE account=?", (exclusive_account,))}
                if not existing <= planned:
                    raise InvalidJournal("Account has events outside this initial import; review required")
            result = self._append_events(db,events)
            if preview:
                db.rollback()
            return result

    def _append_events(self, db, events):
        result = []
        for event in events:
            payload = canonical(event)
            event_id = digest([event[k] for k in ("source", "scope", "external_id")])
            old = db.execute("SELECT payload FROM events WHERE id=?", (event_id,)).fetchone()
            if old:
                if old[0] != payload:
                    raise InvalidJournal("Conflicting external transaction identity")
                result.append({"id": event_id, "status": "duplicate"})
                continue
            self._validate(db, event)
            # Deliberately excludes source, external ID and FX evidence to detect overlap.
            fp = digest([event["at"], event["kind"], event["reverses"],
                         [{k: p[k] for k in ("account", "asset", "amount", "role")} for p in event["postings"]]])
            if db.execute("SELECT 1 FROM events WHERE fingerprint=?", (fp,)).fetchone():
                raise InvalidJournal("Possible duplicate across sources; review required")
            db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?)", (event_id, event["source"], event["scope"], event["external_id"], event["at"], fp, event["reverses"], payload))
            db.executemany("INSERT INTO postings VALUES (?,?,?,?,?)",
                           [(event_id, i, p["account"], p["asset"], p["amount"]) for i, p in enumerate(event["postings"])])
            result.append({"id": event_id, "status": "inserted"})
        return result

    @staticmethod
    def _validate(db, event):
        posts, kind = event["postings"], event["kind"]
        assets = {}
        for p in posts:
            if not db.execute("SELECT 1 FROM accounts WHERE id=?", (p["account"],)).fetchone():
                raise InvalidJournal("Unknown account")
            row = db.execute("SELECT payload FROM assets WHERE id=?", (p["asset"],)).fetchone()
            if not row:
                raise InvalidJournal("Unknown asset")
            assets[p["asset"]] = json.loads(row[0])["kind"]
            if p["asset"] == "cash:SEK" and p["fx_to_sek"] not in (None, "1"):
                raise InvalidJournal("SEK exchange rate must equal one")
            if assets[p["asset"]] != "cash" and p["fx_to_sek"] is not None:
                raise InvalidJournal("FX evidence belongs to cash legs")
        if kind == "reversal":
            old = db.execute("SELECT payload FROM events WHERE id=?", (event["reverses"],)).fetchone()
            if not old or db.execute("SELECT 1 FROM events WHERE reverses=?", (event["reverses"],)).fetchone():
                raise InvalidJournal("Unknown or already reversed event")
            original = json.loads(old[0])
            if original["kind"] == "reversal" or event["at"] < original["at"]:
                raise InvalidJournal("Invalid reversal date or target")
            expected = [{**p, "amount": decimal_text(format(-Decimal(p["amount"]), "f"))} for p in original["postings"]]
            if posts != expected:
                raise InvalidJournal("Reversal must exactly negate original postings")
            return
        principal = [p for p in posts if p["role"] == "principal"]
        if any(Decimal(p["amount"]) >= 0 for p in posts if p["role"] != "principal"):
            raise InvalidJournal("Fee and tax legs must be debits")
        if kind in ("fee", "tax"):
            if principal or any(p["role"] != kind for p in posts):
                raise InvalidJournal("Fee or tax event requires matching debit legs")
            return
        if not principal:
            raise InvalidJournal("Missing principal leg")
        if kind in ("deposit", "withdrawal", "dividend"):
            if len(principal) != 1 or (Decimal(principal[0]["amount"]) > 0) != (kind != "withdrawal"):
                raise InvalidJournal("Invalid external flow direction")
            if kind == "dividend" and assets[principal[0]["asset"]] != "cash":
                raise InvalidJournal("Dividend must be cash")
        elif kind in ("buy", "sell", "fx", "transfer"):
            if len(principal) != 2:
                raise InvalidJournal("Two principal legs required")
            debits = [p for p in principal if Decimal(p["amount"]) < 0]
            credits = [p for p in principal if Decimal(p["amount"]) > 0]
            if len(debits) != 1 or len(credits) != 1:
                raise InvalidJournal("One debit and one credit required")
            d, c = debits[0], credits[0]
            if kind == "transfer":
                if d["account"] == c["account"] or d["asset"] != c["asset"] or Decimal(d["amount"]) != -Decimal(c["amount"]):
                    raise InvalidJournal("Internal transfer must conserve the same asset")
            elif d["account"] != c["account"] or d["asset"] == c["asset"]:
                raise InvalidJournal("Trade or FX requires distinct assets in one account")
            elif kind == "fx" and (assets[d["asset"]] != "cash" or assets[c["asset"]] != "cash"):
                raise InvalidJournal("FX requires two cash currencies")
            elif kind == "buy" and (assets[d["asset"]] != "cash" or assets[c["asset"]] == "cash"):
                raise InvalidJournal("Buy requires cash debit and instrument credit")
            elif kind == "sell" and (assets[c["asset"]] != "cash" or assets[d["asset"]] == "cash"):
                raise InvalidJournal("Sell requires instrument debit and cash credit")

    def snapshot(self, include_events=False):
        """Consistent read; never claim balances are market valuations."""
        with closing(self.connect()) as db, db, localcontext() as ctx:
            ctx.prec = 80
            db.execute("BEGIN")
            accounts = [json.loads(p) for (p,) in db.execute("SELECT payload FROM accounts ORDER BY id")]
            assets = [json.loads(p) for (p,) in db.execute("SELECT payload FROM assets ORDER BY id")]
            totals = {}
            for account, asset, amount in db.execute("SELECT account,asset,amount FROM postings"):
                key = (account, asset)
                totals[key] = totals.get(key, Decimal(0)) + Decimal(amount)
            count = db.execute("SELECT count(*) FROM events").fetchone()[0]
            events = [json.loads(p) for (p,) in db.execute("SELECT payload FROM events ORDER BY at,id")] if include_events else None
        return {"schema": SCHEMA, "accounts": accounts, "assets": assets, "event_count": count,
                "balances": [{"account": a, "asset": s, "amount": format(v, "f")} for (a, s), v in sorted(totals.items())],
                "negative_balances": sum(v < 0 for v in totals.values()), **({"events":events} if include_events else {})}

    def history(self, *, limit=100, offset=0):
        if type(limit) is not int or not 1 <= limit <= 500 or type(offset) is not int or not 0 <= offset <= 1000000:
            raise InvalidJournal("Invalid history page")
        with closing(self.connect()) as db:
            rows = db.execute("SELECT id,payload FROM events ORDER BY at,id LIMIT ? OFFSET ?", (limit, offset))
            return [{"id": i, **json.loads(p)} for i, p in rows]
