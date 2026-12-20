from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from decimal import Decimal
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.pp_import import plan, preview

A="00000000-0000-4000-8000-000000000001"
S="00000000-0000-4000-8000-000000000002"
P="00000000-0000-4000-8000-000000000003"
D="00000000-0000-4000-8000-000000000004"
T="00000000-0000-4000-8000-000000000005"
C="00000000-0000-4000-8000-000000000006"

XML=f'''<client><version>70</version><securities><security><uuid>{S}</uuid><name>Example Equity</name><currencyCode>USD</currencyCode><isin>US0000000001</isin><tickerSymbol>TEST</tickerSymbol><feed>YAHOO</feed></security></securities>
<accounts><account><uuid>{A}</uuid><name>Example USD</name><currencyCode>USD</currencyCode><transactions>
<account-transaction><uuid>{D}</uuid><date>2026-01-03T00:00</date><currencyCode>USD</currencyCode><amount>10000</amount><type>DEPOSIT</type></account-transaction>
<account-transaction><uuid>{C}</uuid><date>2026-01-03T12:30</date><currencyCode>USD</currencyCode><amount>5010</amount><type>BUY</type><security reference="../../../../../securities/security"/><crossEntry class="buysell"><portfolio><uuid>{P}</uuid><referenceAccount reference="../../../../.."/><transactions><portfolio-transaction><uuid>{T}</uuid><date>2026-01-03T12:30</date><currencyCode>USD</currencyCode><amount>5010</amount><shares>50000000</shares><type>BUY</type><security reference="../../../../../../../../../securities/security"/><crossEntry class="buysell" reference="../../../.."/><units><unit type="FEE"><amount currency="USD" amount="10"/></unit></units></portfolio-transaction></transactions></portfolio><portfolioTransaction reference="../portfolio/transactions/portfolio-transaction"/><account reference="../../../.."/><accountTransaction reference="../.."/></crossEntry></account-transaction>
</transactions></account></accounts><portfolios><portfolio reference="../../accounts/account/transactions/account-transaction[2]/crossEntry/portfolio"/></portfolios></client>'''

class PPImportTest(unittest.TestCase):
    def test_preview_commit_idempotency_and_fee(self):
        with TemporaryDirectory() as temp:
            ledger=Ledger(temp)
            p=preview(ledger, XML, "Europe/Stockholm",{S:"equity:XNAS:TEST"})
            self.assertEqual(p["event_types"],{"deposit":1,"buy":1})
            self.assertEqual(ledger.snapshot()["event_count"],0)
            self.assertEqual(ledger.snapshot()["accounts"],[])
            result=preview(ledger,XML,"Europe/Stockholm",{S:"equity:XNAS:TEST"},p["preview_token"])
            self.assertEqual(result["new_count"],2)
            totals={r["asset"]:Decimal(r["amount"]) for r in ledger.snapshot()["balances"]}
            self.assertEqual(totals,{"cash:USD":Decimal("49.90"),"pp:"+S:Decimal(".5")})
            self.assertEqual(ledger.history()[1]["at"],"2026-01-03T11:30:00.000000+00:00")
            p=preview(ledger,XML,"Europe/Stockholm",{S:"equity:XNAS:TEST"})
            self.assertEqual(p["duplicate_count"],2)
            self.assertEqual(ledger.snapshot()["event_count"],2)
            with self.assertRaises(InvalidJournal):
                preview(ledger,XML,"Europe/Stockholm",{},p["preview_token"])
    def test_xml_and_reference_guards(self):
        for x in [XML.replace("<client>","<!DOCTYPE client [<!ENTITY x 'boom'>]><client>"),
                  XML.replace("<version>70","<version>99"),XML.replace("US0000000001",""),
                  XML.replace('reference="../.."','reference="../missing"'),XML.replace('currency="USD" amount="10"','currency="EUR" amount="10"')]:
            with self.subTest(x=x[:60]),self.assertRaises(InvalidJournal):
                plan(x,"Europe/Stockholm")
    def test_wrong_twin_rejects(self):
        x=XML.replace("<amount>5010</amount>","<amount>5011</amount>",1)
        with self.assertRaises(InvalidJournal):plan(x,"Europe/Stockholm")
