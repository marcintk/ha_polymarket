import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

HOOKS = [
    ("pre-commit", "mise run pre-commit"),
    ("pre-push", "mise run check"),
]


@pytest.mark.parametrize(("name", "command"), HOOKS)
def test_hook_exists(name, command):
    assert (ROOT / ".githooks" / name).is_file()


@pytest.mark.parametrize(("name", "command"), HOOKS)
def test_hook_is_executable(name, command):
    path = ROOT / ".githooks" / name
    assert path.exists()
    assert os.access(path, os.X_OK)


@pytest.mark.parametrize(("name", "command"), HOOKS)
def test_hook_has_sh_shebang(name, command):
    text = (ROOT / ".githooks" / name).read_text()
    assert text.splitlines()[0] == "#!/bin/sh"


@pytest.mark.parametrize(("name", "command"), HOOKS)
def test_hook_runs_command(name, command):
    text = (ROOT / ".githooks" / name).read_text()
    assert command in text
