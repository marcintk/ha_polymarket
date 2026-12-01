from tests import ROOT


def test_test_requirements_live_under_tests():
    assert (ROOT / "tests" / "requirements.txt").is_file()
    assert not (ROOT / "requirements_test_all.txt").exists()


def test_mise_config_references_the_tests_requirements_file():
    text = (ROOT / "mise.toml").read_text()
    assert "tests/requirements.txt" in text
    assert "requirements_test_all.txt" not in text
