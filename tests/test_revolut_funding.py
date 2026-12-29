"""Revolut USD funding is applied per account and in transaction order."""
from datetime import datetime, timezone
from decimal import Decimal
import unittest

from custom_components.my_portfolio.cost_basis import positions
from custom_components.my_portfolio.historical_fx import event_key

NOW=datetime(2027,1,1,tzinfo=timezone.utc)
ACCOUNT="pp:account"

def event(ref,kind,at,legs,source="portfolio_performance",account=ACCOUNT):
    return {"source":source,"scope":account,"external_id":ref,"kind":kind,"at":at,
            "postings":[{"account":account,"asset":asset,"amount":amount,"role":role} for asset,amount,role in legs]}

def leg(asset,amount,role="principal"):
    return asset,amount,role

class RevolutFundingTest(unittest.TestCase):
    def setUp(self):
        self.d1=event("d1","deposit","2026-12-16T00:00:00+00:00",[leg("cash:USD","47")])
        self.d2=event("d2","deposit","2026-12-16T00:00:00+00:00",[leg("cash:USD","100")])
        self.buy=event("buy","buy","2026-12-16T15:30:00+00:00",[leg("cash:USD","-121.04"),leg("cash:USD","-0.95","fee"),leg("pp:nvda","1")])
        self.nok=event("nok","buy","2026-12-24T16:18:01+00:00",[leg("cash:USD","-25"),leg("pp:nok","2.90458937")],"revolut_trading_csv")
        self.j={"events":[self.d1,self.d2,self.buy,self.nok],"assets":[{"id":"cash:USD","kind":"cash"},{"id":"pp:nvda","kind":"equity"},{"id":"pp:nok","kind":"equity"}]}
        self.e={"external":{event_key(self.d1):{"sek_amount":"497.92","method":"matched_bank_cash_flow"},event_key(self.d2):{"sek_amount":"1059.33","method":"matched_bank_cash_flow"}},
                "market":{event_key(self.nok):{"rate":"10.48945","observed_at":"2026-12-24T16:01:00+00:00"}}}

    def test_matched_deposits_fund_both_purchases_and_keep_usd_unchanged(self):
        basis=positions(self.j,NOW,self.e)
        rate=Decimal("1557.25")/Decimal("147")
        nok=basis[(ACCOUNT,"pp:nok")]
        self.assertAlmostEqual(nok["costs"]["SEK"],Decimal("25")*rate,places=24)
        self.assertEqual(nok["costs"]["USD"],Decimal("25"))
        self.assertEqual(nok["series"][-1]["fx_reference"]["source"],"revolut_cash_funding")
        nvda=basis[(ACCOUNT,"pp:nvda")]
        self.assertAlmostEqual(nvda["costs"]["SEK"],Decimal("121.99")*rate,places=24)
        self.assertEqual(nvda["costs"]["USD"],Decimal("121.99"))
        self.assertAlmostEqual(Decimal(nvda["series"][-1]["average_ex_fees"]["SEK"]),Decimal("121.04")*rate,places=24)

    def test_missing_funding_evidence_keeps_existing_market_reference(self):
        del self.e["external"][event_key(self.d2)]
        nok=positions(self.j,NOW,self.e)[(ACCOUNT,"pp:nok")]
        self.assertEqual(nok["costs"]["SEK"],Decimal("25")*Decimal("10.48945"))
        self.assertEqual(nok["series"][-1]["fx_reference"]["rate"],"10.48945")

    def test_later_deposit_is_not_used_for_an_earlier_purchase(self):
        self.j["events"].remove(self.buy)
        self.d2["at"]="2026-12-25T00:00:00+00:00"
        nok=positions(self.j,NOW,self.e)[(ACCOUNT,"pp:nok")]
        self.assertAlmostEqual(nok["costs"]["SEK"],Decimal("25")*Decimal("497.92")/Decimal("47"),places=24)

    def test_same_time_purchase_and_deposit_do_not_assume_order(self):
        self.j["events"].remove(self.buy)
        self.nok["at"]=self.d1["at"]
        nok=positions(self.j,NOW,self.e)[(ACCOUNT,"pp:nok")]
        self.assertEqual(nok["costs"]["SEK"],Decimal("25")*Decimal("10.48945"))
