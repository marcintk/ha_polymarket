import struct

import pytest

from tests import ROOT

BRAND_DIR = ROOT / "custom_components" / "polymarket" / "brand"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IHDR_CHUNK_TYPE = b"IHDR"


@pytest.mark.parametrize(
    ("filename", "expected_size"),
    [("icon.png", 256), ("icon@2x.png", 512)],
)
def test_brand_icon_is_png_with_expected_dimensions(filename, expected_size):
    header = (BRAND_DIR / filename).read_bytes()[:24]

    width, height = struct.unpack(">II", header[16:24])

    assert header[:8] == PNG_SIGNATURE
    assert header[12:16] == IHDR_CHUNK_TYPE
    assert (width, height) == (expected_size, expected_size)
