import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
DEPENDABOT = ROOT / ".github" / "dependabot.yml"
CODEOWNERS = ROOT / ".github" / "CODEOWNERS"
SECURITY = ROOT / "SECURITY.md"


def _updates():
    data = yaml.safe_load(DEPENDABOT.read_text())
    assert data["version"] == 2
    return {u["package-ecosystem"]: u for u in data["updates"]}


@pytest.mark.parametrize("ecosystem", ["github-actions", "pip"])
def test_dependabot_ecosystem_weekly_at_root(ecosystem):
    updates = _updates()
    assert ecosystem in updates
    assert updates[ecosystem]["directory"] == "/"
    assert updates[ecosystem]["schedule"]["interval"] == "weekly"


def test_codeowners_assigns_everything_to_owner():
    lines = [line.strip() for line in CODEOWNERS.read_text().splitlines()]
    assert "* @marcintk" in lines


def test_security_policy_heading():
    text = SECURITY.read_text()
    first_heading = next(line for line in text.splitlines() if re.match(r"#+ ", line))
    assert first_heading == "# Security Policy"


@pytest.mark.parametrize("term", ["CodeQL", "OSSF Scorecard", "Dependabot"])
def test_security_policy_mentions_tooling(term):
    assert term in SECURITY.read_text()


def test_security_policy_does_not_mention_socket():
    assert "socket" not in SECURITY.read_text().lower()
