import re

from tests import ROOT


def _readme() -> str:
    return (ROOT / "README.md").read_text(encoding="utf-8").lower()


def _installation_section() -> str:
    match = re.search(r"^## installation\n(.*?)(?=^## )", _readme(), re.S | re.M)
    assert match
    return match.group(1)


def test_readme_documents_install_via_hacs_custom_repository():
    text = _readme()
    for phrase in ("custom repositor", "restart"):
        assert phrase in text
    installation = _installation_section()
    assert "sensor:" in installation
    assert re.search(r"restart[^\n]*(sensor|yaml)|(sensor|yaml)[^\n]*restart", installation)


def test_readme_says_release_is_a_draft_to_publish():
    text = _readme()
    assert "draft" in text
    assert "publish" in text


EXAMPLE_URL = "https://raw.githubusercontent.com/marcintk/ha_polymarket/main/docs/example.png"


def test_example_picture_lives_in_docs():
    assert (ROOT / "docs" / "example.png").is_file()
    assert not (ROOT / "example.png").exists()


def test_readme_references_example_picture_by_absolute_raw_url():
    assert EXAMPLE_URL in _readme()


def test_readme_shows_example_picture_at_the_top():
    text = _readme()
    position = text.find(EXAMPLE_URL)
    assert position != -1
    assert position < text.index("## summary")
    assert position < text.index("hacs_badge")


def test_readme_has_no_relative_example_reference():
    assert "(example.png)" not in _readme()
