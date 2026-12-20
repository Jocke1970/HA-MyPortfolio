import base64
from unittest import TestCase
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from tools.revolut_x_probe import allowed, sign, pages, ProbeError, windows, windowed_pages, safe_counts, DAY_MS


class ProbeTest(TestCase):
    def test_allowlist(self):
        for path in ("/api/1.0/orders", "/api/1.0/orders/cancel", "/api/1.0/transactions/../orders", "https://evil.invalid", "/api/1.0/balances?x=y"):
            self.assertFalse(allowed(path))
        self.assertTrue(allowed("/api/1.0/transactions"))
        self.assertTrue(allowed("/api/1.0/orders/fills/12345678-0000-0000-0000-000000000000"))

    def test_signature(self):
        key = Ed25519PrivateKey.generate()
        stamp, path, query = "1234567890000", "/api/1.0/transactions", "limit=20&cursor=a%3D"
        signature = base64.b64decode(sign(key, stamp, path, query))
        key.public_key().verify(signature, (stamp + "GET" + path + query).encode())
        with self.assertRaises(ValueError):
            sign(key, stamp, "/api/1.0/orders", "")

    def test_pagination(self):
        class Reader:
            def get(self, path, params):
                if ("cursor", "next") in params:
                    return {"data": [{"id":"2"}], "metadata": {}}
                return {"data": [{"id":"1"}], "metadata": {"next_cursor":"next"}}
        self.assertEqual(pages(Reader(), "/api/1.0/transactions", 1, 2, 1), ([{"id":"1"}], False))
        self.assertEqual(pages(Reader(), "/api/1.0/transactions", 1, 2, 2), ([{"id":"1"},{"id":"2"}], True))

    def test_cursor_loop(self):
        class Reader:
            def get(self, path, params):
                return {"data": [], "metadata": {"next_cursor":"same"}}
        with self.assertRaises(ProbeError):
            pages(Reader(), "/api/1.0/transactions", 1, 2, 3)

    def test_31_days_split_and_boundary(self):
        intervals = list(windows(0, 31 * DAY_MS))
        self.assertEqual(len(intervals), 5)
        self.assertEqual(intervals[0], (0, 7 * DAY_MS))
        self.assertEqual(intervals[-1], (28 * DAY_MS, 31 * DAY_MS))
        self.assertTrue(all(a[1] == b[0] for a, b in zip(intervals, intervals[1:])))

    def test_window_limit_and_partial_coverage(self):
        class Reader:
            def get(self, path, params):
                if dict(params)["start_date"] == 7 * DAY_MS:
                    raise ProbeError("HTTP 400")
                return {"data": [{"id":"first"}], "metadata": {}}
        rows, result = windowed_pages(Reader(), "/api/1.0/transactions", 0, 31 * DAY_MS, 1)
        self.assertEqual(rows, [{"id":"first"}])
        self.assertEqual(result["windows_total"], 5)
        self.assertEqual(result["windows_complete"], 1)
        self.assertEqual(result["error"], "Window 2: HTTP 400")

    def test_window_pagination_incomplete(self):
        class Reader:
            def get(self, path, params):
                return {"data": [{"id":"same"}], "metadata": {"next_cursor":"more"}}
        rows, result = windowed_pages(Reader(), "/api/1.0/transactions", 0, 8 * DAY_MS, 1)
        self.assertEqual(len(rows), 2)
        self.assertEqual(result["windows_checked"], 2)
        self.assertEqual(result["windows_complete"], 0)

    def test_safe_counts(self):
        rows = [{"id":"secret", "type":"receive"}, {"id":"secret", "type":"receive"}, {"id":"another", "type":"private-other"}]
        self.assertEqual(safe_counts(rows, "type", {"receive"}), {"receive":1, "other_or_missing":1})
