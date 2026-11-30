from pathlib import Path

GITIGNORE = Path(__file__).resolve().parent.parent / ".gitignore"

REQUIRED = {
    ".pytest_cache/",
    ".coverage",
    "mutants/",
    ".venv/",
    ".idea/",
    ".vscode/",
}


def test_gitignore_contains_required_entries():
    lines = {line.strip() for line in GITIGNORE.read_text().splitlines() if line.strip()}
    missing = REQUIRED - lines
    assert not missing, f"missing .gitignore entries: {sorted(missing)}"
