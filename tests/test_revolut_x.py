import asyncio
import base64
import json
from pathlib import Path
import tempfile
from unittest import IsolatedAsyncioTestCase, TestCase
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, NoEncryption

from custom_components.my_portfolio.providers.revolut_x import (
    BALANCES, TRANSACTIONS, DAY_MS, Client, Credentials, RevxError,
    allowed, sign, load_credentials, normalize_balances, normalize_transaction,
    private_preview, history, windows,
)
from custom_components.my_portfolio.revolut_sync import RevolutSync, StatusStore

ID = "9ac3a1c0-d9d2-47a6-a4a0-308b60481c8b"
END = 31 * DAY_MS + 1000


def balance():
    return [{"currency": "USD", "available": "10.000", "reserved": "0", "total": "10.00"},
            {"currency": "BTC", "available": "0", "reserved": "0", "total": "0"}]


def transaction(detail=False):
    row = {"id": ID, "type": "buy", "status": "completed", "created_date": 1000, "processed_date": 1001,
           "source": {"amount": "5.01", "currency": "USD", "account": {"type": "revolut", "display_name": "private name"}},
           "destination": {"amount": "0.001", "currency": "BTC", "account": {"type": "revolut_x", "address": "private wallet"}}}
    if detail:
        row["source"]["amount"] = "5.00"
        row["destination"].update(fee="0.00001", fee_currency="BTC")
        row.update(description="private description", order_id=ID)
    return row


class FakeReader:
    def __init__(self):
        self.calls = []
        self.failure = None

    async def get(self, path, params=()):
        self.calls.append((path, dict(params)))
        if self.failure:
            raise self.failure
        if path == BALANCES:
            return balance()
        if path == TRANSACTIONS:
            return {"data": [transaction()], "metadata": {}}
        if path == TRANSACTIONS + "/" + ID:
            return transaction(True)
        raise AssertionError("Unexpected endpoint")


