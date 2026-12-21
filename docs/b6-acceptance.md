# b6 — timer and current FX fixes

Upgrade through HACS, restart HA and hard refresh the dashboard. No resource URL changes. Existing journal, evidence inbox, valuation store and account mappings are preserved. No new market API calls or trading.

## Runtime verification

After two minutes, check both status endpoints using the existing authenticated local shell session:

```bash
for view in revolut_x_status dashboard_status; do
  echo "=== $view ==="
  curl -fsS -H "Authorization: Bearer $TOKEN" \
    "$HA_URL/api/my_portfolio?view=$view" | python3 -m json.tool
done
```

- Dashboard `last_poll_timer` must be non-null when Revolut X is enabled and advance each minute. This is a timer tick, not an API call.
- `last_valuation_timer` must be non-null after 15 minutes and advance thereafter. A timer tick does not guarantee a saved observation: fresh balances and complete eligible valuation(s) are required.
- Existing broker cadence remains 360 minutes balance, 720 minutes history and 60 minutes minimum manual balance cooldown. At next due time (within the one-minute scheduling granularity), verify corresponding attempt/success timestamps advance without manual interaction.
- Verify both SEK and USD totals contain the same holdings when all native quotes and FX inputs are valid. Closed equities use the latest eligible native quote and current eligible FX (which can itself be the last observed FX close). Expanded holdings show separate source/quote and FX timestamps. Missing/stale FX remains unavailable.
- Check the observed portfolio chart after two eligible quarter-hour observations. Do not expect fabricated history or historic P/L.
- Journal count must not change as a result of the upgrade. Crypto accounting remains read-only preview.

Status reports are redacted; do not share raw holdings or credentials.
