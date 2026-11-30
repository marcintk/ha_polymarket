import json
from pathlib import Path

HACS_PATH = Path(__file__).resolve().parent.parent / "hacs.json"


def test_hacs_json_is_valid_with_name():
    data = json.loads(HACS_PATH.read_text(encoding="utf-8"))

    assert isinstance(data, dict)
    assert isinstance(data.get("name"), str)
    assert data["name"].strip() != ""
