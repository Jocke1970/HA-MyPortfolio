# b30 – nearby historical FX

Revolut X events without an earlier historical USD/SEK observation may use the first observed rate within one hour after the transaction as an estimated reference. The observation time and source remain visible, and saved evidence is not replaced. Existing Nordnet and Portfolio Performance handling is unchanged.

After upgrade, check the three 5 December Revolut X purchases and their USD results. Confirm that the reference time is 21:33 UTC and the rate 10.36977 SEK/USD. Verify that missing values remain missing when no nearby reference is available.
