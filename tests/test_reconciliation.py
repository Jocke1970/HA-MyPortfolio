import json
from pathlib import Path
import tempfile
from unittest import TestCase

from custom_components.my_portfolio.ledger import Ledger
from custom_components.my_portfolio.reconciliation import compare_balances


class ReconcileTest(TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.ledger = Ledger(self.root)
        self.ledger.add_account({"id":"rx","name":"Fictional"})
        self.ledger.add_asset({"id":"cash:USD","name":"USD","kind":"cash","symbol":"USD"})
        self.ledger.append([{"source":"manual","scope":"rx","external_id":"a","kind":"deposit",
                             "at":"2026-01-01T10:00:00Z","postings":[{"account":"rx","asset":"cash:USD","amount":"5"}]}])
        self.balances = [{"currency":"USD","total":"5.0"},{"currency":"BTC","total":"0"}]

    def mapping(self, account="rx", assets=None):
        (self.root / "revx_balance_map.json").write_text(json.dumps({"account":account,"assets":assets or {"USD":"cash:USD"}}))

    def test_explicit_mapping_and_read_only_comparison(self):
        self.assertEqual(compare_balances(self.ledger,self.root,self.balances,False)["status"], "not_configured")
        self.mapping()
        result = compare_balances(self.ledger,self.root,self.balances,False)
        self.assertEqual(result["status"],"match")
        self.assertFalse(result["mutated_ledger"])
        self.balances[0]["total"] = "7"
        result = compare_balances(self.ledger,self.root,self.balances,False)
        self.assertEqual(result["status"],"review_required")
        self.assertEqual(result["rows"][0]["difference"],"2")
        self.assertEqual(self.ledger.snapshot()["event_count"],1)

    def test_stale_missing_and_unmapped(self):
        self.mapping()
        self.assertEqual(compare_balances(self.ledger,self.root,self.balances,True)["status"],"broker_balances_stale")
        self.assertEqual(compare_balances(self.ledger,self.root,None,False)["status"],"broker_balances_unavailable")
        result = compare_balances(self.ledger,self.root,[{"currency":"BTC","total":"1"}],False)
        self.assertEqual(result["rows"][0]["status"],"broker_currency_not_reported")
        self.assertEqual(result["unmapped_nonzero_count"],1)

    def test_wrong_mapping(self):
        self.mapping(account="wrong")
        self.assertEqual(compare_balances(self.ledger,self.root,self.balances,False)["status"],"unknown_ledger_account")
        self.mapping(assets={"BTC":"cash:USD"})
        self.assertEqual(compare_balances(self.ledger,self.root,self.balances,False)["rows"][0]["status"],"invalid_ledger_asset")

    def test_unmapped_ledger_prevents_match(self):
        self.mapping()
        self.ledger.add_asset({"id":"btc","name":"Bitcoin","kind":"crypto","symbol":"BTC"})
        self.ledger.append([{"source":"manual","scope":"rx","external_id":"b","kind":"deposit",
                             "at":"2026-01-02T10:00:00Z","postings":[{"account":"rx","asset":"btc","amount":"0.02"}]}])
        result = compare_balances(self.ledger,self.root,self.balances,False)
        self.assertEqual(result["status"],"review_required")
        self.assertEqual(result["unmapped_ledger_nonzero_count"],1)
