# b1 acceptance (after beta installation)

Use a test installation or backup before recording real entries. Do not put an HA token in command history, a repo, or screenshots. This endpoint requires an administrator token. Do not share results containing financial data.

The API is at /api/my_portfolio. GET overview includes catalog, derived native balances, negative balance count and matched market observations (if enabled in MarketInsights). GET ?view=history&limit=100&offset=0 lists actual events. Mutations POST JSON with action and data. A 400 rejects invalid/conflicting rows, 403 denies non-admin users; 503 indicates unavailable journal. No data should be returned to ordinary users. For now there is no UI; this is a developer acceptance interface.

Example on Linux Mint using a fictional test account. The token prompt is hidden; Python never prints the token. Use local trusted HA connection (prefer HTTPS where configured).

```bash
read -rsp 'HA admin token: ' TOKEN; echo
export TOKEN HA_URL="http://homeassistant.local:8123"
python3 - <<'PY'
import os, json, urllib.request
url = os.environ["HA_URL"] + "/api/my_portfolio"
headers = {"Authorization": "Bearer " + os.environ["TOKEN"], "Content-Type": "application/json"}
def call(action, data):
    req = urllib.request.Request(url, data=json.dumps({"action":action,"data":data}).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=15) as response:
        print(json.load(response))
call("add_account", {"id":"test","name":"Fictional test"})
call("add_asset", {"id":"cash:SEK","kind":"cash","name":"Swedish krona","symbol":"SEK"})
call("add_asset", {"id":"test-btc","kind":"crypto","name":"Bitcoin","symbol":"BTC","market_id":"crypto:bitcoin"})
e = {"source":"manual","scope":"test","external_id":"demo-1","kind":"deposit","at":"2026-12-01T10:00:00+01:00",
     "postings":[{"account":"test","asset":"cash:SEK","amount":"100.00"}]}
call("append", [e])
call("append", [e])  # must return duplicate
with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15) as response:
    print(json.load(response))
PY
unset TOKEN HA_URL
```

Acceptance:
- 100 SEK fictional balance, exactly one transaction, duplicate response for second import.
- Restart HA; same ledger contents and number of events.
- Existing enabled Bitcoin entity returns a real observed quote; not-enabled identity returns missing, not zero.
- Non-admin API requests return 403; request without authentication returns 401.
- No changed MarketInsights configuration or collector/Championship state.
- Confirm journal is excluded from Git backups and included in protected HA backups.
- Preserve test data separately from a real portfolio. There is intentionally no wipe/delete endpoint. For a test-only journal, after stopping HA and backing up, explicitly move the test directory outside the live path before starting real data; never perform this on production history.
