# b3 acceptance — persistent evidence inbox
Upgrade existing b2 via HACS, restart HA. Credentials remain in /config/my_portfolio/; protect the whole directory from Git and other untrusted backups. No ledger migration or broker writes. Existing b2 enabled flag and history days retained; old polling interval replaced with 360 minutes. One initial b3 bootstrap is allowed for enabled installations. New attempts then persist before network access.

The local scheduler checks once per minute: actual balance access after six hours, history after twelve hours. Manual balance-only refresh is permitted at least one hour after the last automatic or manual balance attempt, even after restart. A manual refresh resets the six-hour balance timer; history stays independent. Failed attempts also reserve time; failed authentication still blocks until reload. If a combined poll fails before history access, the reserved history slot remains consumed to avoid retries. Status times are UTC. A failed manual poll can return started=true; inspect last_error and last_balance_success to validate the result.

New admin endpoints:
- GET /api/my_portfolio?view=revolut_x_status — shareable metadata only; check next_balance_poll, next_manual_balance_poll, next_history_poll, manual_balance_available.
- GET /api/my_portfolio?view=revolut_x_inbox — counts only, evidence revisions flagged.
- GET /api/my_portfolio?view=revolut_x_inbox_evidence — private evidence including amounts, not for chat/Git.
- GET /api/my_portfolio?view=revolut_x_fee_diagnostics — relationship checks, no actual amounts/currencies/IDs. Zero-opening hypothesis is conditional and not proof; do not generate balancing entries.
- POST /api/my_portfolio with {"action":"revx_refresh_balance","data":{}} — HTTP 409 if disabled, busy, blocked or cooldown. No history update from a manual poll. A HA button entity also invokes this operation.

Using existing terminal variables TOKEN and HA_URL, verify status, inbox, fee diagnostics:
```bash
for view in revolut_x_status revolut_x_inbox revolut_x_fee_diagnostics; do
  curl -sS -H "Authorization: Bearer $TOKEN" "$HA_URL/api/my_portfolio?view=$view" | python3 -m json.tool
done
```

1. On first enabled b3 poll confirm prior observed four buys (if requested window still includes them), complete coverage, unique count, no journal entries. Do not expect exact balances/counts if activity has occurred.
2. Press native HA refresh button immediately after poll: it should be rejected. Restart HA and confirm next allowed times, cached amounts and inbox counts persist, timestamps don't advance because of restart. Disable: no network requests; cached evidence still exists but stale. Re-enable does not reset interval.
3. At/after next_manual_balance_poll press once; verify balance timestamp advances, history timestamp stays unchanged, subsequent press rejected. Repeat after six/twelve hours to check automatic cadence.
4. Check fee diagnostic. Gross/net match only tests a zero-opening hypothesis for observed buy assets: deposits, transfers, sales, older history and other accounts may change interpretation. Use original statements and explicit known opening holdings before enabling any ledger booking.
5. Check GET /api/my_portfolio event_count remains unchanged, and the original journal has not been mutated. The inbox retains observations even when they roll out of the 31-day API window; it is not the authoritative transaction book. No automatic gap backfill or cross-source reconciliation.
6. Verify new brand assets on HA integrations page. HACS display depends on version/cache; no change to default branch.
