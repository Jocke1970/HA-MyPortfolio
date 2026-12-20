# b5 — Portfolio Performance migration and panel layout
Upgrade HACS, restart HA and hard refresh browser. Storage resource path is migrated from the previous versioned URL to /my_portfolio/my-portfolio-card.js (no query). If YAML resource mode, update the existing resource manually; do not add duplicates. Keep `type: custom:my-portfolio-card`. Panel view uses wider layout on large screens.

## Import
Export Portfolio Performance via File → Export → Portfolio Performance XML. Supported initial format is XML version 70, maximum 8 MiB XML / 500 events. Import section on the card accepts selected local file; it sends XML only to the local HA admin endpoint over the existing authenticated connection. Use trusted LAN/HTTPS; never publish personal XML, raw previews or actual amounts.

1. Expand Portfolio Performance · Import. Choose XML and the timezone used for naive PP timestamps (Europe/Stockholm or UTC). Date-only deposits are PP midnight records, not real bank timestamp evidence.
2. Preview. Equity accounts with one associated portfolio and ISIN-backed non-crypto instruments are selected; crypto/mixed/unlinked accounts skipped. Confirm account names, number of trades and deposits, exact cash and security postings, fees, timezone, and no existing overlapping imported history. Other transaction types/foreign currency fee units/negative opening balances block import.
3. For each equity select a verified existing MarketInsights identity from exact ticker/currency suggestions. If no candidate, configure the correct security in MarketInsights separately, then preview again. Do not select unrelated instrument. Unmapped security may be imported but will be unpriced; changing mapping after commit requires a future explicit metadata migration.
4. Check confirmation and commit. Preview token ensures exact plan; catalog and entries commit atomically. Re-preview the same XML with same mapping and timezone: all events should be duplicate and none new. Don't commit changed account IDs, source data or different mappings without review.
5. The card now shows combined observed broker balances and booked PP equity positions/cash. PP holdings are based on imported data, not a live Revolut stock API, and may need reconciliation. Crypto account is not booked via PP. Net invested and historical returns remain unavailable until full journal and SEK FX evidence verified. Combined valuation history begins independently; old crypto-only snapshots are retained but not mixed.

Runtime diagnostic, safe to share:
```bash
curl -sS -H "Authorization: Bearer $TOKEN" "$HA_URL/api/my_portfolio?view=dashboard_status" | python3 -m json.tool
```
Check scope combined, holding_count, priced_counts and journal_event_count. Actual PP preview contains private financial data; do not post raw.
