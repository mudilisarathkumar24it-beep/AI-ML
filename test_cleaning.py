"""Unit tests for data_helpers.cleaning."""

from __future__ import annotations

import math

import pytest

from data_helpers.cleaning import (
    deduplicate,
    normalize_whitespace,
    remove_missing,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  hello   world  ", "hello world"),
        ("line1\n\tline2\r\n  line3", "line1 line2 line3"),
        ("   \t\n  ", ""),
        ("", ""),
        ("already clean", "already clean"),
    ],
)
def test_normalize_whitespace_cases(raw: str, expected: str) -> None:
    """Collapse internal whitespace runs and trim edges."""
    assert normalize_whitespace(raw) == expected


def test_normalize_whitespace_rejects_non_string() -> None:
    """Raise TypeError when input is not a string."""
    with pytest.raises(TypeError, match="Expected str"):
        normalize_whitespace(123)  # type: ignore[arg-type]


def test_remove_missing_default_markers() -> None:
    """Remove None and NaN floats while preserving order and valid falsy."""
    values = [0, "", False, None, 1, float("nan"), "ok", math.nan]
    assert remove_missing(values) == [0, "", False, 1, "ok"]


def test_remove_missing_with_extra_sentinels() -> None:
    """Remove custom sentinel values without confusing bool and int."""
    values = [0, False, 1, True, "N/A", "", "value"]
    result = remove_missing(values, extra_missing=(0, "N/A", ""))
    assert result == [False, 1, True, "value"]


def test_remove_missing_empty_iterable() -> None:
    """Return an empty list for empty input."""
    assert remove_missing([]) == []


def test_deduplicate_preserves_first_seen_order() -> None:
    """Keep first occurrence of each hashable item."""
    assert deduplicate(["b", "a", "b", "c", "a", "d"]) == ["b", "a", "c", "d"]


def test_deduplicate_empty_and_generator() -> None:
    """Support empty inputs and single-pass iterators."""
    assert deduplicate([]) == []
    assert deduplicate(x for x in [3, 1, 3, 2, 1]) == [3, 1, 2]


def test_deduplicate_rejects_unhashable_items() -> None:
    """Raise TypeError when encountering unhashable values."""
    with pytest.raises(TypeError):
        deduplicate([{"a": 1}, {"a": 1}])  # type: ignore[arg-type]
