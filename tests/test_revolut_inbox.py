import copy
from tempfile import TemporaryDirectory
from unittest import TestCase
from custom_components.my_portfolio.revolut_inbox import Inbox, fee_diagnostics
from custom_components.my_portfolio.providers.revolut_x import normalize_transaction, private_preview
from test_revolut_x import transaction


def evidence():
    return {"rows":[private_preview(normalize_transaction(transaction()), normalize_transaction(transaction(True)))],
            "coverage":{"pagination_complete":True,"details_complete":True}}


class InboxTest(TestCase):
    def test_persistent_unique_and_revisions(self):
        with TemporaryDirectory() as tmp:
            i = Inbox(tmp)
            a = evidence()
            i.save("history", a, "t1")
            i.save("history", a, "t2")
            self.assertEqual(i.summary()["unique_transactions"], 1)
            self.assertEqual(i.summary()["evidence_versions"], 1)
            b = copy.deepcopy(a)
            b["rows"][0]["detail"]["destination"]["fee"] = "0.00002"
            i.save("history", b, "t3")
            i.save("history", {"rows":[], "coverage":{}}, "t4")
            i = Inbox(tmp)
            self.assertEqual(i.summary()["evidence_versions"], 2)
            self.assertEqual(i.summary()["references_with_revisions"], 1)
            self.assertEqual(len(i.page()), 2)
            self.assertEqual(i.load()["history"]["data"]["rows"], [])
            self.assertEqual(i.path.stat().st_mode & 0o777, 0o600)

    def test_fee_diagnostic_no_actual_values_or_booking(self):
        a = evidence()
        d = fee_diagnostics([{"currency":"BTC","total":"0.00099"}], a)
        self.assertEqual(d["zero_opening_balance_hypothesis"]["net_only"], 1)
        self.assertFalse(d["observations"][0]["source_amount_matches_detail"])
        self.assertNotIn("BTC", str(d))
        self.assertNotIn("0.00099", str(d))
        a["coverage"]["details_complete"] = False
        self.assertFalse(fee_diagnostics([], a)["eligible_window_shape"])
