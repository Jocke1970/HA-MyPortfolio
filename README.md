# HA-MyPortfolio

Independent Home Assistant portfolio manager, companion to MarketInsights. Actual transactions only; no simulated executions, trading or broker order interface.

**Development status:** 2026.12.0b16 compact import header on dev. No stable release yet. Do not import irreplaceable production history into this initial version without a verified backup and acceptance tests.

## b16 development
- Yahoo export may convert historical SEK/USD cash legs only using stored historical evidence. Market FX is explicitly identified in preview as an estimate; missing FX blocks export. Crypto Yahoo symbol suffix must agree with the selected quote currency. Review is required before download; exported CSV does not preserve FX provenance. Yahoo interpretation, fees and updating an existing portfolio remain unverified.
- Keep the import/export chips on the header row when expanded; scroll the chip row on narrow screens. Keep the selected panel below.

## b15 development
- Compact import, FX-evidence and experimental Yahoo export tabs. One panel opens at a time; the tab row scrolls on narrow screens.
- Experimental local Yahoo Finance CSV preview for current booked holdings. User-provided Yahoo symbols and quote currencies require review; unsupported currency conversion, sales/unsupported history and unreconciled Revolut X block download. Only buys with reconciled current holdings are represented, not a transaction-history export. Import/update semantics, fee columns and Yahoo acceptance are unverified: test in a separate Yahoo portfolio. No upload or journal mutation.

- Each holding chart has two independently toggled moving-average prices. White dashes include acquisition fees. Blue dots exclude them. Tap either legend entry to rescale the chart. Visibility is per holding while the card remains mounted.
- Green means above the recorded cost including purchase fees. Amber means the market price covers the purchase price but falls short of covering fees. Red means below the purchase price. Gray marks the time before ownership, missing cost data and exact break-even. Prospective selling fees are excluded.
- When the fee is withheld in crypto, the blue line uses the gross quantity before withholding. Cash fees are removed from the blue line. Both retain recorded taxes. Sales reduce each remaining cost proportionally. When a trade statement provides no fee breakdown, only the inclusive reference is available and colors use that reference.

## b14
- Expand a non-cash holding and open Fallback prices (Reservkurser). The ordinary MarketInsights quote has priority. Choose an optional HA sensor with the same symbol and a SEK or USD unit. It must report a positive price within two hours using observed_at or, if absent, last_updated. The latter is a HA update time, not proof of a trade. No new provider requests.
- Next use the last valid MarketInsights provider observation within seven days, then an optional positive manual unit price within seven days of entry. Changing sensor settings does not refresh the original manual price timestamp. Clear the fields to remove overrides. Settings live locally per holding in valuations.sqlite3 and never rewrite ledger transactions.
- Fallbacks always count as estimates. Expand the coverage warning for affected holdings and timestamps. Missing FX is never assumed. Estimated result requires full estimated coverage, current balances and reconciled net funding. Ordinary API totals retain their verified-only semantics.
- Every 15 minutes the local history can store separate complete, estimated and partial values per group and currency. No historical reconstruction. Choose the series in the history section. Partial totals exclude unpriced positions and must not be interpreted as returns.
- Planned b15: simplify onboarding new stocks and crypto during import. Detect existing identities, suggest exact matches and request confirmation for ambiguous or missing matches.

## b13
- In Imports → Revolut / Nordnet, select one complete Swedish Nordnet transactions and notes export (tab-separated UTF-16 BOM or UTF-8, max 500 rows). One SEK account starting at zero, deposits, withdrawals and SEK-settled SEK/USD equity buys or sells only. Holdings exports, cancellations, unrecognized rows and mismatched running balances are rejected.
- Review each cash movement, fee, holding and closing balance. Optional USD MarketInsights mappings must be selected before booking and remain fixed. Without a mapping the holding is unpriced. The ledger records SEK principal and fees. Price and rounded FX are preview checks only. Dates use Stockholm midnight as a date marker, not actual execution times.
- Re-export complete history for each import. The local journal uses hashed account and transaction references. Never import the same account through PP as well. Matching same-day SEK movements across PP and Nordnet block import for review. No automatic booking or broker access.

