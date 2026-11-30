import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _is_ignored(path: str) -> bool:
    result = subprocess.run(
        ["git", "check-ignore", "-q", path],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    assert result.returncode in (0, 1), result.stderr
    return result.returncode == 0


@pytest.mark.parametrize(
    "path",
    [
        ".bashrc",
        ".bash_profile",
        ".zshrc",
        ".zprofile",
        ".profile",
        ".gitconfig",
        ".gitmodules",
        ".ripgreprc",
        ".idea",
        ".vscode",
        ".mcp.json",
        ".claude/settings.json",
        ".claude/human-factor.json",
        "docs/updates/plan.md",
        "reports/mutation/x.json",
        "htmlcov/index.html",
        "mutants/x.py",
        "dist/polymarket.zip",
        ".venv/bin/python",
        ".pytest_cache/x",
        ".coverage",
        "__pycache__/x.pyc",
    ],
)
def test_path_is_ignored(path):
    assert _is_ignored(path)


@pytest.mark.parametrize(
    "path",
    [
        ".claude/agents/reviewer.md",
        "custom_components/polymarket/sensor.py",
        "mise.toml",
        ".githooks/pre-commit",
        ".github/workflows/integration-build-and-test.yml",
        "hacs.json",
    ],
)
def test_path_is_not_ignored(path):
    assert not _is_ignored(path)
