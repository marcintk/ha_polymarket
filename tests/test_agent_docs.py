import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / "AGENTS.md"
CLAUDE = ROOT / "CLAUDE.md"
MISE = ROOT / "mise.toml"


@pytest.fixture
def agents_text():
    assert AGENTS.is_file()
    return AGENTS.read_text(encoding="utf-8")


def test_agents_title(agents_text):
    first = agents_text.splitlines()[0]
    assert first.startswith("# ")
    assert "polymarket" in first.lower()


@pytest.mark.parametrize(
    "needle",
    ["mise run ci", "mise run setup", "100%", "tests/", "mise run mutate"],
)
def test_agents_mentions(agents_text, needle):
    assert needle in agents_text


def test_agents_tasks_exist_in_mise(agents_text):
    defined = tomllib.loads(MISE.read_text(encoding="utf-8"))["tasks"]
    referenced = set(re.findall(r"mise run ([a-z-]+)", agents_text))
    assert referenced
    assert referenced <= set(defined)


def test_agents_states_production_debt(agents_text):
    assert "custom_components/polymarket" in agents_text
    assert "typecheck" in agents_text
    assert "per-file" in agents_text


def test_claude_points_at_agents():
    assert CLAUDE.is_file()
    assert "AGENTS.md" in CLAUDE.read_text(encoding="utf-8")
