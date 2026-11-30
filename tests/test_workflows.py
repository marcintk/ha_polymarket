import re
from pathlib import Path

import pytest
import yaml

WORKFLOWS_DIR = Path(__file__).parent.parent / ".github" / "workflows"
WORKFLOW_FILES = sorted(WORKFLOWS_DIR.glob("*.yml"))
PINNED_USES = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")


def load(path):
    return yaml.safe_load(path.read_text())


def triggers(data):
    on = data["on"] if "on" in data else data.get(True)
    if isinstance(on, str):
        return {on: None}
    if isinstance(on, list):
        return {name: None for name in on}
    return on or {}


def steps(data):
    return [step for job in data["jobs"].values() for step in job.get("steps", [])]


def uses_of(data):
    return [step["uses"] for step in steps(data) if "uses" in step]


def ids(paths):
    return [p.name for p in paths]


def test_workflow_files_exist():
    names = ids(WORKFLOW_FILES)
    assert "integration-build-and-test.yml" in names
    assert "hacs-validation.yml" in names
    assert "hassfest-validation.yml" in names


@pytest.mark.parametrize("path", WORKFLOW_FILES, ids=ids(WORKFLOW_FILES))
def test_every_remote_action_is_pinned_to_full_sha(path):
    remote = [u for u in uses_of(load(path)) if not u.startswith("./")]
    unpinned = [u for u in remote if not PINNED_USES.match(u)]
    assert unpinned == []


@pytest.mark.parametrize("path", WORKFLOW_FILES, ids=ids(WORKFLOW_FILES))
def test_workflow_declares_top_level_permissions(path):
    assert "permissions" in load(path)


def test_tests_workflow_runs_mise_ci():
    data = load(WORKFLOWS_DIR / "integration-build-and-test.yml")
    assert any(u.startswith("jdx/mise-action@") for u in uses_of(data))
    assert any(step.get("run") == "mise run ci" for step in steps(data))


def test_tests_workflow_does_not_hardcode_python_313():
    data = load(WORKFLOWS_DIR / "integration-build-and-test.yml")
    versions = [
        str(step["with"]["python-version"])
        for step in steps(data)
        if "python-version" in (step.get("with") or {})
    ]
    assert "3.13" not in versions


def test_tests_workflow_triggers_on_push_to_main_and_pull_request():
    on = triggers(load(WORKFLOWS_DIR / "integration-build-and-test.yml"))
    assert "pull_request" in on
    assert "main" in (on.get("push") or {}).get("branches", [])


VALIDATION_WORKFLOWS = ["hacs-validation.yml", "hassfest-validation.yml"]


def test_hassfest_workflow_runs_hassfest():
    data = load(WORKFLOWS_DIR / "hassfest-validation.yml")
    assert any(u.startswith("home-assistant/actions/hassfest@") for u in uses_of(data))


def test_hacs_workflow_validates_the_integration_without_brands():
    data = load(WORKFLOWS_DIR / "hacs-validation.yml")
    hacs = [step for step in steps(data) if step.get("uses", "").startswith("hacs/action@")]
    assert hacs
    assert all(s.get("with", {}).get("category") == "integration" for s in hacs)
    assert all(s["with"].get("ignore") == "brands" for s in hacs)


@pytest.mark.parametrize("name", VALIDATION_WORKFLOWS)
def test_validation_workflow_triggers_on_main_pull_request_schedule_and_dispatch(name):
    on = triggers(load(WORKFLOWS_DIR / name))
    assert on["push"]["branches"] == ["main"]
    assert "pull_request" in on
    assert "schedule" in on
    assert "workflow_dispatch" in on


NEW_WORKFLOWS = [
    "mutation-testing.yml",
    "codeql-analysis.yml",
    "ossf-scorecard-analysis.yml",
]


def uses_prefixed(data, prefix):
    return [s for s in steps(data) if s.get("uses", "").startswith(prefix)]


@pytest.mark.parametrize("name", NEW_WORKFLOWS)
def test_security_and_mutation_workflows_exist(name):
    assert (WORKFLOWS_DIR / name).is_file()


def test_mutation_workflow_runs_weekly_on_sunday_and_dispatch():
    on = triggers(load(WORKFLOWS_DIR / "mutation-testing.yml"))
    crons = [entry["cron"] for entry in on["schedule"]]
    assert crons
    assert all(c.split()[4] == "0" for c in crons)
    assert "workflow_dispatch" in on


def test_mutation_workflow_runs_mise_mutate():
    data = load(WORKFLOWS_DIR / "mutation-testing.yml")
    assert any(step.get("run") == "mise run mutate" for step in steps(data))


def test_mutation_workflow_writes_step_summary():
    data = load(WORKFLOWS_DIR / "mutation-testing.yml")
    assert any(
        "mutate-summary" in step.get("run", "") and "GITHUB_STEP_SUMMARY" in step.get("run", "")
        for step in steps(data)
    )


def test_mutation_workflow_uploads_report_artifact():
    data = load(WORKFLOWS_DIR / "mutation-testing.yml")
    assert uses_prefixed(data, "actions/upload-artifact@")


def test_mutation_workflow_opens_issue_on_failure():
    data = load(WORKFLOWS_DIR / "mutation-testing.yml")
    assert any(
        "failure()" in str(step.get("if", ""))
        and step.get("run") == "mise run mutate-report-failure"
        for step in steps(data)
    )


