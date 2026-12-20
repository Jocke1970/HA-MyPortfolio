"""Private, read-only balance comparison against an explicitly mapped journal account."""
from decimal import Decimal, localcontext
import json
from pathlib import Path

from .ledger import ident, InvalidJournal
from .providers.revolut_x import CURRENCY


def read_mapping(directory):
    path = Path(directory) / "revx_balance_map.json"
    try:
        with path.open("rb") as stream:
            raw = stream.read(32769)
        if len(raw) > 32768:
            raise ValueError
        mapping = json.loads(raw)
        if not isinstance(mapping, dict) or set(mapping) != {"account", "assets"}:
            raise ValueError
        account = ident(mapping["account"])
        assets = mapping["assets"]
        if not isinstance(assets, dict) or not 1 <= len(assets) <= 2000:
            raise ValueError
        result = {}
        for currency, asset in assets.items():
            if not isinstance(currency, str) or not CURRENCY.fullmatch(currency):
                raise ValueError
            result[currency] = ident(asset)
        if len(set(result.values())) != len(result):
            raise ValueError
        return {"account": account, "assets": result}, "configured"
    except FileNotFoundError:
        return None, "not_configured"
    except (OSError, InvalidJournal, ValueError, TypeError):
        return None, "invalid_mapping"


def compare_balances(ledger, directory, balances, stale):
    mapping, state = read_mapping(directory)
    if mapping is None:
        return {"status": state, "rows": []}
    if balances is None:
        return {"status": "broker_balances_unavailable", "rows": []}
    if stale:
        return {"status": "broker_balances_stale", "rows": []}
    snapshot = ledger.snapshot()
    if mapping["account"] not in {a["id"] for a in snapshot["accounts"]}:
        return {"status": "unknown_ledger_account", "rows": []}
    catalog = {a["id"]: a for a in snapshot["assets"]}
    actual = {b["currency"]: b["total"] for b in balances}
    recorded = {p["asset"]: p["amount"] for p in snapshot["balances"] if p["account"] == mapping["account"]}
    rows = []
    with localcontext() as ctx:
        ctx.prec = 100
        for currency, asset_id in sorted(mapping["assets"].items()):
            asset = catalog.get(asset_id)
            entry = {"currency": currency, "asset": asset_id}
            if not asset or asset["kind"] not in ("cash", "crypto") or asset["symbol"] != currency:
                entry["status"] = "invalid_ledger_asset"
            elif currency not in actual:
                entry["status"] = "broker_currency_not_reported"
            else:
                local = Decimal(recorded.get(asset_id, "0"))
                remote = Decimal(actual[currency])
                delta = remote - local
                entry.update(broker_total=str(remote), ledger_total=str(local), difference=str(delta),
                             status="match" if delta == 0 else "different")
            rows.append(entry)
    # Unmapped balances are never silently ignored. This is diagnostic only.
    unmapped_nonzero = sum(Decimal(v) != 0 for k, v in actual.items() if k not in mapping["assets"])
    unmapped_ledger = sum(Decimal(v) != 0 for k, v in recorded.items() if k not in mapping["assets"].values())
    status = "match" if not unmapped_nonzero and not unmapped_ledger and all(r["status"] == "match" for r in rows) else "review_required"
    return {"status": status, "rows": rows, "unmapped_nonzero_count": unmapped_nonzero,
            "unmapped_ledger_nonzero_count": unmapped_ledger, "mutated_ledger": False}
