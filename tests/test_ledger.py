from datetime import datetime, timezone
from decimal import Decimal
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.providers.market_insights_bridge import select_quote

AT = "2026-01-03T10:00:00+01:00"


def p(asset, amount, account="a", role="principal", **kw):
    return dict(account=account, asset=asset, amount=amount, role=role, **kw)


def event(eid, kind, *postings, **kw):
    return dict(source=kw.pop("source", "manual"), scope="a", external_id=eid, kind=kind,
                at=kw.pop("at", AT), postings=list(postings), **kw)


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Ledger(self.temp.name)
        for account in ("a", "b"):
            self.db.add_account({"id": account, "name": account})
        for asset, symbol, kind in [("cash:SEK", "SEK", "cash"), ("cash:USD", "USD", "cash"), ("btc", "BTC", "crypto")]:
            self.db.add_asset({"id": asset, "symbol": symbol, "name": symbol, "kind": kind})

    def test_exact_balance_restart(self):
        self.db.append([event("d", "deposit", p("cash:SEK", "1000")),
                        event("fx", "fx", p("cash:SEK", "-500"), p("cash:USD", "50")),
                        event("b", "buy", p("cash:USD", "-20"), p("btc", "0.000123456789012345"), p("cash:USD", "-0.10", role="fee")),
                        event("s", "sell", p("btc", "-0.000023456789012345"), p("cash:USD", "4"))])
        snap = Ledger(self.temp.name).snapshot()
        self.assertEqual(snap["event_count"], 4)
        self.assertEqual({r["asset"]: Decimal(r["amount"]) for r in snap["balances"]},
                         {"btc": Decimal(".0001"), "cash:SEK": Decimal("500"), "cash:USD": Decimal("33.9")})

    def test_idempotent_and_cross_source(self):
        e = event("d", "deposit", p("cash:SEK", "100.00"))
        first = self.db.append([e])[0]
        same = event("d", "deposit", p("cash:SEK", "100"))
        self.assertEqual(self.db.append([same]), [{"id": first["id"], "status": "duplicate"}])
        with self.assertRaises(InvalidJournal):
            self.db.append([event("d", "deposit", p("cash:SEK", "101"))])
        with self.assertRaises(InvalidJournal):
            self.db.append([event("new", "deposit", p("cash:SEK", "100"), source="pp")])
        self.assertEqual(self.db.snapshot()["event_count"], 1)

    def test_atomic_batch(self):
        with self.assertRaises(InvalidJournal):
            self.db.append([event("ok", "deposit", p("cash:SEK", "100")),
                            event("bad", "deposit", p("missing", "1"))])
        self.assertEqual(self.db.snapshot()["event_count"], 0)

    def test_internal_transfer(self):
        self.db.append([event("deposit", "deposit", p("cash:USD", "50")),
                        event("transfer", "transfer", p("cash:USD", "-11"), p("cash:USD", "11", account="b"))])
        balances = self.db.snapshot()["balances"]
        self.assertEqual(sum(Decimal(r["amount"]) for r in balances), Decimal("50"))
        with self.assertRaises(InvalidJournal):
            self.db.append([event("bad", "transfer", p("cash:USD", "-11"), p("cash:USD", "10", account="b"))])

    def test_reversal(self):
        orig = self.db.append([event("deposit", "deposit", p("cash:SEK", "100"))])[0]["id"]
        correction = event("rev", "reversal", p("cash:SEK", "-100"), reverses=orig)
        self.db.append([correction])
        self.assertEqual(Decimal(self.db.snapshot()["balances"][0]["amount"]), 0)
        self.assertEqual(self.db.append([correction])[0]["status"], "duplicate")
        with self.assertRaises(InvalidJournal):
            self.db.append([event("rev2", "reversal", p("cash:SEK", "-100"), reverses=orig)])
        self.assertEqual(len(self.db.history()), 2)

    def test_no_updates(self):
        self.db.append([event("d", "deposit", p("cash:SEK", "2"))])
        with sqlite3.connect(self.db.path) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("DELETE FROM events")

    def test_input_guards(self):
        for amount in ("NaN", "1e2", "0", 5.0, "0.0000000000000000001"):
            with self.subTest(amount=amount), self.assertRaises(InvalidJournal):
                self.db.append([event("x", "deposit", p("cash:SEK", amount))])
        with self.assertRaises(InvalidJournal):
            self.db.append([event("x", "buy", p("cash:SEK", "1"), p("btc", "2"))])
        with self.assertRaises(InvalidJournal):
            self.db.append([event("x", "deposit", p("cash:USD", "1", fx_to_sek="10"))])
        with self.assertRaises(InvalidJournal):
            self.db.append([event("x", "deposit", p("cash:USD", "1", fx_to_sek="10", fx_at="2026-01-04T00:00:00Z", fx_source="broker"))])
        self.assertEqual(self.db.snapshot()["event_count"], 0)

    def test_utc_normalization(self):
        self.db.append([event("d", "deposit", p("cash:SEK", "1"))])
        self.assertEqual(self.db.history()[0]["at"], "2026-01-03T09:00:00.000000+00:00")

    def test_unknown_schema_fails_closed(self):
        with sqlite3.connect(self.db.path) as db:
            db.execute("PRAGMA user_version=9")
        with self.assertRaises(RuntimeError):
            Ledger(self.temp.name)

    def test_catalog_conflict(self):
        self.assertFalse(self.db.add_account({"id": "a", "name": "a"}))
        with self.assertRaises(InvalidJournal):
            self.db.add_account({"id": "a", "name": "different"})


class BridgeTest(unittest.TestCase):
    def test_exact_mapping_and_ambiguity(self):
        now = datetime.fromisoformat("2026-01-03T10:00:00+00:00")
        attrs = dict(instrument_id="crypto:bitcoin", unit_of_measurement="SEK",
                     observed_at="2026-01-03T09:00:00+00:00", received_at="2026-01-03T09:00:01+00:00", source="coingecko")
        state = SimpleNamespace(state="1000.12", attributes=attrs)
        self.assertEqual(select_quote([state], "crypto:bitcoin", now)["price"], "1000.12")
        self.assertEqual(select_quote([state], "crypto:other", now)["status"], "missing")
        self.assertEqual(select_quote([state,state], "crypto:bitcoin", now)["status"], "ambiguous")
        state.state = "unavailable"
        self.assertEqual(select_quote([state], "crypto:bitcoin", now)["status"], "missing")
