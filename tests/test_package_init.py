import ast
from pathlib import Path

INIT_PATH = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "polymarket"
    / "__init__.py"
)


def test_package_init_contains_only_docstring():
    source = INIT_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)

    assert len(tree.body) == 1
    statement = tree.body[0]
    assert isinstance(statement, ast.Expr)
    assert isinstance(statement.value, ast.Constant)
    assert isinstance(statement.value.value, str)
    assert ast.get_docstring(tree)
    assert not [line for line in source.splitlines() if line.startswith("#")]
