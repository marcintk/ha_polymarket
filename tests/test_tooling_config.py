import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _requirement_lines():
    lines = (ROOT / "requirements_test_all.txt").read_text().splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]


def test_requirements_test_all_pins_every_entry_and_lists_tooling():
    lines = _requirement_lines()
    assert lines
    for line in lines:
        assert re.match(r"^[A-Za-z0-9_.\-]+==\S+$", line), line
    names = {line.split("==", 1)[0] for line in lines}
    required = {
        "pytest",
        "pytest-cov",
        "mutmut",
        "pyyaml",
        "ruff",
        "mypy",
        "homeassistant",
        "pytest-asyncio",
    }
    assert required <= names


def test_pyproject_holds_tool_config_and_setup_cfg_is_gone():
    with (ROOT / "pyproject.toml").open("rb") as handle:
        tool = tomllib.load(handle)["tool"]

    assert tool["ruff"]["line-length"] == 100

    pytest_opts = tool["pytest"]["ini_options"]
    assert pytest_opts["pythonpath"] == ["."]
    assert pytest_opts["testpaths"] == ["tests"]
    assert pytest_opts["asyncio_mode"] == "auto"
    assert pytest_opts["asyncio_default_fixture_loop_scope"] == "function"

    assert tool["coverage"]["run"]["source"] == ["custom_components/polymarket"]
    assert tool["coverage"]["run"]["branch"] is True
    assert tool["coverage"]["report"]["fail_under"] == 100
    assert tool["coverage"]["report"]["show_missing"] is True

    mutate_paths = tool["mutmut"]["paths_to_mutate"]
    assert mutate_paths == ["custom_components/polymarket"]
    assert (ROOT / mutate_paths[0]).is_dir()

    assert not (ROOT / "setup.cfg").exists()


def test_ruff_lint_is_configured():
    with (ROOT / "pyproject.toml").open("rb") as handle:
        lint = tomllib.load(handle)["tool"]["ruff"]["lint"]

    assert isinstance(lint["select"], list)
    assert lint["select"]
    assert "custom_components/polymarket/*" in lint["per-file-ignores"]


def test_mutmut_runs_only_module_tests():
    with (ROOT / "pyproject.toml").open("rb") as handle:
        mutmut = tomllib.load(handle)["tool"]["mutmut"]

    package = ROOT / "custom_components" / "polymarket"
    stems = sorted(
        path.stem for path in package.glob("*.py") if path.name not in {"__init__.py", "const.py"}
    )
    expected = [f"tests/test_{stem}.py" for stem in stems]

    assert expected
    for relative in expected:
        assert (ROOT / relative).is_file(), relative
    assert mutmut["pytest_add_cli_args_test_selection"] == expected
