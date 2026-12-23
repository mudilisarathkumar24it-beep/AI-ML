"""Transformation and query helpers for record-like mappings."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from typing import Any, TypeVar

K = TypeVar("K")
V = TypeVar("V")
G = TypeVar("G")


def group_by(
    records: Iterable[Mapping[K, V]],
    key: Callable[[Mapping[K, V]], G],
) -> dict[G, list[Mapping[K, V]]]:
    """Group mapping records by a computed key while preserving order.

    Args:
        records: Iterable of record mappings.
        key: Callable extracting a hashable grouping key from each record.

    Returns:
        A dictionary mapping each group key to the list of matching
        records in original iteration order.

    Raises:
        TypeError: If ``key`` is not callable or returns an unhashable
            value.

    Example:
        >>> rows = [{"team": "A", "v": 1}, {"team": "B", "v": 2}]
        >>> list(group_by(rows, key=lambda r: r["team"]).keys())
        ['A', 'B']
    """
    if not callable(key):
        raise TypeError("key must be callable.")

    groups: dict[G, list[Mapping[K, V]]] = defaultdict(list)
    for record in records:
        groups[key(record)].append(record)
    return dict(groups)


def flatten_dict(
    data: Mapping[str, Any],
    *,
    separator: str = ".",
) -> dict[str, Any]:
    """Flatten a nested mapping into single-level delimited keys.

    Empty nested mappings are preserved with their accumulated key path
    mapped to ``{}``.

    Args:
        data: Root mapping to flatten.
        separator: Non-empty string inserted between nested key segments.

    Returns:
        A flat dictionary with joined string keys.

    Raises:
        TypeError: If ``data`` is not a ``Mapping`` or ``separator`` is
            not a ``str``.
        ValueError: If ``separator`` is empty.

    Example:
        >>> flatten_dict({"user": {"name": "Ada", "age": 36}})
        {'user.name': 'Ada', 'user.age': 36}
    """
    if not isinstance(data, Mapping):
        raise TypeError(f"Expected Mapping, got {type(data).__name__}.")
    if not isinstance(separator, str):
        raise TypeError(
            f"separator must be str, got {type(separator).__name__}."
        )
    if not separator:
        raise ValueError("separator must not be empty.")

    result: dict[str, Any] = {}

    def _recurse(node: Mapping[str, Any], prefix: str) -> None:
        for raw_key, value in node.items():
            full_key = f"{prefix}{separator}{raw_key}" if prefix else str(
                raw_key
            )
            if isinstance(value, Mapping) and len(value) > 0:
                _recurse(value, full_key)
            else:
                result[full_key] = value

    _recurse(data, "")
    return result


def filter_records(
    records: Iterable[Mapping[str, Any]],
    criteria: Mapping[str, Any],
) -> list[Mapping[str, Any]]:
    """Return records matching all exact key-value pairs in ``criteria``.

    Args:
        records: Iterable of record mappings to filter.
        criteria: Mapping of required field names and exact target values.
            An empty mapping returns all records as a list.

    Returns:
        A list of records containing every key in ``criteria`` with an
        equal value (preserving original order).

    Raises:
        TypeError: If ``criteria`` is not a ``Mapping``.

    Example:
        >>> rows = [{"role": "dev"}, {"role": "pm"}]
        >>> filter_records(rows, {"role": "dev"})
        [{'role': 'dev'}]
    """
    if not isinstance(criteria, Mapping):
        raise TypeError(
            f"criteria must be a Mapping, got {type(criteria).__name__}."
        )
    items = tuple(criteria.items())
    return [
        record
        for record in records
        if all(
            field in record and record[field] == expected
            for field, expected in items
        )
    ]
