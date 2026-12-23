"""Public API for the data-helpers package."""

from data_helpers.cleaning import (
    deduplicate,
    normalize_whitespace,
    remove_missing,
)
from data_helpers.records import filter_records, flatten_dict, group_by
from data_helpers.stats import min_max_scale, safe_divide, summarize_numeric

__all__ = [
    "__version__",
    "deduplicate",
    "filter_records",
    "flatten_dict",
    "group_by",
    "min_max_scale",
    "normalize_whitespace",
    "remove_missing",
    "safe_divide",
    "summarize_numeric",
]

__version__ = "0.1.0"
