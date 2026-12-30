# b36 – confirmed Revolut purchase fees

For a previously booked Revolut trading CSV buy with one USD cash amount, an admin can explicitly enter the fee already included in the total from the holding details. Each saved confirmation is stored separately alongside historical evidence, keyed by the specific event; the ledger and cash amounts are not modified. Repeated identical submissions are idempotent and later corrections are appended. Fee amounts must be between zero and the total.

Cost basis including fees is unchanged; the confirmed fee makes cost excluding fees and both chart references available when currency evidence is available. If another buy has an unknown fee, the aggregate excluding-fee basis remains unavailable until completed. Test NOK with 0.95 USD: total remains 25 USD, excluding fees is 24.05 USD. Verify SEK and USD, restart persistence, a corrected fee, and no duplicate transactions or changes to portfolio total.
