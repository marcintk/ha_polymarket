import json
import subprocess

import pytest

from scripts.mutation import report_failure

ENV = {
    "GITHUB_SERVER_URL": "https://github.com",
    "GITHUB_REPOSITORY": "owner/repo",
    "GITHUB_RUN_ID": "42",
    "GITHUB_REPOSITORY_OWNER": "owner",
}
RUN_URL = "https://github.com/owner/repo/actions/runs/42"


@pytest.fixture
def gh_calls(monkeypatch):
    calls = []
    state = {"open": [], "label_exists": False}

    def fake_gh(*args):
        calls.append(args)
        if args[:2] == ("label", "create") and state["label_exists"]:
            raise subprocess.CalledProcessError(1, "gh")
        if args[:2] == ("issue", "list"):
            return json.dumps(state["open"])
        if args[:2] == ("issue", "create"):
            return "https://github.com/owner/repo/issues/7"
        return ""

    monkeypatch.setattr(report_failure, "gh", fake_gh)
    return calls, state


def test_missing_environment_fails(capsys):
    assert report_failure.main({}) == 1
    assert "GH_TOKEN" in capsys.readouterr().err


def test_opens_an_issue_when_none_is_open(gh_calls, capsys):
    calls, _ = gh_calls

    assert report_failure.main(ENV) == 0

    create = next(call for call in calls if call[:2] == ("issue", "create"))
    assert create[create.index("--label") + 1] == "mutation-testing"
    assert create[create.index("--assignee") + 1] == "owner"
    assert RUN_URL in create[create.index("--body") + 1]
    assert "Opened https://github.com/owner/repo/issues/7" in capsys.readouterr().out


def test_comments_on_the_open_issue(gh_calls, capsys):
    calls, state = gh_calls
    state["open"] = [{"number": 7}]

    assert report_failure.main(ENV) == 0

    assert ("issue", "comment", "7", "--body", f"Failed again: {RUN_URL}") in calls
    assert not any(call[:2] == ("issue", "create") for call in calls)
    assert "Commented on issue #7" in capsys.readouterr().out


def test_an_existing_label_is_not_an_error(gh_calls):
    _, state = gh_calls
    state["label_exists"] = True

    assert report_failure.main(ENV) == 0


def test_gh_runs_the_cli_and_returns_trimmed_output(monkeypatch):
    seen = {}

    def fake_run(command, **kwargs):
        seen["command"] = command
        seen["kwargs"] = kwargs
        return subprocess.CompletedProcess(command, 0, stdout="  out\n", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert report_failure.gh("issue", "list") == "out"
    assert seen["command"] == ["gh", "issue", "list"]
    assert seen["kwargs"]["check"] is True
