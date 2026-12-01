import os

import pytest

from tests import ROOT

HOOKS = ["pre-commit", "pre-push"]


@pytest.mark.parametrize("name", HOOKS)
def test_hook_is_executable(name):
    assert os.access(ROOT / ".githooks" / name, os.X_OK)
