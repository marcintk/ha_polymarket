import json
from pathlib import Path

MANIFEST_PATH = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "polymarket"
    / "manifest.json"
)


def test_manifest_keys_are_domain_name_then_alphabetical():
    with MANIFEST_PATH.open(encoding="utf-8") as f:
        manifest = json.load(f)

    keys = list(manifest.keys())
    others = sorted(k for k in keys if k not in ("domain", "name"))

    assert keys == ["domain", "name"] + others