## b12
- Portfolio and asset charts include labeled value axes and localized fee-inclusive cost references.
- US XNAS/XNYS equity charts compress planned off-session time using the same 2026–2027 US exchange-calendar reference as MarketInsights. Trading-data gaps remain unconnected, sessions are labeled as reference only, and other exchanges or dates outside calendar coverage use calendar time. No price observations are invented.
- SEK chart observations preserve the original source timestamps and FX treatment; no off-session price or FX points are synthesized.

## b11
- Portfolio history can show all holdings, the equity accounts including cash, or Revolut X including cash. New snapshots include separate observed totals per currency; existing all-portfolio history is preserved without backfilling.
- Missing quotes suppress the affected group's point. These are value changes, not cash-flow-adjusted returns. The section history starts after upgrade.

## b10
- Show signed result colors and simple total result / net invested percentage, only when complete and net capital is positive. This is not TWR or XIRR.
- Filter the private journal before pagination, show principal, net received quantity and fees separately; existing journal entries remain immutable.
- Group import workflows in a collapsed section. Add CSV files successively, remove individual files, prevent duplicate content and invalidate old previews on changes. Localized common errors and event names.
- Optional reviewed historical USD/SEK reference for missing Revolut X SEK purchase/funding events at the same timestamp. Requires a documented source and timezone-aware observation no more than four days before the transaction. This is a market reference, not execution FX; no provider calls, fabricated rates or overwrite of existing evidence.
- [b10 acceptance guide](docs/b10-acceptance.md).

## b9
- Reviewed Revolut equity statement CSV import, with exact format detection, existing PP transaction reconciliation, duplicate protection and explicit review before booking. Import complete trading account statements, not isolated partial reports.
- Match actual SEK funding evidence from Revolut bank statements (including paired USD currency exchanges). Preserve existing historical evidence without rewriting journal events. P/L statement CSVs are report-only.
- Paginated local transaction journal, including deposits, purchases, and other existing booked events.
- Extend reviewed Revolut X import to incremental completed external fiat purchases, with persistent evidence and whole-account balance reconciliation; no unattended booking.
- [b9 acceptance guide](docs/b9-acceptance.md).

## b8
- Read existing MarketInsights USD/SEK observations in SQLite read-only mode. Select only prior observations and receipts within the 60-minute causal window; persist immutable reference evidence separately from transaction history. No additional provider calls or fabricated FX.
- Independent SEK/USD moving-average basis and scoped net capital, unrealized holdings result and total value-minus-net-capital result with completeness and market-FX reference labels. Not TWR/XIRR or tax results.
- Explicit local confirmation of actual SEK amount for date-only PP USD deposits/withdrawals; no guessed clock time/rate and no ledger rewrite. Missing evidence remains missing.
- Label latest acquisition reference, localized transaction marker, distinguish trading time from verified full-period coverage.
- [b8 acceptance guide](docs/b8-acceptance.md).

## b7
- Period value / price change from first and last observed points, actual coverage dates, dynamic price precision. Portfolio value change is not cash-flow-adjusted return.
- Moving-average cost basis including acquisition fees in proven currencies, per-holding unrealized P/L and chronological basis/transaction overlay. No fabricated FX or cost basis; unsupported histories remain unavailable.
- Admin-only, explicitly reviewed initial Revolut X import for complete external fiat buys from a zero opening balance, only where all reported net received quantities reconcile exactly. Atomic local journal, stable hashed references, no automatic booking. Historical holdings before this window remain unverified.
- [b7 acceptance guide](docs/b7-acceptance.md).

## b6
- Both recurring HA callbacks run on the event loop. Dashboard status exposes last automatic poll and valuation timer ticks (reset on integration reload); existing broker cadence and manual cooldown unchanged.
- Current equity valuation uses the latest valid native quote and latest valid FX observation, with independent timestamps. Closed-market quotes remain labelled; missing or stale input stays unpriced. No historical transaction FX is inferred.
- [b6 acceptance guide](docs/b6-acceptance.md).

## b5
- Private local Portfolio Performance XML v70 import: dedicated equity accounts, matched trade/cash cross-entries, deposits/withdrawals, same-currency fees/taxes, explicit PP timezone. Crypto/mixed accounts excluded. Unsupported cases and negative opening balances fail closed.
- Preview runs the exact journal transaction then rolls it back; explicit review and matching preview token required for commit. Catalogs and events commit atomically; stable PP UUIDs protect reimport. Historical SEK FX is not inferred.
- Responsive wider panel layout, equity/crypto/cash filters, combined current valuation of imported PP equity accounts plus live Revolut X balances; no crypto double count. Market identities are manually selected from exact existing MarketInsights candidates. Unknown mappings stay unpriced.
- Stable resource URL without version parameter. Browser hard refresh after upgrade may be needed.
- [b5 installation and acceptance guide](docs/b5-acceptance.md).

