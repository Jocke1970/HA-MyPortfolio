# Revolut X read-only proof of concept

Do not post the API key, PEM, raw response or personal transaction data to GitHub or chat. First confirm that use and local storage comply with the applicable country/account terms. The probe does not place or cancel orders, transfer funds, or write raw account data to disk.

Official documentation:
- https://developer.revolut.com/docs/guides/crypto-exchange/get-started/create-an-api-key
- https://developer.revolut.com/docs/guides/crypto-exchange/get-started/authenticate-requests
- https://developer.revolut.com/docs/api/revolut-x-crypto-exchange

On Linux Mint, after cloning the dev repository, use the separate virtual environment:
```bash
python3 -m venv .venv
. .venv/bin/activate
pip install cryptography
mkdir -p ~/.config/my-portfolio
chmod 700 ~/.config/my-portfolio
# Only generate if you do not already have a key:
(umask 077; set -C; openssl genpkey -algorithm ED25519 > ~/.config/my-portfolio/revx-private.pem)
openssl pkey -in ~/.config/my-portfolio/revx-private.pem -pubout -out ~/.config/my-portfolio/revx-public.pem
```

Create a key in Revolut X's API key settings using ONLY the public PEM and select **read-only** permissions. Keep the private key local. If an IP allowlist is configured, allow only the actual client IP. Do not enable trading.

Run:
```bash
python tools/revolut_x_probe.py --private-key ~/.config/my-portfolio/revx-private.pem --days 7
```
The key is requested via hidden prompt. Probe sends signed GET requests for balances, account transactions, historical orders and one detail/fills sample if present. It follows at most two cursor pages per listing by default (up to five explicitly), a bounded total range of 1–31 days, automatically split into windows of at most 7 days, no retries or redirects. A failed endpoint stops the probe and reports HTTP status without body. Only row counts, allowlisted transaction type/status counts, field names and coverage flags are printed. Shared boundary rows can overlap; unique-ID counts reveal overlaps. An incomplete window is explicitly reported. No IDs, amounts or balances. Review the report before sharing. Empty arrays are not proof of full historical coverage; a nonempty cursor at limit is incomplete.

Repeat with 31 days after successful 7-day test. Cursor behavior and observed IDs identify schema capability; actual retained history, permission scope and coverage of deposits, transfers, staking and fees remain to be verified before an importer or persistent sync is enabled. Never import both orders/fills and transactions as independent trades.
