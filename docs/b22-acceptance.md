# b22 – read-only comparison of legacy PP events

The CSV import panel can compare a Revolut trading statement or a complete Nordnet transactions file with existing Portfolio Performance journal events. Comparison is strictly read-only; it creates no replacement plan, writes no journal or FX data and does not approve any matching or import.

A unique candidate requires matching transaction kind, net cash, quantity and time/date, plus ticker for Revolut or ticker/name for Nordnet. Multiple candidate edges are ambiguous. Neither broker identity nor account ownership is proven. The Nordnet journal does not preserve the old PP ISIN, so name/ticker comparison is not an ISIN verification. Revolut deposits have day-level time matching; Nordnet trade dates lack a verified execution time.

PP fee amounts are shown. Nordnet fee equality is reported separately from the net-cash match; Revolut fee breakdown cannot be compared from its trading statement. Balances, historical FX, full source coverage, corrections and identity must be reconciled before any migration can be considered. A file row without a PP candidate can already exist in the journal through another source.

Acceptance: use a backup and test both brokers with synthetic accounts, unique candidates, duplicates on either side, unsupported currencies/types, missing rows, fees and incorrect dates/quantities. Verify no event, asset, account, FX evidence or valuation history changes after comparison. Journal migration is intentionally not implemented.
