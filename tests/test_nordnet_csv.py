"""Synthetic Swedish export. No brokerage data or network access."""
from datetime import datetime, timezone
from decimal import Decimal
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import sqlite3

from custom_components.my_portfolio.cost_basis import positions
from custom_components.my_portfolio.dashboard import build_dashboard
from custom_components.my_portfolio.ledger import Ledger, InvalidJournal
from custom_components.my_portfolio.nordnet_csv import HEADER, check_overlap, preview
from custom_components.my_portfolio.historical_fx import HistoricalFX, event_key

ISIN = "US0000000001"
MID = "equity:XNAS:DEMO"
DEPOSIT = "1|2025-01-02|2025-01-02|2025-01-02|111111|REALTIDSINSÄTTNING||||||||250|SEK||||||250||Test|||||||"
BUY = "2|2025-01-03|2025-01-03|2025-01-06|111111|KÖPT|Demo|US0000000001|2|10|0|3|SEK|-203,01|SEK|20,30|USD|||2|46,99|10|||||3|SEK||"
SELL = "3|2025-01-06|2025-01-06|2025-01-08|111111|SÅLT|Demo|US0000000001|1|11|0|3|SEK|107|SEK|10|USD|||1|153,99|10|||||3|SEK||"
FUND_BUY = "2|2025-01-03|2025-01-03|2025-01-06|111111|KÖPT|Nordnet Teknologi Index|IE00BNNLSK63|0,4|250|0|0|SEK|-100|SEK|100|SEK|||0,4|150|1|||||0|SEK||"


def export(*rows):
    return "\t".join(HEADER)+"\r\n"+"\r\n".join(rows).replace("|","\t")


class NordnetTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.book = Ledger(tmp.name)

    def review(self, text=export(BUY,DEPOSIT), token=None, reviewed=False, mappings=None):
        return preview(self.book,[text],mappings or {},{"DEMO":{MID}},self.book.snapshot(True),token,reviewed)

    def test_roundtrip(self):
        p = self.review()
        self.assertEqual(self.book.snapshot()["accounts"],[])
        self.assertEqual(p["new_count"],2)
        self.review(token=p["preview_token"],reviewed=True)
        j = self.book.snapshot(True)
        self.assertNotIn("111111",str(j))
        now = datetime.now(timezone.utc)
        self.assertEqual(next(iter(positions(j,now).values()))["costs"]["SEK"],Decimal("203.01"))
        dashboard = build_dashboard([],{},[],now,{},2,j)
        self.assertEqual(dashboard["scope"],"combined")
        self.assertEqual({r["symbol"]:r["quantity"] for r in dashboard["holdings"]},{"SEK":"46.99",ISIN:"2"})
        replay = self.review()
        self.assertEqual(replay["matched_count"],2)
        self.assertEqual(self.review(token=replay["preview_token"],reviewed=True)["new_count"],0)
        self.assertRaises(InvalidJournal,self.review,export(DEPOSIT))
        extended = export(SELL,BUY,DEPOSIT)
        p = self.review(extended)
        self.assertEqual(p["new_count"],1)
        self.review(extended,p["preview_token"],True)
        self.assertEqual(self.book.snapshot()["event_count"],3)
        self.assertRaises(InvalidJournal,check_overlap,j["events"],j["events"])

    def test_known_fund_is_previewed_and_booked_as_fund(self):
        text=export(FUND_BUY,DEPOSIT)
        previewed=self.review(text)
        row=previewed["rows"][-1]
        self.assertEqual((row["asset_kind"],row["isin"]),("fund","IE00BNNLSK63"))
        self.assertEqual(previewed["choices"][row["isin"]]["symbol"],"0P0001M5YO.ST")
        self.assertEqual(self.book.snapshot()["event_count"],0)
        self.review(text,previewed["preview_token"],True)
        journal=self.book.snapshot(True)
        fund=next(a for a in journal["assets"] if a["kind"]=="fund")
        self.assertEqual((fund["market_id"],fund["symbol"]),("fund:IE00BNNLSK63","0P0001M5YO.ST"))
        basis=positions(journal,datetime.now(timezone.utc))[(fund["id"].split(":IE00")[0],fund["id"])]
        self.assertEqual((basis["quantity"],basis["costs"]["SEK"]),(Decimal("0.4"),Decimal("100")))
        dashboard=build_dashboard([],{},[],datetime.now(timezone.utc),{},journal["event_count"],journal)
        self.assertEqual(next(r for r in dashboard["holdings"] if r["kind"]=="fund")["quantity"],"0.4")
        replay=self.review(text)
        self.assertEqual((replay["new_count"],replay["matched_count"]),(0,2))
        self.review(text,replay["preview_token"],True)
        self.assertEqual(self.book.snapshot(True),journal)

    def test_fund_does_not_accept_other_currency_or_mapping(self):
        text=export(FUND_BUY,DEPOSIT)
        with self.assertRaises(InvalidJournal):
            self.review(text,mappings={"IE00BNNLSK63":"equity:XNAS:DEMO"})
        self.assertEqual(self.book.snapshot()["event_count"],0)

    def test_unmapped_usd_instrument_keeps_isin_available_for_review(self):
        p=preview(self.book,[export(BUY,DEPOSIT)],{}, {}, self.book.snapshot(True))
        self.assertEqual(p["choices"][ISIN]["name"],"Demo")
        self.assertEqual(p["choices"][ISIN]["currency"],"USD")
        self.assertEqual(p["choices"][ISIN]["options"],[])
        self.assertEqual(self.book.snapshot()["event_count"],0)

    def test_reviewed_statement_fx_can_complete_existing_trade_without_rebooking(self):
        # Import using the old behavior first, as for an existing installation.
        original=self.review()
        self.review(token=original["preview_token"],reviewed=True)
        journal=self.book.snapshot(True)
        fx=HistoricalFX(self.book.path.parent)
        args=(self.book,[export(BUY,DEPOSIT)],{}, {"DEMO":{MID}},journal)
        p=preview(*args,fx_store=fx)
        self.assertEqual(p["matched_count"],2);self.assertEqual(p["fx_reference_count"],1)
        with sqlite3.connect(fx.path) as db:self.assertEqual(db.execute("SELECT count(*) FROM evidence").fetchone()[0],0)
        saved=preview(*args,token=p["preview_token"],reviewed=True,fx_store=fx)
        self.assertEqual(saved["fx_status"],"confirmed")
        self.assertEqual(self.book.snapshot(True),journal)
        data=fx.collect(journal,None,datetime.now(timezone.utc))
        trade=next(e for e in journal["events"] if e["kind"]=="buy")
        reference=data["market"][event_key(trade)]
        self.assertEqual(reference["rate"],"10")
        self.assertEqual(reference["trade_date"],"2025-01-03")
        self.assertNotIn("observed_at",reference)
        basis=positions(journal,datetime.now(timezone.utc),data)[(trade["scope"],next(p["asset"] for p in trade["postings"] if p["asset"]!="cash:SEK"))]
        self.assertEqual(basis["costs"]["SEK"],Decimal("203.01"))
        self.assertEqual(basis["costs"]["USD"],Decimal("20.301"))
        self.assertTrue(basis["market_fx"]["USD"])
        replay=preview(*args,fx_store=fx)
        self.assertEqual(preview(*args,token=replay["preview_token"],reviewed=True,fx_store=fx)["new_count"],0)
        with sqlite3.connect(fx.path) as db:self.assertEqual(db.execute("SELECT count(*) FROM evidence").fetchone()[0],1)
        changed=export(BUY.replace("46,99|10|||||", "46,99|10,00001|||||"),DEPOSIT)
        with self.assertRaises(InvalidJournal):
            preview(self.book,[changed],{}, {"DEMO":{MID}},journal,fx_store=fx)
        self.assertEqual(self.book.snapshot(True),journal)

    def test_fx_write_failure_is_retryable_without_duplicate_events(self):
        fx=HistoricalFX(self.book.path.parent)
        args=(self.book,[export(BUY,DEPOSIT)],{}, {"DEMO":{MID}},self.book.snapshot(True))
        p=preview(*args,fx_store=fx)
        real=fx.match_nordnet_rates
        def fail_final(journal,matches,*,preview):
            if not preview:raise OSError("temporary")
            return real(journal,matches,preview=True)
        with patch.object(fx,"match_nordnet_rates",side_effect=fail_final):
            result=preview(*args,token=p["preview_token"],reviewed=True,fx_store=fx)
        self.assertEqual(result["fx_status"],"retry_required")
        journal=self.book.snapshot(True);self.assertEqual(journal["event_count"],2)
        args=(self.book,[export(BUY,DEPOSIT)],{}, {"DEMO":{MID}},journal)
        p=preview(*args,fx_store=fx)
        result=preview(*args,token=p["preview_token"],reviewed=True,fx_store=fx)
        self.assertEqual((result["new_count"],result["fx_status"]),(0,"confirmed"))
        self.assertEqual(self.book.snapshot(True),journal)

    def test_invalid(self):
        for bad in [BUY.replace("46,99","46,98"), BUY.replace("KÖPT","OKÄND"),
                    BUY.replace("111111","222222"), BUY.replace("|||2|46","|||1|46"),
                    BUY.replace("10|||||","12|||||"), BUY.replace("|3|SEK||","|2|SEK||"),
                    BUY.replace("10|||||","10||2025-02-01|||")]:
            with self.subTest(row=bad):
                self.assertRaises(InvalidJournal,self.review,export(bad,DEPOSIT))
        for bad in [export(BUY),export(BUY,BUY,DEPOSIT),"Namn\tValuta"]:
            self.assertRaises(InvalidJournal,self.review,bad)
        self.assertEqual(self.book.snapshot()["event_count"],0)

    def test_mapping_and_review(self):
        p = self.review(mappings={ISIN:MID})
        token = p["preview_token"]
        self.assertRaises(InvalidJournal,self.review,token=token,reviewed=True)
        self.assertRaises(InvalidJournal,self.review,token=token,mappings={ISIN:MID})
        self.assertRaises(InvalidJournal,self.review,mappings={ISIN:"equity:unknown"})
        self.review(token=token,reviewed=True,mappings={ISIN:MID})
        self.assertEqual(self.review()["rows"][1]["market_id"],MID)
        same = self.review(mappings={ISIN:MID})
        self.assertEqual(same["matched_count"],2)
        self.assertEqual(self.review(token=same["preview_token"],reviewed=True,mappings={ISIN:MID})["new_count"],0)
        self.assertRaises(InvalidJournal,self.review,mappings={ISIN:"equity:changed"})
        self.assertRaises(InvalidJournal,self.review,token=token,reviewed=True)
