import logging

import pytest

from custom_components.polymarket.utils import (
    parse_float,
    parse_float_from_list,
    parse_str,
    parse_value,
)


@pytest.mark.parametrize(
    (
        "attr_type",
        "attr_name",
        "attr_value",
        "required",
        "expected_type",
        "expected_value",
        "expected_message",
    ),
    [
        (str, "value", "text", False, str, "text", None),
        (str, "value", "", False, str, "", None),
        (str, "not-present", "", False, str, "n/a", None),
        (
            str,
            "not-present",
            "",
            True,
            str,
            "n/a",
            "Attribute 'not-present' not found for 'n/a', returning default=n/a.",
        ),
        (float, "value", "3.14", False, float, 3.14, None),
        (
            float,
            "value",
            "text",
            False,
            float,
            0.0,
            "Failed to convert attribute 'value', returning default=0.0.",
        ),
        (float, "not-present", "", False, float, 0.0, None),
        (
            float,
            "not-present",
            "",
            True,
            float,
            0.0,
            "Attribute 'not-present' not found for 'n/a', returning default=0.0.",
        ),
        (list, "value", "[3.14]", False, float, 3.14, None),
        (list, "value", "[3.14,2.28]", False, float, 3.14, None),
        (
            list,
            "value",
            "3.14]",
            False,
            float,
            0.0,
            "List attribute 'value' exceptioned: Extra data: line 1 column 5 (char 4)!",
        ),
        (
            list,
            "value",
            "",
            False,
            float,
            0.0,
            "List attribute 'value' exceptioned: Expecting value: line 1 column 1 (char 0)!",
        ),
        (
            list,
            "value",
            "[]",
            False,
            float,
            0.0,
            "List attribute 'value' has no valid number of items in '[]'!",
        ),
        (list, "value", "3.14", False, float, 0.0, "Attribute 'value' is not a collection '3.14'!"),
        (list, "not-present", "", False, float, 0.0, None),
        (
            list,
            "not-present",
            "",
            True,
            float,
            0.0,
            "List attribute 'not-present' not found for 'n/a'!",
        ),
    ],
)
def test_parse(
    attr_type,
    attr_name: str,
    attr_value: str,
    required: False,
    expected_type,
    expected_value: float,
    expected_message: str,
    caplog,
) -> None:
    result = _run_parse(attr_type, attr_name, attr_value, required)

    assert isinstance(result, expected_type)
    assert result == expected_value

    any_logging = expected_message is not None
    assert len(caplog.records) == (1 if any_logging else 0)

    if any_logging:
        record = caplog.records[0]
        assert record.message == expected_message


def _run_parse(attr_type, attr_name: str, attr_value: str, required: bool) -> float | str:
    holder = {"value": attr_value}

    if attr_type is str:
        return parse_str(holder, attr_name, required=required)

    if attr_type is float:
        return parse_float(holder, attr_name, required=required)

    if attr_type is list:
        return parse_float_from_list(holder, attr_name, required=required)

    pytest.fail(f"unsupported attr_type {attr_type}")


def test_wrappers_default_not_required_log_nothing(caplog) -> None:
    with caplog.at_level(logging.DEBUG):
        assert parse_str({}, "x") == "n/a"
        assert parse_float({}, "x") == 0.0
        assert parse_float_from_list({}, "x") == 0.0
        assert parse_value({}, "x") is None
    assert caplog.records == []


def test_parse_value_required_default_root(caplog) -> None:
    assert parse_value({}, "x", required=True) is None
    assert [r.message for r in caplog.records] == [
        "Attribute 'x' not found for 'not-provided', returning default=None."
    ]


def test_wrappers_custom_root(caplog) -> None:
    parse_str({}, "x", root="r", required=True)
    parse_float({}, "y", root="r", required=True)
    parse_float_from_list({}, "z", root="r", required=True)
    assert [r.message for r in caplog.records] == [
        "Attribute 'x' not found for 'r', returning default=n/a.",
        "Attribute 'y' not found for 'r', returning default=0.0.",
        "List attribute 'z' not found for 'r'!",
    ]


def test_parse_str_converts_to_str() -> None:
    assert parse_str({"x": 5}, "x") == "5"
    assert parse_value({"x": 5}, "x") == "5"
