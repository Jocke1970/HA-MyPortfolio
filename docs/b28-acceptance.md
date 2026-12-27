# b28 – cost-basis coverage

The cost-basis coverage counter counts securities with a known acquisition value in the selected currency, independent of whether the current quote or unrealized result is available. The unrealized-result and complete-valuation rules are unchanged. Cash is excluded from the security count. Missing historical currency conversion still leaves the corresponding cost basis unavailable.

Acceptance: test a known basis with no quote, a stale/daily fallback with known basis, a primary quote without a known basis, and missing historical FX. Check SEK and USD independently; verify estimated versus complete result gates and all journal/FX data remain unchanged.
