import json

import yaml

from scripts.release.package import build_zip
from tests import ROOT

HACS_PATH = ROOT / "hacs.json"
MANIFEST_PATH = ROOT / "custom_components" / "polymarket" / "manifest.json"
PUBLISH_WORKFLOW = ROOT / ".github" / "workflows" / "integration-publish-release.yml"


def _load_hacs():
    return json.loads(HACS_PATH.read_text(encoding="utf-8"))


def test_hacs_minimum_homeassistant_version_is_pinned():
    assert _load_hacs().get("homeassistant") == "2026.3.0"


def test_manifest_version_is_pinned():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    assert manifest["version"] == "1.1.0"


def test_hacs_filename_is_uploaded_by_release_step():
    filename = _load_hacs().get("filename")
    workflow = yaml.safe_load(PUBLISH_WORKFLOW.read_text(encoding="utf-8"))

    release_files = []
    for job in workflow["jobs"].values():
        for step in job.get("steps", []):
            if str(step.get("uses", "")).startswith("softprops/action-gh-release"):
                release_files.extend(step["with"]["files"].split())

    assert filename is not None
    assert f"dist/{filename}" in release_files


def test_hacs_filename_matches_built_zip_name(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "dummy.txt").write_text("x", encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()

    assert _load_hacs().get("filename") == build_zip(src, out).name
