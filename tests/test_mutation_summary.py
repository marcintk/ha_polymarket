from scripts.mutation.summary import parse_results, render, score

RESULTS = """\
    custom_components.polymarket.utils.x_parse_str__mutmut_1: killed
    custom_components.polymarket.utils.x_parse_str__mutmut_2: survived
    custom_components.polymarket.utils.x_parse_str__mutmut_3: timeout
    custom_components.polymarket.utils.x_parse_str__mutmut_4: suspicious
    custom_components.polymarket.utils.x_parse_str__mutmut_5: skipped
    custom_components.polymarket.utils.x_parse_str__mutmut_6: no tests
    custom_components.polymarket.utils.x_parse_str__mutmut_7: not checked
    custom_components.polymarket.api.xǁClientǁfetch__mutmut_1: killed
"""


def test_parse_results_counts_each_status():
    counts = parse_results(RESULTS)
    assert counts["killed"] == 2
    assert counts["survived"] == 1
    assert counts["timeout"] == 1
    assert counts["suspicious"] == 1
    assert counts["skipped"] == 1
    assert counts["no tests"] == 1
    assert counts["not checked"] == 1


def test_parse_results_ignores_blank_and_unrelated_lines():
    text = "\n\nnoise\n    a.b.x_f__mutmut_1: killed\n\n"
    assert parse_results(text)["killed"] == 1
    assert parse_results(text).get("survived", 0) == 0


def test_parse_results_empty_text():
    counts = parse_results("")
    assert sum(counts.values()) == 0


def test_score_counts_timeout_as_detected():
    assert score({"killed": 3, "timeout": 1, "survived": 1, "suspicious": 0, "no tests": 0}) == 80.0


def test_score_penalises_suspicious_and_no_tests():
    counts = {"killed": 1, "timeout": 1, "survived": 1, "suspicious": 1, "no tests": 1}
    assert score(counts) == 40.0


def test_score_ignores_skipped_and_not_checked():
    counts = {"killed": 1, "survived": 1, "skipped": 10, "not checked": 10}
    assert score(counts) == 50.0


def test_score_is_none_when_nothing_valid():
    assert score({"skipped": 2, "not checked": 3}) is None
    assert score({}) is None


def test_render_exact_table():
    counts_by_file = {
        "custom_components/polymarket/utils.py": {
            "killed": 3,
            "timeout": 1,
            "survived": 1,
            "no tests": 0,
        },
        "custom_components/polymarket/api.py": {"killed": 1, "survived": 1, "no tests": 1},
    }
    expected = "\n".join(
        [
            "## Mutation testing",
            "",
            "| File | Score % | Killed | Timeout | Survived | No tests |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            "| **All files** | 62.50 | 4 | 1 | 2 | 1 |",
            "| custom_components/polymarket/api.py | 33.33 | 1 | 0 | 1 | 1 |",
            "| custom_components/polymarket/utils.py | 80.00 | 3 | 1 | 1 | 0 |",
        ]
    )
    assert render(counts_by_file).rstrip("\n") == expected


def test_render_shows_na_when_no_valid_mutants():
    expected = "\n".join(
        [
            "## Mutation testing",
            "",
            "| File | Score % | Killed | Timeout | Survived | No tests |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            "| **All files** | n/a | 0 | 0 | 0 | 0 |",
            "| a.py | n/a | 0 | 0 | 0 | 0 |",
        ]
    )
    assert render({"a.py": {"skipped": 4}}).rstrip("\n") == expected
