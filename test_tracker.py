import pytest

from tracker import build_results


def row(industry: str, year: str, value: int) -> dict:
    """Make one fake BPS row, the same shape get_table() gives back."""
    return {"industry": industry, "year": year, "period": "August", "value": value}


ROWS = [
    row("Agriculture, Forestry, and Fishing", "2024", 40757151),
    row("Agriculture, Forestry, and Fishing", "2025", 41247117),
    row("Manufacturing", "2024", 20010758),
    row("Manufacturing", "2025", 20308685),
    row("Other Service Activities", "2025", 6529421),
    row("Human Health Services and Social Work Activities", "2025", 2458567),
]


def test_good_item_gets_latest_value_and_change():
    [result] = build_results(ROWS, [{"name": "Manufacturing"}])
    assert result["error"] is None
    assert result["value"] == 20308685
    assert result["change"] == 20308685 - 20010758
    assert result["when"] == "August 2025"


def test_bad_item_gets_error_but_others_still_work():
    items = [
        {"name": "Agriculture"},
        {"name": "Manufactring"},
        {"name": "Manufacturing"},
    ]
    results = build_results(ROWS, items)
    assert len(results) == 3
    assert results[0]["error"] is None
    assert "'Manufactring' isn't in the BPS data" in results[1]["error"]
    assert results[2]["error"] is None


def test_name_that_matches_two_industries():
    [result] = build_results(ROWS, [{"name": "Service"}])
    assert "fits 2 industries" in result["error"]


def test_alert_when_above_threshold():
    items = [
        {"name": "Agriculture", "alert_above": 41000000},
        {"name": "Manufacturing", "alert_above": 30000000},
    ]
    results = build_results(ROWS, items)
    assert results[0]["alert"] is True
    assert results[1]["alert"] is False


def test_no_change_when_last_year_is_missing():
    [result] = build_results(ROWS, [{"name": "Other Service"}])
    assert result["change"] is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
