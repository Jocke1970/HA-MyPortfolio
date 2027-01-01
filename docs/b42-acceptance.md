# b42 — estimated holdings return while reconciliation is pending

When every current holding has a value and an acquisition cost, show their difference as estimated unrealized return even if the account-level transaction reconciliation is incomplete. Keep the existing reconciliation status and do not show a complete or verified total return solely on that basis. Missing holdings, missing cost basis, or stale balances must still leave the amount unavailable.

No transaction matching, journal booking, broker balance or historical observation is changed by this display improvement. An excess of API observations over previously booked direct purchases still requires separate reconciliation.
