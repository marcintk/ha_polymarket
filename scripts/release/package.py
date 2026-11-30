import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
INTEGRATION = REPO_ROOT / "custom_components" / "polymarket"
FIXED_TIMESTAMP = (2020, 1, 1, 0, 0, 0)


def build_zip(source, destination):
    source = Path(source)
    target = Path(destination) / "polymarket.zip"
    files = sorted(
        path
        for path in source.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    )
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(path.relative_to(source).as_posix(), FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return target


def main():
    destination = REPO_ROOT / "dist"
    destination.mkdir(exist_ok=True)
    print(build_zip(INTEGRATION, destination))
    return 0


if __name__ == "__main__":
    sys.exit(main())
