"""Private persistent broker evidence, deliberately separate from the journal."""
from contextlib import closing
from decimal import Decimal, localcontext
import json
from pathlib import Path
import sqlite3

from .ledger import canonical, digest


class Inbox:
    def __init__(self, directory):
        self.path = Path(directory) / "revx_inbox.sqlite3"
        with closing(self.connect()) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS evidence (reference TEXT NOT NULL, fingerprint TEXT NOT NULL, payload TEXT NOT NULL, observed_at TEXT NOT NULL, PRIMARY KEY(reference,fingerprint))")
            db.execute("CREATE TABLE IF NOT EXISTS snapshots (kind TEXT PRIMARY KEY, payload TEXT NOT NULL, observed_at TEXT NOT NULL)")
        self.path.chmod(0o600)

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def save(self, kind, value, at):
        if kind not in ("balances", "history"):
            raise ValueError("Invalid snapshot type")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if kind == "history":
                for row in value["rows"]:
                    db.execute("INSERT OR IGNORE INTO evidence VALUES (?,?,?,?)",
                               (row["reference"], digest(row), canonical(row), at))
            db.execute("INSERT INTO snapshots VALUES (?,?,?) ON CONFLICT(kind) DO UPDATE SET payload=excluded.payload, observed_at=excluded.observed_at",
                       (kind, canonical(value), at))

    def load(self):
        with closing(self.connect()) as db:
            return {kind: {"data": json.loads(payload), "at": at}
                    for kind, payload, at in db.execute("SELECT kind,payload,observed_at FROM snapshots")}

    def summary(self, journal=None):
        # Multiple observations of a reference are evidence revisions, not extra trades.
        with closing(self.connect()) as db, db:
            db.execute("BEGIN")
            count, versions, conflicts = db.execute(
                "SELECT COUNT(*), COALESCE(SUM(n),0), COALESCE(SUM(n>1),0) FROM (SELECT COUNT(*) n FROM evidence GROUP BY reference)"
            ).fetchone()
            observations = None
            if journal and any(e.get("source")=="revolut_x_csv" for e in journal.get("events", [])) and not conflicts and count<=5000:
                observations = [json.loads(payload) for (payload,) in db.execute("SELECT payload FROM evidence")]
        result = {"unique_transactions": count, "evidence_versions": versions,
                "references_with_revisions": conflicts, "journal_booking": "blocked_pending_verification"}
        if observations is not None:
            from .revx_reconcile import match_observations
            result["csv_observations_match"] = match_observations(journal, observations)
        return result

    def booking_summary(self):
        # Private internal set, derived in one consistent read. Never included in status API.
        with closing(self.connect()) as db,db:
            db.execute("BEGIN")
            refs=list(db.execute("SELECT reference,COUNT(*) FROM evidence GROUP BY reference"))
        return {"unique_transactions":len(refs),"references_with_revisions":sum(n>1 for _,n in refs),
                "references":{r for r,_ in refs}}

    def page(self, limit=100, offset=0):
        if not 1 <= limit <= 500 or not 0 <= offset <= 1000000:
            raise ValueError("Invalid inbox page")
        with closing(self.connect()) as db:
            rows = db.execute("SELECT reference,payload,observed_at FROM evidence ORDER BY observed_at,reference,fingerprint LIMIT ? OFFSET ?", (limit, offset))
            return [{"observation": json.loads(payload), "observed_at": at} for _, payload, at in rows]


def fee_diagnostics(balances, history):
    """Only relationship checks; no amount, currency, identity or booking inference."""
    if balances is None or history is None:
        return {"status": "unavailable"}
    gross, net = {}, {}
    observations = []
    eligible = True
    with localcontext() as ctx:
        ctx.prec = 100
        for row in history["rows"]:
            listing, detail = row["list"], row["detail"]
            if not detail or detail["type"] != "buy" or detail["status"] != "completed":
                eligible = False
                continue
            src, dst = detail["source"], detail["destination"]
            if not src or not dst or not listing["source"] or not listing["destination"]:
                eligible = False
                continue
            same_identity = all(listing[s][k] == detail[s][k] for s in ("source","destination") for k in ("account_type","currency"))
            amount, fee = Decimal(dst["amount"]), Decimal(dst["fee"]) if dst["fee"] is not None else None
            valid = (same_identity and src["account_type"] == "revolut" and dst["account_type"] == "revolut_x"
                     and src["currency"] != dst["currency"] and Decimal(src["amount"]) > 0
                     and amount > 0 and fee is not None and 0 <= fee < amount
                     and dst["fee_currency"] == dst["currency"] and src["fee"] is None)
            observed = {"source_account": src["account_type"], "destination_account": dst["account_type"],
                        "source_amount_matches_detail": Decimal(listing["source"]["amount"]) == Decimal(src["amount"]),
                        "destination_amount_matches_detail": Decimal(listing["destination"]["amount"]) == amount,
                        "destination_list_equals_detail_minus_fee": fee is not None and Decimal(listing["destination"]["amount"]) == amount-fee,
                        "destination_list_equals_detail_plus_fee": fee is not None and Decimal(listing["destination"]["amount"]) == amount+fee,
                        "destination_fee_nonzero": fee is not None and fee != 0, "eligible_shape": valid}
            observations.append(observed)
            if not valid:
                eligible = False
                continue
            currency = dst["currency"]
            gross[currency] = gross.get(currency, Decimal(0)) + amount
            net[currency] = net.get(currency, Decimal(0)) + amount - fee
        counts = {k: 0 for k in ("gross_only","net_only","both","neither","not_reported")}
        actual = {b["currency"]: Decimal(b["total"]) for b in balances}
        if eligible and history["coverage"]["pagination_complete"] and history["coverage"]["details_complete"]:
            for currency in gross:
                if currency not in actual:
                    key = "not_reported"
                else:
                    a, b = actual[currency] == gross[currency], actual[currency] == net[currency]
                    key = "both" if a and b else "gross_only" if a else "net_only" if b else "neither"
                counts[key] += 1
        else:
            eligible = False
    return {"status": "diagnostic_only", "eligible_window_shape": eligible,
            "observations": observations, "zero_opening_balance_hypothesis": counts,
            "note": "A balance match is not proof of opening balances, fee semantics or lifetime coverage. No journal entries created."}
