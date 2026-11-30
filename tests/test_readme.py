from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"


def test_readme_documents_hacs_installation():
    text = README.read_text(encoding="utf-8")

    has_badge = any(
        ("img.shields.io" in line and "hacs" in line.lower()) or "hacs.xyz" in line
        for line in text.splitlines()
    )
    assert has_badge, "README has no HACS badge (img.shields.io with HACS, or hacs.xyz link)"

    parts = text.split("\n## Installation", 1)
    if len(parts) == 1 and text.startswith("## Installation"):
        parts = ["", text[len("## Installation") :]]
    assert len(parts) == 2, "README has no '## Installation' section"
    section = parts[1].split("\n## ", 1)[0]
    lowered = section.lower()

    assert "hacs" in lowered, "Installation section does not mention HACS"
    assert "custom repositories" in lowered, (
        "Installation section does not mention 'Custom repositories'"
    )
    assert "https://github.com/marcintk/ha_polymarket" in section, (
        "Installation section does not include the repository URL"
    )
    assert "custom_components/polymarket" in section, (
        "Installation section does not mention manual fallback path custom_components/polymarket"
    )
