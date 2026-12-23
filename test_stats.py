"""Unit tests for data_helpers.stats."""

from __future__ import annotations

import math

import pytest

from data_helpers.stats import min_max_scale, safe_divide, summarize_numeric


def test_summarize_numeric_happy_path() -> None:
    """Compute accurate descriptive stats for a typical numeric sequence."""
    summary = summarize_numeric([2, 4, 4, 4, 5, 5, 7, 9])
    assert summary["count"] == 8.0
    assert summary["min"] == 2.0
    assert summary["max"] == 9.0
    assert summary["mean"] == pytest.approx(5.0)
    assert summary["median"] == pytest.approx(4.5)
    assert summary["stdev"] == pytest.approx(2.0)


def test_summarize_numeric_single_element() -> None:
    """Return zero population standard deviation for a single element."""
    summary = summarize_numeric([42])
    assert summary == {
        "count": 1.0,
        "min": 42.0,
        "max": 42.0,
        "mean": 42.0,
        "median": 42.0,
        "stdev": 0.0,
    }


@pytest.mark.parametrize("bad_values", [[], [1.0, math.nan], [1.0, math.inf]])
def test_summarize_numeric_rejects_invalid_values(
    bad_values: list[float],
) -> None:
    """Raise ValueError on empty input or non-finite values."""
    with pytest.raises(ValueError):
        summarize_numeric(bad_values)


@pytest.mark.parametrize("bad_item", [True, "5", None])
def test_summarize_numeric_rejects_non_numeric(bad_item: object) -> None:
    """Raise TypeError for booleans and non-numeric items."""
    with pytest.raises(TypeError):
        summarize_numeric([1, bad_item])  # type: ignore[list-item]


def test_min_max_scale_default_and_custom_range() -> None:
    """Scale values accurately to default [0, 1] and custom ranges."""
    assert min_max_scale([10, 20, 30]) == pytest.approx([0.0, 0.5, 1.0])
    assert min_max_scale([10, 20, 30], feature_range=(-1.0, 1.0)) == (
        pytest.approx([-1.0, 0.0, 1.0])
    )


def test_min_max_scale_invalid_inputs() -> None:
    """Raise appropriate errors for constant data or bad range bounds."""
    with pytest.raises(ValueError, match="equal"):
        min_max_scale([5, 5, 5])
    with pytest.raises(ValueError, match="low < high"):
        min_max_scale([1, 2, 3], feature_range=(2.0, 2.0))
    with pytest.raises(ValueError, match="low < high"):
        min_max_scale([1, 2, 3], feature_range=(5.0, 1.0))
    with pytest.raises(TypeError, match="bounds"):
        min_max_scale(
            [1, 2],
            feature_range=(False, True),  # type: ignore[arg-type]
        )


def test_safe_divide_happy_path_and_default() -> None:
    """Return float quotient or provided default on zero denominator."""
    assert safe_divide(9, 2) == pytest.approx(4.5)
    assert safe_divide(10, 0, default=0.0) == 0.0
    assert safe_divide(10, 0, default=-1.0) == -1.0


def test_safe_divide_raises_on_zero_and_bad_types() -> None:
    """Raise ZeroDivisionError without default and TypeError for bad types."""
    with pytest.raises(ZeroDivisionError):
        safe_divide(5, 0)
    with pytest.raises(TypeError, match="numerator"):
        safe_divide("5", 2)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="denominator"):
        safe_divide(5, False)  # type: ignore[arg-type]
