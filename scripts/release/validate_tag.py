import json
import re
import subprocess
import sys
from pathlib import Path

RELEASE_TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
PRE_RELEASE_TAG = re.compile(r"v\d+\.\d+\.\d+-")
MANIFEST = (
    Path(__file__).resolve().parents[2] / "custom_components" / "polymarket" / "manifest.json"
)


def parse_release_tag(tag):
    match = RELEASE_TAG.fullmatch(tag)
    if match is None:
        return None
    return tuple(int(part) for part in match.groups())


def is_pre_release(tag):
    return PRE_RELEASE_TAG.match(tag) is not None


def list_tags():
    result = subprocess.run(["git", "tag"], capture_output=True, text=True, check=True)
    return result.stdout.split()


def read_manifest_version():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]


def validate(tag, existing_tags, manifest_version):
    pre_release = is_pre_release(tag)
    version = parse_release_tag(tag)
    if version is None and not pre_release:
        return f'"{tag}" is not a vX.Y.Z tag'
    if tag != f"v{manifest_version}":
        return f"{tag} does not match manifest version {manifest_version}"
    if pre_release:
        return None
    previous = [
        (parsed, existing)
        for existing in existing_tags
        if existing != tag and (parsed := parse_release_tag(existing)) is not None
    ]
    if previous:
        latest_version, latest_tag = max(previous)
        if version <= latest_version:
            return f"{tag} is not greater than previous release {latest_tag}"
    return None


def main(argv):
    tag = argv[1] if len(argv) > 1 else ""
    error = validate(tag, list_tags(), read_manifest_version())
    if error is not None:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Tag {tag} is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
