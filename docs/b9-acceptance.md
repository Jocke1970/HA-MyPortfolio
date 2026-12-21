# b9 acceptance

Upgrade only after prerelease publication. Back up the private portfolio data and confirm its exclusion from Git backups. Restart HA and refresh the browser card (stable resource URL, no version query).

## Revolut equity statements
1. Open Revolut statement import in My Portfolio. Select a complete trading-account CSV for the existing USD stock account, and the matching SEK and USD bank-account CSVs. A trading P/L CSV may also be selected but is report-only.
2. Preview before booking. Existing PP trades and funding should match rather than duplicate. Inspect counts, new rows and actual SEK funding matches. Verify that the trading statement covers all existing booked equity history and that cash amounts include fees as reported. The parser does not infer a fee breakdown.
3. Confirm only if the preview agrees with the broker statements. Exact matching, explicit approval and a current preview token are mandatory. Reimport the same documents: no new events should appear and no historical entries should be rewritten.
4. Check the transaction expander and both currencies in the dashboard. The journal includes separate funding and trade events. Actual funding matches should improve SEK coverage; other historical FX evidence may still be missing. Do not equate value change with cash-flow-adjusted return.
5. For a subsequently extended complete trading statement, preview again. A new asset requires an unambiguous supported MarketInsights identity. Ambiguous matches, unsupported rows, incomplete statements or multiple equity accounts require review and are not silently booked.

CSV statement uploads are local and admin-only; never add the statements, database, or private credentials to Git. No stock API is presumed available. No broker writes.

## Revolut X incremental review
After fresh complete balance and history observations, preview again. Previously imported references must reconcile; only newly observed completed external fiat purchases may be booked after explicit review, and all nonzero broker balances must reconcile with the resulting journal. Reimport must add zero events. Previously booked rows may roll outside the observation window if the persistent inbox confirms coverage. Sales, transfers, evidence revisions, and other unsupported transaction types must not be booked by this workflow. Unattended booking remains disabled pending live verification.

## Diagnostics
Use the existing authenticated local API `?view=dashboard_status` to check journal event count, currency coverage, and balance freshness. `?view=journal_transactions` returns private booked details; do not share its unredacted output. Restart HA and repeat the checks. Existing poll cadence and valuation history must be preserved. Confirm MarketInsights and its Championship are unchanged.

The b9 tests use synthetic fixtures. Live brokerage sale/withdrawal examples, historical crypto FX gaps, realized/unrealized breakdown for full history, TWR and XIRR remain outside this acceptance step.
