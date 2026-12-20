# Architecture decisions

- Separate repository and HACS integration, HA domain my_portfolio, base currency SEK; USD is a later presentation currency.
- My Portfolio is authoritative after a one-time Portfolio Performance import and reconciliation. Later on-demand export to PP; no file monitoring or live bidirectional sync.
- Three logical stores: authoritative immutable ledger, derived persistent valuations, analytics cache. b1 creates only ledger.sqlite3; future databases must separate recorded valuation evidence from rebuildable results.
- Accounts and asset identities are immutable in b1; changes require future explicit audited migration. Cash identity is cash:ISO; equity/crypto internal ID is independent from source ID; no ticker guessing. Portfolio scope is all explicitly registered accounts; transfer between two accounts is internal.
- Event identity = source + stable account/import scope + source-native external ID. Exact normalized timestamp/kind/legs fingerprint excludes source and FX evidence, so ambiguous identical economic rows fail closed. No automatic fuzzy matching; no claim that equivalent timestamps of different precision, aggregated fills or distinct source layouts are recognized. Re-imports with conflicting payloads fail.
- Journal amounts are base-10 strings, not floats. Principal, fee and tax legs are distinct. Optional actual/observed FX evidence belongs to cash legs; absent evidence stays unknown. No tax reporting, cash-flow computation, market valuation or cost-basis calculation in b1.
- Corrections via exact compensating reversals, never update/delete original events. Reversal posting date cannot precede original. Cost and performance treatment of reversals to be specified separately.
- No account statement reconciliation yet. Negative derived balances are reported, not silently filled. Complete history must be confirmed before trusted analytics.
- Market bridge consumes HA state snapshots only. No provider calls, no MI private database access, no triggers, no watchlist mutations, no Championship involvement. Observed quote is not necessarily fresh or eligible; b2 must check source-specific freshness/session and FX before valuation. No synthetic data.
- API restricted to authenticated HA admins. No financial sensors or diagnostics dump. No remote broker mutation, even with credentials. Repository contains only fictional fixtures.
- Revolut X probe early in b1; adapt later after real endpoint/schema, terms and account coverage verification. Use GET-only allowlist and a read-only key. Do not save raw broker data, IDs or credentials in probe output.
- Release gates: dev CI; separate beta release after explicit promotion; runtime checks on HA OS; stable only after approval. No changes to HA-MarketInsights.

## Roadmap
b1 journal and proof-of-concept; b2 optional read-only Revolut X balance/transaction preview; b3 verified automated import with explicit account and asset mappings; b4 Premium dashboard and reliable valuation; b5 PP import; b6 performance and real historical snapshots; b7+ risk/allocation; later PP export and verified fundamentals. Versions are provisional.

## b2 Revolut X
- Source: verified REST account balances and transaction list/detail, no provider-side writes. Weekly windows, bounded cursors and detail cap. Deduplicate identical provider IDs in memory; conflicting same-ID snapshots fail closed.
- Credentials in 0600 local files outside config entry; explicit opt-in via options. Metadata-only atomic status file, no raw responses or financial preview persisted. Cached preview and balances are private admin-only and explicitly stale/unavailable on errors or restart.
- Balance polling configurable (15–120 min); history at most hourly with requested range 1–31 days. No retries; authorization failures block until reload. No journal modifications.
- Explicit optional balance comparison with one selected ledger account and mapped assets; no inferred mappings, no automatic corrections. No automatic import, cost-basis calculation or capital-flow classification in b2.


## b3 Revolut X evidence staging
- Fixed 360-minute balance/720-minute history periods, plus manual balance-only poll at least 60 minutes after any balance attempt. A manual balance attempt resets the automatic balance timer, not the history timer. Local one-minute scheduler checks due times. Persist reservations before network; no retry on failed poll. HTTP authorization failure blocks until reload; the persisted interval still applies.
- One-time upgrade bootstrap because b2 cached no financial observations persistently. Thereafter attempt timestamps survive restart/reload, including failed attempts. Cached snapshots remain available with explicit stale flags; disable sync stops new requests and marks cached data stale.
- Separate private revx_inbox.sqlite3 retains normalized observations per hashed provider reference and evidence fingerprint, plus latest balance/history snapshots. Identical repeated observations ignored; changed evidence retained as revisions (not extra transactions). No claim that distinct provider IDs with equivalent economics are duplicates.
- No journal writes from the bridge. Observed cross-account buys (ordinary Revolut to Revolut X) cannot be represented as a same-account buy without verified funding/transfer evidence. Fee diagnostic compares list/detail and current balance hypotheses, not a basis for automatic accounting. Ledger booking, historical SEK FX and validated mappings remain next gate.
- No secrets or private information in repository. Include all local DB files in protected HA backups, not Git.


## b4 Premium dashboard
- Admin-only current dashboard and value-free dashboard status endpoints; authenticated existing MarketInsights local history used only when expanding instrument graphs. No extra quote-provider calls. Explicit common crypto identity map and cash whitelist; unknown identifiers remain unpriced.
- Total shown only when every nonzero balance has an observed valuation in selected currency; otherwise labeled priced subtotal. Current available cash uses available rather than total. MarketInsights SEK price, paired USD observation, and fresh timestamp-compatible direct/inverse FX conversion only. No fixed/stablecoin parity.
- Current scope Revolut X only; avoid double counting unverified journal entries. Score/signal sourced from MarketInsights published current analysis, not simulated trades; unavailable on ambiguity/age. Cash/crypto status separate.
- Valuations stored separately every 15 minutes only when broker balances are nonstale and at least one display currency has complete pricing. Uses last-known broker balance timestamp; not a cash-flow-adjusted return or proof holdings were unchanged. Persist observed points only; graph gaps or lack of history never filled. No older backfill. Retain all observations; display samples actual subset for long periods.
- Static frontend code contains no secrets; auto registration through loaded Lovelace storage resource collection with non-destructive path matching. YAML mode requires manual resource. Frontend fetches live local API and does not persist portfolio values in browser storage.


## b5 — isolated PP equity migration
- Supports PP XML version 70, bounded parser, no XML external entities, relative XStream references decoded through strict tree paths. Only separated cash+portfolio accounts containing ISIN-backed non-CoinGecko securities are considered; mixed and crypto accounts skipped in their entirety. Supports paired BUY/SELL and standalone DEPOSIT/REMOVAL, same-currency FEE/TAX from portfolio transactions, exact 1e-2 currency and 1e-8 share scale. Unsupported events fail closed for selected accounts. Explicit timezone for naive PP times; reject ambiguous/nonexistent DST times.
- PP UUIDs form stable account/asset/event identities. Cash and portfolio legs of a dedicated pair collapse into one logical brokerage account to satisfy journal conservation and prevent cash double booking. No inferred SEK rates, funding origins or historical data from PP quoted price fields. Import assumes provided dedicated account history and ownership are accurate, review required; no unsupported transfer conversion. Cross-source duplicate detection is not perfect.
- Preview uses atomic journal transaction and rollback; commit must match plan digest. Catalog and transaction entries atomic. Raw XML is received locally only, not persistently saved. Explicit market mapping to existing MarketInsights identity; no automatic ticker inference. Asset metadata immutable after commit; choose mappings first. Existing manual journal accounts are not automatically merged.
- Dashboard combined scope includes broker balances and PP-imported dedicated account positions, not other unverified journal data. PP holdings are static until another reviewed import; cash balances not broker-reconciled. Portfolio snapshots retain scope; older Revolut-only snapshots not displayed in combined chart. No performance inferred. Stable resource URL.
