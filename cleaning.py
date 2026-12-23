"""Cleaning helpers for text and sequence data."""

from __future__ import annotations

from collections.abc import Iterable
import math
from typing import TypeVar

T = TypeVar("T")


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace and trim leading or trailing spaces.

    Args:
        text: Input string to normalize.

    Returns:
        A copy of ``text`` with internal whitespace runs replaced by a
        single space and outer whitespace removed.

    Raises:
        TypeError: If ``text`` is not a ``str``.

    Example:
        >>> normalize_whitespace("  hello\\t\\tworld\\n  ")
        'hello world'
    """
    if not isinstance(text, str):
        raise TypeError(f"Expected str, got {type(text).__name__}.")
    return " ".join(text.split())


def remove_missing(
    values: Iterable[T | None],
    *,
    extra_missing: Iterable[object] = (),
) -> list[T]:
    """Filter out ``None``, NaN floats, and optional sentinel values.

    Args:
        values: Iterable of items that may contain missing markers.
        extra_missing: Optional additional sentinel values to exclude
            (for example, ``""`` or ``"N/A"``).

    Returns:
        A new list containing all non-missing items in their original
        order.

    Example:
        >>> remove_missing([1, None, float("nan"), 2], extra_missing=(2,))
        [1]
    """
    sentinels = tuple(extra_missing)
    cleaned: list[T] = []
    for item in values:
        if item is None:
            continue
        if isinstance(item, float) and math.isnan(item):
            continue
        if _matches_sentinel(item, sentinels):
            continue
        cleaned.append(item)
    return cleaned


def _matches_sentinel(item: object, sentinels: tuple[object, ...]) -> bool:
    """Check whether ``item`` matches a sentinel without bool/int confusion."""
    for sentinel in sentinels:
        if isinstance(item, bool) != isinstance(sentinel, bool):
            continue
        if item == sentinel:
            return True
    return False


def deduplicate(items: Iterable[T]) -> list[T]:
    """Remove duplicate items while preserving first-seen order.

    Args:
        items: Iterable of hashable values.

    Returns:
        A list containing each unique value once, in order of first
        appearance.

    Raises:
        TypeError: If an element of ``items`` is unhashable.

    Example:
        >>> deduplicate(["b", "a", "b", "c", "a"])
        ['b', 'a', 'c']
    """
    seen: set[T] = set()
    unique: list[T] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique
