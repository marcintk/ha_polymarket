import zipfile
from pathlib import Path

from scripts.release import package
from scripts.release.package import build_zip, main
from tests import ROOT

INTEGRATION = ROOT / "custom_components" / "polymarket"


def make_source(root: Path) -> Path:
    source = root / "polymarket"
    (source / "sub").mkdir(parents=True)
    (source / "__pycache__").mkdir()
    (source / "sub" / "__pycache__").mkdir()
    (source / "manifest.json").write_text('{"domain": "x"}')
    (source / "__init__.py").write_text("")
    (source / "sensor.py").write_text("x = 1\n")
    (source / "sub" / "deep.py").write_text("y = 2\n")
    (source / "stray.pyc").write_bytes(b"\x00")
    (source / "__pycache__" / "sensor.cpython-314.pyc").write_bytes(b"\x00")
    (source / "sub" / "__pycache__" / "deep.cpython-314.pyc").write_bytes(b"\x00")
    return source


def names(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        return archive.namelist()


def test_build_zip_returns_polymarket_zip_in_destination(tmp_path):
    source = make_source(tmp_path)
    destination = tmp_path / "out"
    destination.mkdir()
    result = build_zip(source, destination)
    assert result == destination / "polymarket.zip"
    assert result.is_file()


def test_build_zip_puts_files_at_root_sorted_and_excludes_bytecode(tmp_path):
    source = make_source(tmp_path)
    destination = tmp_path / "out"
    destination.mkdir()
    result = build_zip(source, destination)
    assert names(result) == ["__init__.py", "manifest.json", "sensor.py", "sub/deep.py"]


def test_build_zip_preserves_content(tmp_path):
    source = make_source(tmp_path)
    destination = tmp_path / "out"
    destination.mkdir()
    result = build_zip(source, destination)
    with zipfile.ZipFile(result) as archive:
        assert archive.read("sensor.py") == b"x = 1\n"


def test_build_zip_is_deterministic(tmp_path):
    source = make_source(tmp_path)
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    one = build_zip(source, first)
    (source / "sensor.py").touch()
    two = build_zip(source, second)
    assert one.read_bytes() == two.read_bytes()


def test_build_zip_of_real_integration(tmp_path):
    result = build_zip(INTEGRATION, tmp_path)
    entries = names(result)
    assert "manifest.json" in entries
    assert "sensor.py" in entries
    assert not any("__pycache__" in entry or entry.endswith(".pyc") for entry in entries)
    assert not any(entry.startswith("custom_components") for entry in entries)


def test_main_builds_the_zip_into_dist(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(package, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(package, "INTEGRATION", make_source(tmp_path))
    assert main() == 0
    built = tmp_path / "dist" / "polymarket.zip"
    assert built.is_file()
    assert capsys.readouterr().out.strip() == str(built)


def test_real_release_zip_contains_brand_icons_at_root(tmp_path):
    result = build_zip(package.INTEGRATION, tmp_path)
    entries = names(result)
    assert "brand/icon.png" in entries
    assert "brand/icon@2x.png" in entries
    assert not any(entry.startswith("custom_components/") for entry in entries)
