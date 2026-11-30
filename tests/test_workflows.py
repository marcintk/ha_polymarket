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


def test_validate_workflow_hacs_action_config():
    data = yaml.safe_load((WORKFLOWS_DIR / "validate.yml").read_text())

    hacs_steps = [
        step
        for job in data["jobs"].values()
        for step in job.get("steps", [])
        if str(step.get("uses", "")).startswith("hacs/action@")
    ]

    assert len(hacs_steps) == 1
    assert hacs_steps[0]["with"]["category"] == "integration"
    assert hacs_steps[0]["with"]["ignore"] == "brands"
