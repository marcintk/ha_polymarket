import configparser
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _requirement_lines():
    lines = (ROOT / "requirements_test_all.txt").read_text().splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]


def _name(line):
    return re.split(r"[><=~!]", line, maxsplit=1)[0].strip()


def test_requirements_test_all_lists_tooling():
    names = {_name(line) for line in _requirement_lines()}
    assert {"pytest", "pytest-cov", "mutmut"} <= names


def test_mutmut_is_pinned_exactly():
    mutmut_lines = [line for line in _requirement_lines() if _name(line) == "mutmut"]
    assert len(mutmut_lines) == 1
    assert re.match(r"^mutmut\s*==\s*\S+", mutmut_lines[0])


def test_setup_cfg_points_mutmut_at_component():
    parser = configparser.ConfigParser()
    read = parser.read(ROOT / "setup.cfg")
    assert read
    assert parser.get("mutmut", "paths_to_mutate") == "custom_components/polymarket"
