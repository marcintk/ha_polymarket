import tomllib
from pathlib import Path

import pytest

MISE_PATH = Path(__file__).resolve().parent.parent / "mise.toml"

EXPECTED_TASKS = [
    "install",
    "test",
    "coverage",
    "lint",
    "typecheck",
    "fix",
    "check",
    "ci",
    "mutate",
    "mutate-summary",
    "setup",
    "pre-commit",
    "not-main",
    "format-md",
    "coverage-summary",
    "lint-staged",
]


@pytest.fixture(scope="module")
def mise():
    with MISE_PATH.open("rb") as f:
        return tomllib.load(f)


def _run_text(task):
    run = task["run"]
    if isinstance(run, str):
        return run
    return "\n".join(item if isinstance(item, str) else item.get("task", "") for item in run)


def _run_tasks(task):
    run = task["run"]
    if isinstance(run, str):
        return [run]
    return [item["task"] if isinstance(item, dict) else item for item in run]


def test_mise_toml_defines_expected_tooling(mise):
    assert mise["tools"]["python"] == "3.14"
    assert "{{config_root}}/.venv/bin" in mise["env"]["_"]["path"]

    tasks = mise["tasks"]
    for name, task in tasks.items():
        assert task.get("description", "").strip(), name
    for name in EXPECTED_TASKS:
        assert name in tasks, name

    assert "ruff check" in _run_text(tasks["lint"])
    assert "ruff format --check" in _run_text(tasks["lint"])
    assert "prettier --check" in _run_text(tasks["lint"])
    assert "ruff format" in _run_text(tasks["fix"])
    assert "coverage report --format=markdown" in _run_text(tasks["coverage-summary"])
    assert "prettier --write" in _run_text(tasks["format-md"])
    assert "pytest" in _run_text(tasks["coverage"])
    assert "--cov" in _run_text(tasks["coverage"])
    assert "mypy" in _run_text(tasks["typecheck"])
    assert "mutmut run" in _run_text(tasks["mutate"])
    assert "requirements_test_all.txt" in _run_text(tasks["install"])
    assert "core.hooksPath .githooks" in _run_text(tasks["setup"])

    assert _run_tasks(tasks["check"]) == ["lint", "typecheck", "coverage"]
    assert _run_tasks(tasks["ci"]) == ["check"]
    assert _run_tasks(tasks["pre-commit"]) == ["not-main", "lint-staged"]


def test_mise_toml_defines_release_tasks(mise):
    tasks = mise["tasks"]
    for name in [
        "package",
        "release-validate-tag",
        "release",
        "release-sign",
        "release-provenance",
        "mutate-summary",
        "mutate-report-failure",
    ]:
        assert name in tasks, name
        assert tasks[name].get("description", "").strip(), name

    assert "scripts.release.package" in _run_text(tasks["package"])
    validate = _run_text(tasks["release-validate-tag"])
    assert "scripts.release.validate_tag" in validate
    assert "GITHUB_REF_NAME" in validate
    assert tasks["release"]["run"] == [{"task": "check"}, {"task": "package"}]
    sign = _run_text(tasks["release-sign"])
    assert "cosign sign-blob" in sign
    assert "dist/polymarket.zip" in sign
    provenance = _run_text(tasks["release-provenance"])
    assert "dsseEnvelope" in provenance
    assert "ATTESTATION_BUNDLE" in provenance
    assert "dist/polymarket.zip.intoto.jsonl" in provenance
    assert "scripts.mutation.summary" in _run_text(tasks["mutate-summary"])
    assert "scripts.mutation.report_failure" in _run_text(tasks["mutate-report-failure"])


@pytest.mark.parametrize(
    "name", ["test", "coverage", "lint", "typecheck", "fix", "mutate", "mutate-summary"]
)
def test_mise_tasks_depend_on_install(mise, name):
    assert "install" in mise["tasks"][name]["depends"]


def test_mise_install_is_skippable_when_nothing_changed(mise):
    install = mise["tasks"]["install"]
    assert "requirements_test_all.txt" in install["sources"]
    assert isinstance(install["outputs"], list)
    assert install["outputs"]
