import re
import tomllib

from tests import ROOT


def test_agents_tasks_exist_in_mise():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    defined = tomllib.loads((ROOT / "mise.toml").read_text(encoding="utf-8"))["tasks"]
    referenced = set(re.findall(r"mise run ([a-z-]+)", agents))
    assert referenced
    assert referenced <= set(defined)
