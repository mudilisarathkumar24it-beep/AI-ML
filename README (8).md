# data-helpers

A lightweight, zero-dependency Python package providing clean, well-typed helper functions for cleaning, summarizing, and transforming data.

## Overview

`data-helpers` groups common data-preparation utilities into three focused modules:

- **`cleaning`**: Text normalization, missing-value filtering (including `NaN` and custom sentinels), and order-preserving deduplication.
- **`stats`**: Descriptive summary statistics, min-max feature scaling, and safe division with optional fallback defaults.
- **`records`**: Record grouping, nested dictionary flattening, and exact-criteria filtering for mapping-based rows.

All modules use only the Python standard library, adhere to PEP 8 style guidelines, include full type hints, and raise explicit errors on invalid inputs.

## Project Structure

```text
data-helpers/
├── .gitignore
├── pyproject.toml
├── README.md
├── src/
│   └── data_helpers/
│       ├── __init__.py
│       ├── cleaning.py
│       ├── records.py
│       └── stats.py
└── tests/
    ├── test_cleaning.py
    ├── test_records.py
    └── test_stats.py
```

## Environment Setup

Requires **Python 3.10+**.

### 1. Clone the repository

```bash
git clone <repository-url>
cd data-helpers
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install in editable mode with test dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

> **Note:** `pyproject.toml` sets `pythonpath = ["src"]` for pytest, so you can also run the test suite with only `pytest` installed (`python -m pip install pytest`).

## Running Tests

Run the full test suite from the project root:

```bash
pytest
```

For verbose output showing every test case:

```bash
pytest -v
```

Run a single test module:

```bash
pytest tests/test_stats.py -v
```

## API Reference

All public functions are importable directly from `data_helpers` or from their respective submodules.

| Module | Function Signature | Description |
| :--- | :--- | :--- |
| `cleaning` | `normalize_whitespace(text: str) -> str` | Collapse repeated whitespace into single spaces and strip edges. Raises `TypeError` for non-strings. |
| `cleaning` | `remove_missing(values: Iterable[T \| None], *, extra_missing: Iterable[object] = ()) -> list[T]` | Remove `None`, `NaN` floats, and optional sentinel values while keeping order and avoiding `bool`/`int` confusion. |
| `cleaning` | `deduplicate(items: Iterable[T]) -> list[T]` | Remove duplicate hashable items while preserving first-seen order. Raises `TypeError` for unhashable items. |
| `stats` | `summarize_numeric(values: Sequence[float]) -> dict[str, float]` | Return `count`, `min`, `max`, `mean`, `median`, and population `stdev`. Rejects empty, non-finite, or `bool`/non-numeric inputs. |
| `stats` | `min_max_scale(values: Sequence[float], feature_range: tuple[float, float] = (0.0, 1.0)) -> list[float]` | Linearly scale finite numeric values to `[low, high]`. Rejects empty, non-finite, constant data, or invalid bounds. |
| `stats` | `safe_divide(numerator: float, denominator: float, default: float \| None = None) -> float \| None` | Divide two numbers safely, returning `default` on zero division or raising `ZeroDivisionError` when `default is None`. |
| `records` | `group_by(records: Iterable[Mapping[K, V]], key: Callable[[Mapping[K, V]], G]) -> dict[G, list[Mapping[K, V]]]` | Group mapping records by a computed key while preserving insertion order. |
| `records` | `flatten_dict(data: Mapping[str, Any], *, separator: str = ".") -> dict[str, Any]` | Flatten nested mappings into delimited single-level keys; preserves empty nested mappings. |
| `records` | `filter_records(records: Iterable[Mapping[str, Any]], criteria: Mapping[str, Any]) -> list[Mapping[str, Any]]` | Return records matching all exact key-value pairs in `criteria`. |

## Usage Examples

### Cleaning text and sequences

```python
from data_helpers import deduplicate, normalize_whitespace, remove_missing

raw_label = "  quarterly\t\trevenue\n  summary  "
print(normalize_whitespace(raw_label))
# 'quarterly revenue summary'

raw_values = [10, None, float("nan"), "N/A", 20, 0, False]
print(remove_missing(raw_values, extra_missing=("N/A",)))
# [10, 20, 0, False]

print(deduplicate(["north", "south", "north", "east"]))
# ['north', 'south', 'east']
```

### Summary statistics and scaling

```python
from data_helpers import min_max_scale, safe_divide, summarize_numeric

scores = [2, 4, 4, 4, 5, 5, 7, 9]
print(summarize_numeric(scores))
# {'count': 8.0, 'min': 2.0, 'max': 9.0, 'mean': 5.0, 'median': 4.5, 'stdev': 2.0}

print(min_max_scale([10, 20, 30], feature_range=(0.0, 100.0)))
# [0.0, 50.0, 100.0]

print(safe_divide(15, 0, default=0.0))
# 0.0
```

### Working with record mappings

```python
from data_helpers import filter_records, flatten_dict, group_by

rows = [
    {"team": "core", "role": "dev", "active": True},
    {"team": "data", "role": "analyst", "active": True},
    {"team": "core", "role": "pm", "active": False},
]

print(group_by(rows, key=lambda r: r["team"]))
# {'core': [...], 'data': [...]}

print(filter_records(rows, {"team": "core", "active": True}))
# [{'team': 'core', 'role': 'dev', 'active': True}]

nested = {"user": {"name": "Ada", "preferences": {"theme": "dark"}}}
print(flatten_dict(nested))
# {'user.name': 'Ada', 'user.preferences.theme': 'dark'}
```

## License

This project is provided for educational and general-purpose use.
