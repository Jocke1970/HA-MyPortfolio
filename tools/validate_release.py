"""Small release gate shared by CI and publishing."""
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
component = root / "custom_components" / "my_portfolio"
assert sorted(p.name for p in component.parent.iterdir() if p.is_dir() and not p.name.startswith("__")) == ["my_portfolio"]
manifest = json.loads((component / "manifest.json").read_text())
assert manifest["domain"] == "my_portfolio"
assert manifest["config_flow"] is True
pattern = r"\d{4}\.\d{1,2}\.\d+(?:b[1-9]\d*)?"
if "--beta" in sys.argv:
    pattern = r"\d{4}\.\d{1,2}\.\d+b[1-9]\d*"
assert re.fullmatch(pattern, manifest["version"])
for lang in ("sv", "en"):
    json.loads((component / "translations" / f"{lang}.json").read_text())
print(manifest["version"])
