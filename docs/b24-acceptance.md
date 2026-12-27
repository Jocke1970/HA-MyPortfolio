# b24 – separate cash display

The dashboard counts and lists non-cash positions under Holdings. Cash remains in the portfolio valuation, coverage and allocation calculations and is displayed in a separate expandable Cash section, with a row per account and currency. FX-converted amounts show their currency rate where available. Asset type, not ticker text, decides whether a row is cash; an equity named NOK remains an equity.

Acceptance: test both currencies, multiple accounts, a cash-only portfolio, missing exchange rates, small positions and equity/crypto filters. Verify totals and allocation remain unchanged, and the total coverage denominator still includes unpriced cash. This is a presentation-only change; the journal and legacy migration state are untouched.
