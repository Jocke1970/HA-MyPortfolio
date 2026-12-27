# b29 – Nordnet historical FX

For USD securities settled in SEK, a reviewed Nordnet CSV import can retain the export's rounded USD/SEK reference separately from the immutable journal. The settled SEK amount remains the booked amount. USD conversion uses this historical reference and is marked as approximate; it is not asserted to be the exact executed conversion rate. Nordnet dates have no execution time and no synthetic midnight quote is collected.

An existing Nordnet trade can be completed by reviewing the same complete statement again. Existing events are matched rather than duplicated. If the journal write succeeds but FX storage fails, retain the input and allow a reviewed retry. A conflicting previously recorded FX reference blocks the import instead of replacing it.

Revolut X already reuses eligible prior stored market references for matching transactions and allows reviewed historical references for missing buys/deposits. Missing evidence is not replaced with the current rate. Confirm the user's remaining missing events in Home Assistant after release; b29 does not fill them automatically when no eligible history exists.
