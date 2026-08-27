"""Canonical total_errors computation for analysis consumers.

DECISION REQUIRED (see DECISIONS_REQUIRED.md): the paper currently mixes
binarized (§5.3) and raw (Table 2) definitions. This module exposes both
inclusion modes explicitly; it does not choose for the paper.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping

import pandas as pd

# General (taxonomy) leaf counts — excludes dataset-specific detectors.
GENERAL_ERROR_COLUMNS = [
    "truncated_count",
    "repetition_count",
    "empty_response_count",
    "invalid_json_syntax_count",
    "backslash_issues_count",
    "markdown_code_fence_count",
    "explanatory_text_count",
    "hallucinated_fields_count",
    "missing_fields_count",
    "wrong_nesting_count",
    "wrong_types_count",
    "wrong_order_count",
    "incorrect_values_count",
    "placeholder_values_count",
    "longer_shorter_count",
    "different_language_count",
    # Present in combined/binary CSVs but not always in ERROR_FAMILIES:
    "wrong_nesting_depth_count",
    "python_code_wrapping_count",
    "python_code_count",
    "wrong_field_names_count",
    "trailing_commas_count",
    "unescaped_quotes_count",
]

DOMAIN_SPECIFIC_PREFIXES = (
    "schematojson_",
    "s2j_",
    "arqa_",
    "deepjson_",
    "dj_",
)


def _is_domain_specific(name: str) -> bool:
    return name.startswith(DOMAIN_SPECIFIC_PREFIXES)


def _positive_numeric(value: object) -> float:
    try:
        v = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0.0
    if pd.isna(v) or v <= 0:
        return 0.0
    return v


def compute_total_errors(
    row: Mapping[str, object] | pd.Series,
    *,
    include_domain_specific: bool,
) -> float:
    """Sum positive numeric error fields on a row.

    ``include_domain_specific`` has no default — callers must choose.
    """
    total = 0.0
    items = row.items() if hasattr(row, "items") else row.iteritems()  # type: ignore[union-attr]
    for key, value in items:
        key_s = str(key)
        if key_s in {"row_id", "dataset", "model", "method", "total_errors"}:
            continue
        if not include_domain_specific and _is_domain_specific(key_s):
            continue
        if include_domain_specific:
            # Sum all positive numeric error-like fields (detector save_csv semantics)
            if key_s.endswith("_count") or _is_domain_specific(key_s) or key_s.endswith("_errors"):
                total += _positive_numeric(value)
            elif isinstance(value, (int, float)) and key_s not in {
                "gold_json_length",
            }:
                # Fall through for plain numeric error leaves without suffix
                pass
        else:
            if key_s in GENERAL_ERROR_COLUMNS or (
                key_s.endswith("_count") and not _is_domain_specific(key_s)
            ):
                total += _positive_numeric(value)
    return total


def total_errors_from_error_dict(
    errors: Mapping[str, object],
    *,
    include_domain_specific: bool,
) -> float:
    """Same definition as compute_total_errors; entry point for detector dicts."""
    return compute_total_errors(errors, include_domain_specific=include_domain_specific)


def _method_means(df: pd.DataFrame, dataset: str) -> dict[str, float]:
    sub = df[df["dataset"] == dataset].copy()
    sub["total_errors"] = pd.to_numeric(sub["total_errors"], errors="coerce")
    sub = sub.dropna(subset=["total_errors"])
    # Drop "not valid" style rows already coerced to NaN
    out: dict[str, float] = {}
    for method, grp in sub.groupby("method"):
        out[str(method)] = float(grp["total_errors"].mean())
    return out


def table2_means(merged_csv: Path | str) -> dict[tuple[str, str], float]:
    """Reproduce Table 2 cells for ARQA / DeepJSONEval from merged raw totals."""
    df = pd.read_csv(merged_csv, dtype={"row_id": str}, low_memory=False)
    result: dict[tuple[str, str], float] = {}
    for dataset in ("ARQA", "DeepJSONEval"):
        means = _method_means(df, dataset)
        for method, val in means.items():
            result[(dataset, method)] = round(val, 1) if method == "few_shot" and dataset == "ARQA" else round(val, 1)
    return result


def table2_means_from_combined(
    combined_csv: Path | str,
    *,
    dataset: str,
) -> dict[str, float]:
    """SchemaToJSON (and others) Table 2 means from the combined error CSV."""
    df = pd.read_csv(combined_csv, dtype={"row_id": str}, low_memory=False)
    means = _method_means(df, dataset)
    return {m: round(v, 1) for m, v in means.items()}
