"""Numeric summary and scaling helpers."""

from __future__ import annotations

from collections.abc import Sequence
import math
import statistics


def _validate_numeric_sequence(values: Sequence[float]) -> list[float]:
    """Validate and convert a non-empty sequence of finite real numbers."""
    if len(values) == 0:
        raise ValueError("Input sequence must not be empty.")

    numbers: list[float] = []
    for item in values:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(
                f"Expected int or float, got {type(item).__name__}."
            )
        value = float(item)
        if not math.isfinite(value):
            raise ValueError("Input values must be finite (no NaN or inf).")
        numbers.append(value)
    return numbers


def summarize_numeric(values: Sequence[float]) -> dict[str, float]:
    """Compute descriptive summary statistics for a numeric sequence.

    Uses population standard deviation (``statistics.pstdev``) so that
    single-element sequences return ``0.0`` cleanly.

    Args:
        values: Non-empty sequence of finite ``int`` or ``float`` values.

    Returns:
        A dictionary containing ``count``, ``min``, ``max``, ``mean``,
        ``median``, and ``stdev`` (population standard deviation).

    Raises:
        ValueError: If ``values`` is empty or contains NaN/infinity.
        TypeError: If any item is a ``bool`` or non-numeric type.

    Example:
        >>> summarize_numeric([2, 4, 4, 6])["mean"]
        4.0
    """
    numbers = _validate_numeric_sequence(values)
    return {
        "count": float(len(numbers)),
        "min": min(numbers),
        "max": max(numbers),
        "mean": statistics.fmean(numbers),
        "median": float(statistics.median(numbers)),
        "stdev": statistics.pstdev(numbers),
    }


def min_max_scale(
    values: Sequence[float],
    feature_range: tuple[float, float] = (0.0, 1.0),
) -> list[float]:
    """Scale numeric values linearly into ``feature_range``.

    Args:
        values: Non-empty sequence of finite numeric values with non-zero
            spread.
        feature_range: Target ``(min_bound, max_bound)`` tuple where
            ``min_bound < max_bound``.

    Returns:
        A list of floats rescaled to ``[min_bound, max_bound]``.

    Raises:
        ValueError: If ``values`` is empty, contains NaN/infinity, has
            identical values, or if ``feature_range`` bounds are invalid.
        TypeError: If any value or bound is a ``bool`` or non-numeric.

    Example:
        >>> min_max_scale([10, 20, 30])
        [0.0, 0.5, 1.0]
    """
    low, high = feature_range
    if (
        isinstance(low, bool)
        or isinstance(high, bool)
        or not isinstance(low, (int, float))
        or not isinstance(high, (int, float))
    ):
        raise TypeError("feature_range bounds must be int or float.")
    if not (math.isfinite(low) and math.isfinite(high)) or low >= high:
        raise ValueError(
            "feature_range must contain finite bounds with low < high."
        )

    numbers = _validate_numeric_sequence(values)
    min_val = min(numbers)
    max_val = max(numbers)
    span = max_val - min_val
    if span == 0.0:
        raise ValueError("Cannot scale values when all elements are equal.")

    target_span = float(high) - float(low)
    return [float(low) + ((x - min_val) / span) * target_span for x in numbers]


def safe_divide(
    numerator: float,
    denominator: float,
    default: float | None = None,
) -> float | None:
    """Divide ``numerator`` by ``denominator`` with optional zero fallback.

    Args:
        numerator: Dividend value (``int`` or ``float``, not ``bool``).
        denominator: Divisor value (``int`` or ``float``, not ``bool``).
        default: Value to return when ``denominator == 0``. If ``None``,
            a ``ZeroDivisionError`` is raised instead.

    Returns:
        The floating-point quotient, or ``default`` on division by zero.

    Raises:
        TypeError: If ``numerator`` or ``denominator`` is not numeric.
        ZeroDivisionError: If ``denominator == 0`` and ``default is None``.

    Example:
        >>> safe_divide(10, 0, default=0.0)
        0.0
    """
    for name, val in (("numerator", numerator), ("denominator", denominator)):
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise TypeError(
                f"{name} must be int or float, got {type(val).__name__}."
            )
    if denominator == 0:
        if default is None:
            raise ZeroDivisionError("Cannot divide by zero.")
        return default
    return float(numerator) / float(denominator)
