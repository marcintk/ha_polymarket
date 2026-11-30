from pathlib import Path

import pytest
import yaml

WORKFLOWS_DIR = Path(__file__).parent.parent / ".github" / "workflows"


@pytest.mark.parametrize(
    ("filename", "required_text"),
    [
        ("tests.yml", ["python -m pytest"]),
        ("validate.yml", ["hassfest", "hacs/action"]),
    ],
)
def test_workflow_is_valid_yaml_with_expected_content(filename, required_text):
    path = WORKFLOWS_DIR / filename
    text = path.read_text()
    data = yaml.safe_load(text)

    assert isinstance(data, dict)
    assert isinstance(data.get("jobs"), dict)
    for needle in required_text:
        assert needle in text
