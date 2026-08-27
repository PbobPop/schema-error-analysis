"""Canonical total_errors for analysis consumers.

RESOLVED (A2): ``total_errors`` is the sum of the five general error-family
member leaves defined in ``scripts.compute_family_sums.ERROR_FAMILIES``.

- Domain-specific leaves (``arqa_*``, ``schematojson_*`` / ``s2j_*``,
  ``deepjson_*`` / ``dj_*``) are **excluded**.
- Orphan general leaves listed in ``INTENTIONALLY_EXCLUDED`` are **excluded**
  until taxonomy (A6) assigns them.
- Binarized §5.3 rates are derived from this count via ``binarize_total``
  (1 iff total_errors > 0), not a separate leaf-sum definition.

See DECISIONS_REQUIRED.md §A2.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping

import pandas as pd

from scripts.compute_family_sums import ERROR_FAMILIES

# Flattened member list — the sole source of truth for canonical totals.
CANONICAL_ERROR_LEAVES: list[str] = [
    c for cols in ERROR_FAMILIES.values() for c in cols
]

ERROR_FAMILY_SUM_COLS = [f"{fam}_sum" for fam in ERROR_FAMILIES]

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
    """Sum error leaves on a row.

    Canonical paper path: ``include_domain_specific=False`` and only leaves in
    ``CANONICAL_ERROR_LEAVES`` (equivalent to family-sum total).
    ``include_domain_specific=True`` is retained for detector-parity audits.
    """
    if include_domain_specific:
        total = 0.0
        items = row.items() if hasattr(row, "items") else []
        for key, value in items:
            key_s = str(key)
            if key_s in {"row_id", "dataset", "model", "method", "total_errors"}:
                continue
            if (
                key_s.endswith("_count")
                or _is_domain_specific(key_s)
                or key_s.endswith("_errors")
            ):
                total += _positive_numeric(value)
        return total

    total = 0.0
    for leaf in CANONICAL_ERROR_LEAVES:
        if leaf in row.index if hasattr(row, "index") else leaf in row:  # type: ignore[operator]
            total += _positive_numeric(row[leaf])  # type: ignore[index]
    return total


def total_errors_from_error_dict(
    errors: Mapping[str, object],
    *,
    include_domain_specific: bool,
) -> float:
    return compute_total_errors(errors, include_domain_specific=include_domain_specific)


def canonical_total_errors(row: Mapping[str, object] | pd.Series) -> float:
    """A2 canonical definition: family-member sum, domain-specific excluded."""
    return compute_total_errors(row, include_domain_specific=False)


def canonical_total_from_family_sums(row: Mapping[str, object] | pd.Series) -> float:
    """Same canonical total when the row already has ``*_sum`` family columns."""
    return float(sum(_positive_numeric(row.get(c, 0)) for c in ERROR_FAMILY_SUM_COLS))  # type: ignore[arg-type]


def binarize_total(total: float) -> int:
    """§5.3 rate form: 1 iff the canonical count is positive."""
    return int(_positive_numeric(total) > 0)


def add_canonical_total_errors(df: pd.DataFrame) -> pd.DataFrame:
    """Attach ``total_errors`` using family-sum columns when present, else leaves."""
    out = df.copy()
    if all(c in out.columns for c in ERROR_FAMILY_SUM_COLS):
        out["total_errors"] = out[ERROR_FAMILY_SUM_COLS].apply(
            pd.to_numeric, errors="coerce"
        ).fillna(0).sum(axis=1)
    else:
        out["total_errors"] = out.apply(canonical_total_errors, axis=1)
    return out


def _method_means(df: pd.DataFrame, dataset: str, col: str = "total_errors") -> dict[str, float]:
    sub = df[df["dataset"] == dataset].copy()
    sub[col] = pd.to_numeric(sub[col], errors="coerce")
    sub = sub.dropna(subset=[col])
    return {str(m): float(g[col].mean()) for m, g in sub.groupby("method")}


def table2_means(
    family_sums_csv: Path | str,
) -> dict[tuple[str, str], float]:
    """Table 2 from canonical family-sum ``total_errors`` (all three datasets)."""
    df = pd.read_csv(family_sums_csv, dtype={"row_id": str})
    df = add_canonical_total_errors(df)
    result: dict[tuple[str, str], float] = {}
    for dataset in ("ARQA", "DeepJSONEval", "SchemaToJSON"):
        for method, val in _method_means(df, dataset).items():
            result[(dataset, method)] = round(val, 1)
    return result


def table2_means_from_combined(
    combined_csv: Path | str,
    *,
    dataset: str,
) -> dict[str, float]:
    """Table 2 for one dataset from leaf CSV using the canonical leaf set."""
    df = pd.read_csv(combined_csv, dtype={"row_id": str}, low_memory=False)
    df = add_canonical_total_errors(df)
    return {m: round(v, 1) for m, v in _method_means(df, dataset).items()}
