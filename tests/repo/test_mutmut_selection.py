import tomllib

from tests import ROOT


def test_mutmut_runs_only_module_tests():
    with (ROOT / "pyproject.toml").open("rb") as handle:
        mutmut = tomllib.load(handle)["tool"]["mutmut"]

    package = ROOT / "custom_components" / "polymarket"
    stems = sorted(
        path.stem for path in package.glob("*.py") if path.name not in {"__init__.py", "const.py"}
    )
    expected = [f"tests/unit/test_{stem}.py" for stem in stems]

    assert expected
    for relative in expected:
        assert (ROOT / relative).is_file(), relative
    assert mutmut["pytest_add_cli_args_test_selection"] == expected
