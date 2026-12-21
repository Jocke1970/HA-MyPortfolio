# b8 — historical FX evidence and scoped results

Upgrade via HACS, restart HA and hard refresh. Stable resource URL. Existing journal, evidence inbox and valuation database are unchanged. Backup the private portfolio directory, including the new `historical_fx.sqlite3`, locally and securely.

## Historical FX

My Portfolio consumes the loaded MarketInsights coordinator's existing schema-1 SQLite quote store in **read-only** mode. Only `fx:USD:SEK`, currency SEK and source twelve_data are eligible. Selected rate and receipt must be at or before the journal transaction timestamp, observation at most 60 minutes prior. First accepted observation is stored separately with exact provenance and never automatically overwritten. No provider requests, future samples, current-rate substitution or synthetic points. These are historical market-reference conversions (≈), not proven broker exchange executions. Missing observation or unsupported store leaves values missing. Direct transaction-currency amounts and explicitly recorded transaction FX take precedence.

Open NVIDIA in SEK and crypto in USD. If historical quotes exist, basis lines and unrealized values emerge with ≈ and the historical FX label. If not, native amounts still work and the foreign-currency basis remains unavailable. In Swedish, buy markers are K; in English B. The dashed curve has a latest-basis label. Stock period-coverage labels do not claim missing weekends are missing observations.

## External cash flows and totals

PP deposit dates are not reliable exact bank exchange timestamps. Open **Historical FX · external flows**. Review the specific USD deposit/withdrawal against actual matching bank evidence. Enter the actual positive SEK amount and evidence reference only if verified, then explicitly confirm. No estimated or present-day conversion. Each confirmed evidence entry is immutable; correcting conflicting amounts requires a future explicit correction workflow. For an unknown opening amount leave it unconfirmed. Actual amounts confirm flows only, not the separate trade-time FX.

Header distinguishes:
- net invested = sum of supported external deposits less withdrawals, each valued in its historical reporting currency;
- unrealized holdings = sum of current security market value less remaining acquisition cost, includes fees, excludes FX result on cash;
- total result = complete current portfolio value less scoped net invested (includes cash FX and realized effects but is not a realized/unrealized breakdown or a cash-flow-adjusted rate of return).

Completeness gates require the tracked crypto balances to reconcile to reviewed journal and current complete evidence, supported events only, known cash flows and current complete valuation as appropriate. Imported PP equities are not independently live-broker-reconciled. Counts show coverage. Missing amounts do not become zero. Market-reference conversions are marked ≈. No lifetime claim beyond reviewed imported history; no TWR/XIRR, realized breakdown, historical FX fallback API or tax output.

Redacted verification:
```bash
curl -fsS -H "Authorization: Bearer $TOKEN" \
  "$HA_URL/api/my_portfolio?view=dashboard_status" | python3 -m json.tool
```

Verify journal count unchanged during FX enrichment, historical_fx_status, performance_coverage in both currencies, timer fields, and valuation completeness. Never share raw evidence or private portfolio records publicly.
