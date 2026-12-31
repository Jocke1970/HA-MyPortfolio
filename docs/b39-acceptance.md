# b39 — reviewed Revolut X cash conversion and order purchase

In My Portfolio select the Revolut X CSV and the corresponding Revolut bank CSV under Import and FX evidence → Revolut / Nordnet. Preview them, enter the actual total USD debited from the purchase receipt, check the shown transfer and conversion direction against Revolut, and verify the current broker balances before booking.

The importer currently supports one matched SEK bank transfer, one SEK-to-USD conversion, and one USD crypto order. The order total includes the fee. The statement exchange amounts are rounded; the SEK acquisition cost uses their ratio. Earlier transactions are not imported again. The entire Revolut X balance must reconcile to the existing journal plus this import. Reimport of the same reviewed evidence must report zero new events.

CSV order and transfer history cannot yet be mixed into the older API-only direct-purchase importer; further orders and more complex histories need additional support. The local CSVs and user data must never be committed. No broker account writes are made.
