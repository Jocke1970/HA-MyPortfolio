# b42 — reconcile reviewed Revolut X CSV events

Reconcile each extra Revolut X API observation against an already-booked CSV deposit, SEK/USD conversion or crypto order using account type, currencies, exact amounts, fee, order type and transaction time. Previously booked direct purchases must still have their original API references. Unmatched, ambiguous, conflicting, revised, or incomplete observations keep reconciliation pending. The matching is local and read-only; it does not create, replace or delete journal events.

When every current holding has a value and an acquisition cost, show their difference as estimated unrealized return even if the account-level transaction reconciliation is incomplete. Keep the existing reconciliation status and do not show a complete or verified total return solely on that basis. Missing holdings, missing cost basis, or stale balances must still leave the amount unavailable.

No broker balance, journal event or historical observation is changed. Test in Home Assistant after upgrading: previously booked CSV order plus its API observations should reconcile without duplicating events. Test again with changed details or an unrelated new observation and confirm reconciliation is pending.
