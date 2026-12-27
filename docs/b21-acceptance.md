# b21 – Nordnet mapping and legacy PP records

The Nordnet USD transaction preview exposes the CSV's ISIN even when no existing price mapping is available. The user enters ticker and exchange MIC, searches local Easy Stock sensors, reviews the candidate and explicitly confirms registration and source binding. The entered ISIN is locked to the CSV ISIN. Import is previewed again before a separate journal-booking confirmation. Source sensor freshness and identity checks remain in MarketInsights.

New Portfolio Performance XML imports are retired in the UI and API. Existing PP journal events, account IDs, holdings, cost basis, FX evidence, duplicate detection and overlap guards must remain supported. This version does not migrate or replace old journal entries. Any later migration must first show the matched broker records, unmatched rows, fees, balances and conflicts for review, then apply an explicitly approved atomic and idempotent replacement with recovery support.

Acceptance: test Nordnet preview with a new USD instrument, missing/ambiguous/stale sensors, conflict checks, explicit review, separate booking, duplicate replay and a legacy PP overlap. Verify existing PP-backed holdings and Revolut cross-source matching are unchanged. SEK security registration and migration are future work.