def test_codeql_workflow_initializes_python_and_analyzes():
    data = load(WORKFLOWS_DIR / "codeql-analysis.yml")
    init = uses_prefixed(data, "github/codeql-action/init@")
    assert init
    assert any(s.get("with", {}).get("languages") == "python" for s in init)
    assert uses_prefixed(data, "github/codeql-action/analyze@")


def test_codeql_workflow_job_can_write_security_events():
    data = load(WORKFLOWS_DIR / "codeql-analysis.yml")
    assert any(
        (job.get("permissions") or {}).get("security-events") == "write"
        for job in data["jobs"].values()
    )


def test_scorecard_workflow_uses_scorecard_action():
    data = load(WORKFLOWS_DIR / "ossf-scorecard-analysis.yml")
    assert uses_prefixed(data, "ossf/scorecard-action@")


PUBLISH_PATH = WORKFLOWS_DIR / "integration-publish-release.yml"


def publish_steps():
    return steps(load(PUBLISH_PATH))


def step_index(predicate):
    for i, step in enumerate(publish_steps()):
        if predicate(step):
            return i
    return -1


def uses_step(prefix):
    return lambda s: s.get("uses", "").startswith(prefix)


def run_step(command):
    return lambda s: s.get("run", "").strip() == command


def test_publish_release_workflow_exists():
    assert PUBLISH_PATH.is_file()


def test_publish_release_triggers_on_version_and_prerelease_tag_push():
    on = triggers(load(PUBLISH_PATH))
    assert on["push"]["tags"] == ["v*.*.*", "v*.*.*-*"]


def test_publish_release_job_permissions():
    jobs = load(PUBLISH_PATH)["jobs"].values()
    assert any(
        (job.get("permissions") or {}).get("contents") == "write"
        and (job.get("permissions") or {}).get("id-token") == "write"
        and (job.get("permissions") or {}).get("attestations") == "write"
        for job in jobs
    )


def test_publish_release_steps_in_order():
    checkout = step_index(
        lambda s: (
            s.get("uses", "").startswith("actions/checkout@")
            and s.get("with", {}).get("fetch-depth") == 0
        )
    )
    order = [
        checkout,
        step_index(uses_step("jdx/mise-action@")),
        step_index(run_step("mise run release-validate-tag")),
        step_index(uses_step("./.github/actions/socket-firewall")),
        step_index(run_step("mise run release")),
        step_index(
            lambda s: (
                s.get("uses", "").startswith("actions/attest-build-provenance@")
                and s.get("with", {}).get("subject-path") == "dist/polymarket.zip"
            )
        ),
        step_index(uses_step("sigstore/cosign-installer@")),
        step_index(run_step("mise run release-sign")),
        step_index(run_step("mise run release-provenance")),
        step_index(uses_step("softprops/action-gh-release@")),
    ]
    assert -1 not in order
    assert order == sorted(order)
    assert len(set(order)) == len(order)


def test_publish_release_creates_draft_release_with_assets():
    release = [
        s for s in publish_steps() if s.get("uses", "").startswith("softprops/action-gh-release@")
    ]
    assert release
    with_ = release[0]["with"]
    assert with_["draft"] in (True, "true")
    files = str(with_["files"])
    for name in [
        "dist/polymarket.zip",
        "dist/polymarket.zip.sigstore.json",
        "dist/polymarket.zip.intoto.jsonl",
    ]:
        assert name in files


def test_required_status_check_job_names_match_ruleset():
    tests_jobs = load(WORKFLOWS_DIR / "integration-build-and-test.yml")["jobs"]
    codeql_jobs = load(WORKFLOWS_DIR / "codeql-analysis.yml")["jobs"]
    assert "build" in tests_jobs
    assert "analyze" in codeql_jobs
    assert "ci" not in tests_jobs


INSTALLING_WORKFLOWS = [
    "integration-build-and-test.yml",
    "mutation-testing.yml",
    "integration-publish-release.yml",
]
SOCKET_ACTION = WORKFLOWS_DIR.parent / "actions" / "socket-firewall" / "action.yml"
ROOT = WORKFLOWS_DIR.parent.parent


@pytest.mark.parametrize("name", INSTALLING_WORKFLOWS)
def test_dependencies_install_through_socket_firewall(name):
    data = load(WORKFLOWS_DIR / name)
    assert "./.github/actions/socket-firewall" in uses_of(data)
    assert not any(step.get("run") == "mise run install" for step in steps(data))


def test_socket_firewall_action_installs_requirements_through_sfw():
    action = load(SOCKET_ACTION)
    uses = [step["uses"] for step in action["runs"]["steps"] if "uses" in step]
    assert all(PINNED_USES.match(u) for u in uses)
    assert any(u.startswith("SocketDev/action@") for u in uses)
    script = "\n".join(step.get("run", "") for step in action["runs"]["steps"])
    assert "sfw pip install -r requirements_test_all.txt" in script
    assert ".venv/.installed" in script


def test_socket_policy_watches_the_requirements_file():
    policy = load(ROOT / "socket.yml")
    assert policy["triggerPaths"] == ["requirements_test_all.txt"]
    assert policy["issueRules"]["malware"] is True


def test_tests_workflow_appends_coverage_to_the_job_summary():
    data = load(WORKFLOWS_DIR / "integration-build-and-test.yml")
    assert any(
        "coverage-summary" in step.get("run", "")
        and "GITHUB_STEP_SUMMARY" in step.get("run", "")
        and "always()" in str(step.get("if", ""))
        for step in steps(data)
    )