class ParsingTest(TestCase):
    def test_allowed_paths_and_signing(self):
        for bad in ("/api/1.0/orders", TRANSACTIONS + "/../orders", BALANCES + "?x=y", "https://evil.invalid"):
            self.assertFalse(allowed(bad))
        key = Ed25519PrivateKey.generate()
        query = "cursor=a%3D"
        raw = base64.b64decode(sign(key, "1234", TRANSACTIONS, query))
        key.public_key().verify(raw, ("1234GET" + TRANSACTIONS + query).encode())
        self.assertTrue(allowed(TRANSACTIONS + "/" + ID))

    def test_balance_zero_and_decimal_strings(self):
        rows = normalize_balances(balance())
        self.assertEqual(rows[1]["total"], "10.00")
        self.assertEqual(rows[0]["total"], "0")
        with self.assertRaises(RevxError):
            normalize_balances(balance() + balance())
        with self.assertRaises(RevxError):
            normalize_balances([{"currency": "USD", "total": 10, "available": "10", "reserved": "0"}])

    def test_preview_keeps_net_and_detail_separate(self):
        a = normalize_transaction(transaction())
        b = normalize_transaction(transaction(True))
        result = private_preview(a, b)
        self.assertEqual(result["list"]["source"]["amount"], "5.01")
        self.assertEqual(result["detail"]["source"]["amount"], "5.00")
        self.assertIsNone(result["list"]["destination"]["fee"])
        self.assertEqual(result["detail"]["destination"]["fee"], "0.00001")
        self.assertEqual(result["detail"]["destination"]["account_type"], "revolut_x")
        rendered = json.dumps(result)
        for text in (ID, "private name", "private wallet", "private description"):
            self.assertNotIn(text, rendered)
        self.assertEqual(result["booking_status"], "preview_only")

    def test_changed_transaction_and_missing_fee_currency(self):
        a = normalize_transaction(transaction())
        b = normalize_transaction(transaction(True))
        b["status"] = "reverted"
        with self.assertRaises(RevxError):
            private_preview(a, b)
        row = transaction(True)
        del row["destination"]["fee_currency"]
        with self.assertRaises(RevxError):
            normalize_transaction(row)

    def test_windows(self):
        ranges = list(windows(1000, END))
        self.assertEqual(len(ranges), 5)
        self.assertEqual(ranges[-1][1], END)
        self.assertTrue(all(x[1] == y[0] for x, y in zip(ranges, ranges[1:])))

    def test_secrets_permissions_and_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            api = root / "revx-api.key"
            pem = root / "revx-private.pem"
            api.write_text("A" * 64)
            api.chmod(0o600)
            key = Ed25519PrivateKey.generate()
            pem.write_bytes(key.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
            pem.chmod(0o600)
            self.assertEqual(load_credentials(root).key_id, "A" * 64)
            self.assertNotIn("A" * 64, repr(load_credentials(root)))
            api.chmod(0o644)
            with self.assertRaisesRegex(RevxError, "credential_permissions"):
                load_credentials(root)
            api.unlink()
            api.symlink_to(pem)
            with self.assertRaisesRegex(RevxError, "credentials_unavailable"):
                load_credentials(root)


class AsyncProviderTest(IsolatedAsyncioTestCase):
    async def test_history_deduplicates_boundary_and_fetches_details_once(self):
        reader = FakeReader()
        result = await history(reader, 1000, END)
        self.assertEqual(result["coverage"]["windows_complete"], 5)
        self.assertEqual(result["coverage"]["raw_count"], 5)
        self.assertEqual(result["coverage"]["unique_count"], 1)
        self.assertEqual(result["coverage"]["details_count"], 1)
        self.assertEqual(result["rows"][0]["detail"]["destination"]["fee_currency"], "BTC")
        self.assertEqual(len(reader.calls), 6)

    async def test_conflicting_transaction_snapshot(self):
        class Reader:
            async def get(self, path, params=()):
                row = transaction()
                if dict(params)["start_date"] > 1000:
                    row["status"] = "pending"
                return {"data": [row], "metadata": {}}
        with self.assertRaisesRegex(RevxError, "conflicting_transaction_snapshot"):
            await history(Reader(), 1000, 1000 + 8 * DAY_MS)

    async def test_partial_pagination_not_claimed_complete(self):
        class Reader:
            async def get(self, path, params=()):
                if path != TRANSACTIONS:
                    return transaction(True)
                n = int(dict(params).get("cursor", "0")) + 1
                return {"data": [transaction()], "metadata": {"next_cursor": str(n)}}
        result = await history(Reader(), 1000, 1000 + DAY_MS)
        self.assertFalse(result["coverage"]["pagination_complete"])
        self.assertEqual(result["coverage"]["unique_count"], 1)

    async def test_cursor_cycle(self):
        class Reader:
            async def get(self, path, params=()):
                return {"data": [], "metadata": {"next_cursor":"repeat"}}
        with self.assertRaisesRegex(RevxError, "invalid_cursor"):
            await history(Reader(), 1000, 1000 + DAY_MS)

    async def test_http_request_read_only_and_exact_query(self):
        class Content:
            async def iter_chunked(self, n):
                yield b'{"ok":true}'
        class Response:
            status = 200
            content = Content()
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                pass
        class Session:
            def get(self, url, **kwargs):
                self.call = (url, kwargs)
                return Response()
        session, key = Session(), Ed25519PrivateKey.generate()
        client = Client(session, Credentials("A" * 64, key))
        result = await client.get(TRANSACTIONS, [("cursor","abc=")])
        self.assertEqual(result, {"ok":True})
        url, kw = session.call
        self.assertEqual(str(url), "https://revx.revolut.com/api/1.0/transactions?cursor=abc%3D")
        self.assertFalse(kw["allow_redirects"])
        headers = kw["headers"]
        key.public_key().verify(base64.b64decode(headers["X-Revx-Signature"]),
                                (headers["X-Revx-Timestamp"] + "GET" + TRANSACTIONS + "cursor=abc%3D").encode())
        with self.assertRaisesRegex(RevxError, "endpoint_blocked"):
            await client.get("/api/1.0/orders")


class SyncTest(IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = StatusStore(self.tmp.name)
        self.reader = FakeReader()
        self.mono = 100.0

    async def executor(self, fn, *args):
        return fn(*args)

    async def factory(self):
        return self.reader

    def sync(self, enabled=True, initial=None):
        return RevolutSync({"revx_enabled":enabled}, initial or {}, self.store,
                           self.executor, self.factory, now_ms=lambda: END + int((self.mono - 100)*1000), monotonic=lambda: self.mono)

    async def test_disabled_no_calls(self):
        sync = self.sync(False)
        self.assertFalse(await sync.poll())
        self.assertEqual(self.reader.calls, [])

    async def test_balance_history_cadence_sync_status_restart(self):
        sync = self.sync()
        self.assertTrue(await sync.poll())
        self.assertEqual(sync.status()["history_count"], 1)
        self.assertEqual(sync.status()["nonzero_balance_count"], 1)
        self.assertFalse(sync.preview_snapshot()["booked"])
        calls = len(self.reader.calls)
        self.assertFalse(await sync.poll())
        self.assertEqual(len(self.reader.calls), calls)
        self.mono += 21600
        await sync.poll()
        self.assertEqual(len(self.reader.calls), calls + 1)
        self.mono += 21600
        await sync.poll()
        self.assertEqual(len(self.reader.calls), calls * 2 + 1)
        prior, ok = self.store.read()
        self.assertTrue(ok)
        self.assertEqual(prior["history_count"], 1)
        self.assertEqual(self.store.path.stat().st_mode & 0o777, 0o600)
        disk = self.store.path.read_text()
        self.assertNotIn(ID, disk)
        self.assertNotIn("5.01", disk)
        restarted = self.sync(initial=prior)
        self.assertFalse(restarted.status()["balances_available_in_memory"])
        self.assertTrue(restarted.status()["balance_stale"])
        self.assertEqual(restarted.status()["last_history_success"], prior["last_history_success"])
        self.assertFalse(await restarted.poll())
        self.assertFalse(await restarted.poll(manual=True))

    async def test_auth_failure_preserves_cache_and_blocks(self):
        sync = self.sync()
        await sync.poll()
        before = sync.balances
        self.mono += 21600
        self.reader.failure = RevxError("http_error", 403)
        await sync.poll()
        self.assertEqual(sync.balances, before)
        self.assertTrue(sync.status()["balance_stale"])
        self.assertTrue(sync.status()["blocked_until_reload"])
        self.mono += 900
        self.assertFalse(await sync.poll())

    async def test_missing_credentials_never_calls_provider(self):
        async def fail():
            raise RevxError("credentials_unavailable")
        sync = RevolutSync({"revx_enabled":True}, {}, self.store, self.executor, fail,
                           now_ms=lambda: END)
        await sync.poll()
        self.assertEqual(sync.status()["last_error"], "credentials_unavailable")
        self.assertEqual(self.reader.calls, [])

    async def test_concurrent_poll_is_rejected(self):
        release = asyncio.Event()
        async def slow():
            await release.wait()
            return self.reader
        sync = RevolutSync({"revx_enabled":True}, {}, self.store, self.executor, slow, now_ms=lambda: END)
        task = asyncio.create_task(sync.poll())
        await asyncio.sleep(0)
        self.assertFalse(await sync.poll())
        release.set()
        await task

    async def test_manual_balance_only_cooldown_survives_reload(self):
        sync = self.sync()
        await sync.poll()
        calls = len(self.reader.calls)
        self.mono += 3599
        self.assertFalse(await sync.poll(manual=True))
        self.mono += 1
        self.assertTrue(await sync.poll(manual=True))
        self.assertEqual(len(self.reader.calls), calls + 1)
        prior, _ = self.store.read()
        restarted = self.sync(initial=prior)
        self.assertFalse(await restarted.poll(manual=True))
        self.mono += 39600
        # History is independently due even if manual balance updated recently.
        await restarted.poll(manual=True)
        calls = len(self.reader.calls)
        await restarted.poll()
        self.assertEqual(len(self.reader.calls), calls + 6)

    async def test_attempt_saved_before_network_and_no_call_if_disk_fails(self):
        async def factory():
            prior, ok = self.store.read()
            self.assertTrue(ok)
            self.assertIn("last_balance_attempt", prior)
            self.assertEqual(prior["schedule_version"], 3)
            return self.reader
        sync = RevolutSync({"revx_enabled":True}, {}, self.store, self.executor, factory, now_ms=lambda: END)
        self.assertTrue(await sync.poll())
        calls = len(self.reader.calls)
        def fail(_):
            raise OSError("disk unavailable")
        self.store.write = fail
        sync = self.sync()
        self.assertFalse(await sync.poll())
        self.assertEqual(len(self.reader.calls), calls)

    async def test_b2_options_migrate_and_inbox_restores(self):
        from custom_components.my_portfolio.revolut_inbox import Inbox
        inbox = Inbox(self.tmp.name)
        sync = RevolutSync({"revx_enabled":True,"revx_poll_minutes":15}, {}, self.store,
                           self.executor, self.factory, now_ms=lambda: END, inbox=inbox)
        await sync.poll()
        prior, _ = self.store.read()
        restored = RevolutSync({"revx_enabled":True,"revx_poll_minutes":15}, prior, self.store,
                               self.executor, self.factory, now_ms=lambda: END, inbox=inbox, cached=inbox.load())
        self.assertEqual(restored.status()["revx_poll_minutes"], 360)
        self.assertEqual(restored.status()["history_poll_minutes"], 720)
        self.assertFalse(restored.status()["balance_stale"])
        self.assertTrue(restored.status()["history_available_in_memory"])
        self.assertEqual(inbox.summary()["unique_transactions"], 1)
        self.assertFalse(await restored.poll())
