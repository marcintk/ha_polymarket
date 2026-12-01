import contextlib
import json
import os
import subprocess
import sys

LABEL = "mutation-testing"
REQUIRED_ENV = (
    "GITHUB_SERVER_URL",
    "GITHUB_REPOSITORY",
    "GITHUB_RUN_ID",
    "GITHUB_REPOSITORY_OWNER",
)


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout.strip()


def ensure_label():
    with contextlib.suppress(subprocess.CalledProcessError):
        gh(
            "label",
            "create",
            LABEL,
            "--color",
            "BFD4F2",
            "--description",
            "Weekly mutmut run failed",
        )


def main(env=os.environ):
    if any(not env.get(name) for name in REQUIRED_ENV):
        print(
            "Needs the GitHub Actions environment (" + ", ".join(REQUIRED_ENV) + ") and GH_TOKEN.",
            file=sys.stderr,
        )
        return 1

    run_url = (
        f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"
    )
    ensure_label()

    open_issues = json.loads(
        gh("issue", "list", "--label", LABEL, "--state", "open", "--json", "number")
    )

    if open_issues:
        number = open_issues[0]["number"]
        gh("issue", "comment", str(number), "--body", f"Failed again: {run_url}")
        print(f"Commented on issue #{number}")
    else:
        url = gh(
            "issue",
            "create",
            "--title",
            "Weekly mutation run failed",
            "--label",
            LABEL,
            "--assignee",
            env["GITHUB_REPOSITORY_OWNER"],
            "--body",
            f"The weekly mutmut run failed: {run_url}. The mutants folder is attached to that run "
            "for 14 days.",
        )
        print(f"Opened {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
