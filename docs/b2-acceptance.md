# b2 Revolut X read-only bridge (runtime acceptance)

Upgrade the existing HACS integration to v2026.12.0b2 after beta publication; restart HA. No new integration entry is required. b1 transaction ledger is retained without migration. Revolut X is disabled by default, so old installations make no cloud requests until explicitly enabled.

## Security / credentials

Use only the read-only API key already tested. Check the applicable Revolut X terms for account data access and local handling. The integration does not create, cancel, or modify orders, and cannot transfer funds. It accepts a GET-only endpoint allowlist. It does not import transactions or modify journal data.

Before placing files, **exclude /config/my_portfolio/ from all Git backups**, including HA configuration mirrors (the repository .gitignore cannot protect a different repo). Use protected local HA backups; files are not encrypted at rest. Do not copy any key or financial data to GitHub or chat. Restrict HA admin accounts.

Use a trusted local HA terminal or authenticated SCP/SFTP to place the existing Ed25519 private key and the read-only API key in:
- /config/my_portfolio/revx-private.pem (entire PEM including BEGIN / END, exact contents from Linux laptop).
- /config/my_portfolio/revx-api.key (single API key, no quotes).

Both files must be regular files, non-symlinks and permissions 0600 or stricter. Use umask 077 before creating them. No credentials in HA config-entry data or options. Never upload the private key to Revolut. No secrets in command arguments, screenshots, command history or logs. If copying between machines use an authenticated trusted connection. Configure IP restriction for HA's actual outgoing IP if applicable.

In HA: Settings → Devices & services → My Portfolio → Configure.
Enable read-only sync; defaults balance interval 15 minutes (15–120), history 31 days (1–31) and at most hourly history refresh. Saving options reloads the local integration; the first poll runs in a background task.
Disable or revoke the key to stop access. HTTP 401/403 blocks further calls until manual reload, 429/other failures stop the current poll with no retries; the next scheduled poll is no earlier than the configured interval.

## Verify status (safe diagnostic)
On your Linux laptop:

```bash
HA_URL="http://homeassistant.local:8123"
read -rsp "Home Assistant admin token: " TOKEN
echo
curl -sS -H "Authorization: Bearer $TOKEN" "$HA_URL/api/my_portfolio?view=revolut_x_status" | python3 -m json.tool
unset TOKEN HA_URL
```

Look for enabled, preview-only, actual balance count, nonzero count, timestamps, history count and coverage flags. If running=true, wait until background poll completes, then repeat. No credentials, amounts or transaction IDs in status. Auth errors are sanitized (stage, HTTP code). Before sharing check results.

## Private preview (contains real monetary data, do not post raw)
GET /api/my_portfolio?view=revolut_x_preview as HA admin. Returns observed native balances, list legs and optional detailed legs, coverage, a hashed transaction reference and read-only reconciliation. Account type is preserved; names, addresses, description and actual broker transaction IDs are omitted. List and detail amounts are separate evidence; missing fee is null, never inferred as zero. Pagination uses five pages per seven-day window, 20 records per page, max 50 detail calls per full scan. Incomplete windows/details are marked. Historical orders and fills are not loaded in HA b2; the standalone probe can still test them.

First inspect privately whether source account types show ordinary Revolut vs Revolut X and which leg carries the fee. Report field names, types and relationship checks, not actual financial values. The b1 ledger overview must remain unchanged after polling. Restart HA and confirm the last attempt/success/counts persist in revx_status.json while in-memory previews are refreshed; data is explicitly unavailable until refreshed. Disable sync and confirm no further calls. Test non-admin requests return 403.

## Optional read-only reconciliation

No account binding is guessed. Once the actual ledger account and instrument IDs exist, create /config/my_portfolio/revx_balance_map.json with explicitly approved mapping (fictional example):
```json
{"account":"revx","assets":{"USD":"cash:USD","BTC":"my-bitcoin-id"}}
```
Keep this private too. The preview compares each mapped native balance against the selected journal account, flags missing/stale/unknown assets and unmapped nonzero balances on both sides. A difference is diagnostic, not an instruction to inject a deposit, trade, or adjustment. A match does not establish full historical coverage. No mapping UI yet; b3 will reconcile verified real history before creating journal entries.