## b4 (historical)
- Bundled responsive Premium Lovelace card, Swedish/English, SEK/USD, storage-resource registration (manual fallback).
- Actual Revolut X nonzero balances, current valuations only from verified MarketInsights identities and observed prices/FX, allocation, expandable native price charts, existing signals and scores where current. No additional market-provider requests.
- Local quarter-hour valuation observations in a separate SQLite store. Uses last known balances; no synthetic history, no historical returns, no automatic accounting.
- Current scope is Revolut X, not all accounts. Missing quote or FX makes valuation partial, never silently zero. Journal and broker balances are not combined.
- [b4 installation and acceptance guide](docs/b4-acceptance.md).

## b3 (historical)
- Fixed six-hour balance and twelve-hour history cadence; manual balance-only refresh at least one hour after any balance attempt. Attempt reservations persist before network access. One-time b3 bootstrap for existing b2 installations.
- Native HA refresh button and admin-only manual refresh API. Automatic checks every minute are local scheduler checks, not network requests.
- Separate private SQLite evidence inbox with deduplication by provider reference and normalized evidence fingerprint, preserved revisions, and cached current balance/history snapshots across restart.
- Fee relationship diagnostics (including gross vs net hypothetical zero-opening-balance comparison). No invented opening balances, FX, trades or cash flows; journal booking remains blocked until account/fee semantics and historical coverage are verified.
- Native HA local brand icon and logo.
- [b3 acceptance guide](docs/b3-acceptance.md).

## b2 (historical)
- Optional read-only Revolut X sync, disabled by default; local fixed credential files with strict permissions.
- Balance polling every 15 minutes by default, full bounded date-window history at most hourly.
- Admin-only status and private preview, persistent non-secret sync metadata, actual amounts never persisted by the bridge.
- Explicit optional account/asset mapping for read-only native-balance reconciliation.
- No automatic transaction booking. No orders/fills combined with account history, no trades, transfers or broker writes.
- See [b2 acceptance guide](docs/b2-acceptance.md) for credential setup and verification.

## b1 foundation
- Local append-only SQLite ledger, exact decimal postings, account and asset catalog.
- Deposits, withdrawals, buys, partial sells, FX, internal transfers, cash dividends, fee/tax debits, compensating reversals.
- Atomic batches, scoped external IDs, rejection of exact ambiguous economic duplicates across sources.
- Config flow, admin-only authenticated local API, no financial HA entities yet.
- Read-only existing MarketInsights states; exact configured identity, provenance and observed age. No polling, provider calls, watchlist modifications or direct database access.
- Standalone, GET-only Revolut X diagnostic probe. No automatic broker sync yet.

The b1 API returns **balances and observations, not valuations, P/L or returns**. Missing FX is preserved as missing; no inferred historical rates. Negative balances are a diagnostic for incomplete history. Cross-source fuzzy matching, asset-specific income attribution, corporate actions, crypto-to-crypto trades, cost basis, snapshots and PP migration are later stages. Exact matching cannot detect all cross-source duplicates.

## Installation / upgrade (after prerelease publication)
1. Back up HA and exclude the private /config/my_portfolio/ data directory from any Git backup.
2. Add this repository to HACS as a custom integration and select the beta release.
3. Restart Home Assistant, then add My Portfolio under Settings → Devices & services.
4. See [b1 acceptance guide](docs/b1-acceptance.md) for private local API calls.
5. Add the My Portfolio card to your dashboard; see b4 guide.

Runtime files are in /config/my_portfolio/. Journal data must not be copied to GitHub. Include the directory in authorized private backups; stop HA or use a consistent SQLite backup before copying. The database is not encrypted at rest; protect HA access and backups.

## Development
dev → CI → beta → runtime verification → main. Separate immutable calendar-version prereleases. MarketInsights remains unchanged. See [architecture](docs/architecture.md) and [Revolut X probe](docs/revolut-x-probe.md).
