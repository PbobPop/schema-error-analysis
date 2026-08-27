"""Phase 1: family_sums error columns must be numeric sums, not string concatenations."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tests.conftest import (
    COMBINED_ERROR_CSV,
    ERROR_FAMILIES,
    FAMILY_SUMS_CSV,
    JOIN_KEYS,
)


def _concat_signature(row: pd.Series, cols: list[str]) -> float:
    """Reproduce the pandas object-dtype concat bug signature."""
    parts: list[str] = []
    for c in cols:
        v = row[c]
        if pd.isna(v):
            parts.append("0")
            continue
        s = str(v)
        if s.endswith(".0"):
            s = s[:-2]
        parts.append(s)
    joined = "".join(parts)
    if not joined:
        return 0.0
    try:
        return float(joined)
    except ValueError:
        return np.nan


def _load_joined() -> pd.DataFrame:
    fs = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    comb = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    return fs.merge(comb, on=JOIN_KEYS, how="inner", suffixes=("_fs", ""))


def test_family_sums_row_count():
    """Pin committed row count until Phase 4 establishes the corrected total."""
    fs = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    assert len(fs) == 15_552


def test_error_family_sums_are_numeric_sums():
    m = _load_joined()
    assert len(m) > 0, "family_sums did not join to combined error CSV"

    for fam, cols in ERROR_FAMILIES.items():
        existing = [c for c in cols if c in m.columns]
        assert existing, f"no member columns found for {fam}"
        expected = (
            m[existing]
            .apply(pd.to_numeric, errors="coerce")
            .fillna(0)
            .sum(axis=1)
        )
        actual = pd.to_numeric(m[f"{fam}_sum"], errors="coerce")
        match_rate = float(np.isclose(actual, expected, equal_nan=True).mean())
        assert match_rate == 1.0, (
            f"{fam}_sum matches numeric sum for only {match_rate:.1%} of rows "
            f"(need 100%)"
        )


def test_family_sums_no_string_concatenation():
    m = _load_joined()

    for fam, cols in ERROR_FAMILIES.items():
        existing = [c for c in cols if c in m.columns]
        concat = m.apply(lambda r: _concat_signature(r, existing), axis=1)
        actual = pd.to_numeric(m[f"{fam}_sum"], errors="coerce")
        # Rows where concat != numeric sum are the discriminative set
        num = (
            m[existing]
            .apply(pd.to_numeric, errors="coerce")
            .fillna(0)
            .sum(axis=1)
        )
        discriminative = ~np.isclose(concat, num, equal_nan=True)
        if not discriminative.any():
            continue
        concat_match = float(
            np.isclose(actual[discriminative], concat[discriminative], equal_nan=True).mean()
        )
        assert concat_match == 0.0, (
            f"{fam}_sum still matches string-concat signature on "
            f"{concat_match:.1%} of discriminative rows (need 0%)"
        )


def test_all_family_member_columns_are_numeric_dtype():
    """Root cause: object dtype makes DataFrame.sum(axis=1) concatenate."""
    from scripts.compute_family_sums import (
        ERROR_FAMILIES as SRC_FAMILIES,
        coerce_family_columns,
    )

    # Build a minimal frame with object-dtype string counts (the bug input shape)
    cols = SRC_FAMILIES["Schema_Error"]
    raw = pd.DataFrame({c: ["0", "4", "0", "0", "0"] for c in cols})
    coerced = coerce_family_columns(raw, SRC_FAMILIES)
    for c in cols:
        assert pd.api.types.is_numeric_dtype(coerced[c]), (
            f"{c} dtype={coerced[c].dtype} is not numeric after coercion"
        )
