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
b1 journal and proof-of-concept; b2 Premium dashboard and reliable valuation; b3 PP import and reconciliation; b4 performance and real historical snapshots; b5 risk/allocation; broker sync advanced if probe succeeds; later PP export and verified fundamentals. Versions are provisional.
