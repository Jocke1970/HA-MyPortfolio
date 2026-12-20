# b4 — Premium dashboard
Upgrade existing HACS integration and restart HA. Existing b3 inbox, keys and ledger retained. No private data is copied into static resources. Protect /config/my_portfolio/ from Git backups.

## Install the card
In a dashboard edit mode add Manual:
```yaml
type: custom:my-portfolio-card
```
Optional `currency: USD`, `language: sv` / `en` (defaults SEK and HA language).
Card picker also lists My Portfolio with a visual currency/language editor.

Storage-mode Lovelace resources are registered automatically if available. If custom element not found after browser reload, add JavaScript module in Settings → Dashboards → Resources:
```
/my_portfolio/my-portfolio-card.js?v=2026.12.0b4
```
If using YAML resource mode, add to existing resources list (do not overwrite other entries). Hard reload browser after updating; no extra frontend repository. Duplicate paths are flagged for manual review rather than deleted. No auto-created dashboard.

## Check runtime
Using existing TOKEN and HA_URL:
```bash
curl -sS -H "Authorization: Bearer $TOKEN" "$HA_URL/api/my_portfolio?view=dashboard_status" | python3 -m json.tool
```
This contains counts and flags, not actual holdings or amounts. Private `view=dashboard` and `view=valuation_history` responses contain real values; do not paste into public channels. Status should report scope revolut_x, holding_count matching nonzero broker balances, priced_counts up to holding_count and frontend_status registered (or manual fallback). A partial valuation is not a failure if MarketInsights lacks an instrument/FX. For b4 identities BTC/ETH/SOL/XRP/ADA/ZKJ/DOGE/PEPE are explicit; other broker symbols are shown unpriced until verified mapping support. No automatic watchlist changes.

1. Check card SEK/USD switches, responsive layout and small holding collapse (<2% only when complete valuation), allocation remains inclusive.
2. Expand a holding; inspect chart based on stored MarketInsights native observations (24H/7D/30D/1Y), not synthetic points. Missing chart/score/signal is explicitly unavailable. No provider request.
3. Validate totals against broker holdings multiplied by observed MarketInsights prices; prices may differ from Revolut's live quote. If stale balances or missing prices, explicit warning/partial subtotal. No current P/L, net paid-in, day return, risk or lifetime return without journal verification.
4. Check manual refresh button disabled until b3 persistent time permits. No history refresh on manual balance poll.
5. Portfolio chart begins collecting real observed values every 15 minutes; first 2 eligible observations required to draw. No startup backfill. The observations use last known broker balance and are not cash-flow-adjusted returns. Restart and confirm observations retained; no synthetic points.
6. Verify journal event_count unchanged. Native account and asset mappings and historical booking remain later scope.
7. Test admin-only access, frontend loading, card editor and HA resource registration in real runtime. Local unit/regression tests do not substitute for HA runtime acceptance.
