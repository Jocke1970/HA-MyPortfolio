# HA-MyPortfolio

Independent Home Assistant portfolio manager, companion to MarketInsights. Actual transactions only; no simulated executions, trading or broker order interface.

**Development status:** 2026.12.0b1 foundation on dev. No stable release yet. Do not import irreplaceable production history into this initial version without a verified backup and acceptance tests.

## b1
- Local append-only SQLite ledger, exact decimal postings, account and asset catalog.
- Deposits, withdrawals, buys, partial sells, FX, internal transfers, cash dividends, fee/tax debits, compensating reversals.
- Atomic batches, scoped external IDs, rejection of exact ambiguous economic duplicates across sources.
- Config flow, admin-only authenticated local API, no financial HA entities yet.
- Read-only existing MarketInsights states; exact configured identity, provenance and observed age. No polling, provider calls, watchlist modifications or direct database access.
- Standalone, GET-only Revolut X diagnostic probe. No automatic broker sync yet.

The b1 API returns **balances and observations, not valuations, P/L or returns**. Missing FX is preserved as missing; no inferred historical rates. Negative balances are a diagnostic for incomplete history. Cross-source fuzzy matching, asset-specific income attribution, corporate actions, crypto-to-crypto trades, cost basis, snapshots and PP migration are later stages. Exact matching cannot detect all cross-source duplicates.

## Installation (once a beta is published)
1. Back up HA and exclude the private /config/my_portfolio/ data directory from any Git backup.
2. Add this repository to HACS as a custom integration and select the beta release.
3. Restart Home Assistant, then add My Portfolio under Settings → Devices & services.
4. See [b1 acceptance guide](docs/b1-acceptance.md) for private local API calls.
5. The Premium dashboard is scheduled for b2; do not expect a Lovelace card in b1.

Runtime files are in /config/my_portfolio/. Journal data must not be copied to GitHub. Include the directory in authorized private backups; stop HA or use a consistent SQLite backup before copying. The database is not encrypted at rest; protect HA access and backups.

## Development
dev → CI → beta → runtime verification → main. Separate immutable calendar-version prereleases. MarketInsights remains unchanged. See [architecture](docs/architecture.md) and [Revolut X probe](docs/revolut-x-probe.md).
