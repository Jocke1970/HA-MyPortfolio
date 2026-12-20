import base64
from unittest import TestCase
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from tools.revolut_x_probe import allowed, sign, pages, ProbeError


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
