import json
import subprocess

import pytest

from scripts.release import validate_tag
from scripts.release.validate_tag import (
    is_pre_release,
    list_tags,
    main,
    parse_release_tag,
    read_manifest_version,
    validate,
)


@pytest.mark.parametrize(
    ("tag", "expected"),
    [
        ("v1.2.3", (1, 2, 3)),
        ("v0.0.1", (0, 0, 1)),
        ("v10.20.30", (10, 20, 30)),
        ("1.2.3", None),
        ("v1.2", None),
        ("v1.2.3.4", None),
        ("v1.2.3-rc.1", None),
        ("v1.2.x", None),
        ("v1.2.3 ", None),
        ("", None),
    ],
)
def test_parse_release_tag(tag, expected):
    assert parse_release_tag(tag) == expected


@pytest.mark.parametrize(
    ("tag", "expected"),
    [
        ("v1.2.3-rc.1", True),
        ("v1.2.3-beta", True),
        ("v1.2.3", False),
        ("v1.2", False),
        ("1.2.3-rc.1", False),
    ],
)
def test_is_pre_release(tag, expected):
    assert is_pre_release(tag) is expected


def test_first_release_is_valid():
    assert validate("v0.0.1", [], "0.0.1") is None


def test_greater_release_is_valid():
    assert validate("v0.1.0", ["v0.0.1", "v0.0.9"], "0.1.0") is None


def test_ordering_is_numeric_not_lexical():
    assert validate("v1.10.0", ["v1.9.0", "v1.2.0"], "1.10.0") is None


def test_tag_itself_in_existing_tags_is_ignored():
    assert validate("v0.2.0", ["v0.1.0", "v0.2.0"], "0.2.0") is None


def test_non_release_tags_are_ignored_for_ordering():
    assert validate("v0.2.0", ["v0.1.0", "v9.9.9-rc.1", "latest"], "0.2.0") is None


def test_lower_than_previous_release_is_rejected():
    error = validate("v0.1.0", ["v0.2.0"], "0.1.0")
    assert error is not None
    assert "v0.2.0" in error


def test_malformed_release_tag_is_rejected():
    error = validate("v1.2", [], "1.2")
    assert error is not None
    assert "v1.2" in error


def test_manifest_mismatch_is_rejected():
    error = validate("v0.2.0", ["v0.1.0"], "0.1.0")
    assert error is not None
    assert "0.1.0" in error


def test_pre_release_skips_ordering_check():
    assert validate("v0.1.0-rc.1", ["v0.5.0"], "0.1.0-rc.1") is None


def test_pre_release_must_match_manifest():
    error = validate("v0.1.0-rc.1", [], "0.1.0")
    assert error is not None
    assert "0.1.0" in error


def test_main_returns_zero_for_valid_tag(monkeypatch, capsys):
    monkeypatch.setattr(validate_tag, "list_tags", lambda: ["v0.0.1"])
    monkeypatch.setattr(validate_tag, "read_manifest_version", lambda: "0.0.2")
    assert main(["validate_tag", "v0.0.2"]) == 0
    assert capsys.readouterr().err == ""


def test_main_returns_one_and_reports_error(monkeypatch, capsys):
    monkeypatch.setattr(validate_tag, "list_tags", lambda: ["v0.0.1"])
    monkeypatch.setattr(validate_tag, "read_manifest_version", lambda: "0.0.1")
    assert main(["validate_tag", "v0.0.2"]) == 1
    captured = capsys.readouterr()
    assert "0.0.1" in captured.out + captured.err


def test_read_manifest_version_reads_the_version_key(tmp_path, monkeypatch):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"domain": "x", "version": "4.5.6"}), encoding="utf-8")
    monkeypatch.setattr(validate_tag, "MANIFEST", manifest)
    assert read_manifest_version() == "4.5.6"


def test_list_tags_lists_the_tags_of_the_current_repository(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    identity = [
        "-c",
        "user.name=test",
        "-c",
        "user.email=test@example.com",
        "-c",
        "commit.gpgsign=false",
        "-c",
        "tag.gpgSign=false",
    ]
    subprocess.run(["git", "init", "-q"], check=True)
    subprocess.run(["git", *identity, "commit", "-q", "--allow-empty", "-m", "init"], check=True)
    subprocess.run(["git", *identity, "tag", "v0.0.1"], check=True)
    subprocess.run(["git", *identity, "tag", "v0.0.2"], check=True)
    assert list_tags() == ["v0.0.1", "v0.0.2"]
