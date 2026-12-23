"""Unit tests for data_helpers.records."""

from __future__ import annotations

import pytest

from data_helpers.records import filter_records, flatten_dict, group_by


def test_group_by_preserves_order() -> None:
    """Group records by key while keeping group and item order."""
    rows = [
        {"dept": "eng", "name": "Ada"},
        {"dept": "ops", "name": "Ben"},
        {"dept": "eng", "name": "Cy"},
    ]
    grouped = group_by(rows, key=lambda row: row["dept"])
    assert list(grouped.keys()) == ["eng", "ops"]
    assert grouped["eng"] == [rows[0], rows[2]]
    assert grouped["ops"] == [rows[1]]


def test_group_by_empty_and_non_callable_key() -> None:
    """Handle empty input and reject non-callable key argument."""
    assert group_by([], key=lambda row: row["k"]) == {}
    with pytest.raises(TypeError, match="callable"):
        group_by([{"a": 1}], key="a")  # type: ignore[arg-type]


def test_flatten_dict_nested_and_empty_branches() -> None:
    """Flatten nested mappings and preserve empty nested dicts."""
    nested = {
        "user": {"name": "Ada", "meta": {"active": True}},
        "empty": {},
        "scores": [1, 2],
    }
    assert flatten_dict(nested) == {
        "user.name": "Ada",
        "user.meta.active": True,
        "empty": {},
        "scores": [1, 2],
    }


def test_flatten_dict_custom_separator_and_empty_root() -> None:
    """Support custom separators and empty root mappings."""
    assert flatten_dict({"a": {"b": 1}}, separator="/") == {"a/b": 1}
    assert flatten_dict({}) == {}


def test_flatten_dict_validation_errors() -> None:
    """Raise errors for invalid mapping input or separator."""
    with pytest.raises(TypeError, match="Expected Mapping"):
        flatten_dict([("a", 1)])  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="separator must be str"):
        flatten_dict({"a": 1}, separator=None)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="must not be empty"):
        flatten_dict({"a": 1}, separator="")


def test_filter_records_matching_and_empty_criteria() -> None:
    """Match all exact criteria fields and handle empty criteria."""
    rows = [
        {"role": "dev", "level": 2, "active": True},
        {"role": "dev", "level": 3, "active": True},
        {"role": "pm", "level": 2, "active": False},
    ]
    assert filter_records(rows, {"role": "dev", "level": 3}) == [rows[1]]
    assert filter_records(rows, {"missing": True}) == []
    assert filter_records(rows, {}) == rows


def test_filter_records_rejects_invalid_criteria() -> None:
    """Raise TypeError when criteria is not a mapping."""
    with pytest.raises(TypeError, match="criteria must be a Mapping"):
        filter_records([{"a": 1}], [("a", 1)])  # type: ignore[arg-type]
