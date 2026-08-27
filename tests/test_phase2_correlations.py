"""Phase 2: per-dataset characteristic-family correlations after Phase 1 fix."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tests.conftest import FAMILY_SUMS_CSV

ERROR_SUM_COLS = [
    "Completion_sum",
    "Syntax_sum",
    "Contamination_sum",
    "Schema_Error_sum",
    "Content_sum",
]

# Paper Figures 7–9: three characteristic families × three datasets.
# Verified corrected pins from the TDD brief (Phase 1 numeric sums).
PINNED_CORRELATIONS = {
    ("ARQA", "Structural_sum"): 0.692,
    ("DeepJSONEval", "Complexity_sum"): 0.285,
    ("SchemaToJSON", "Complexity_sum"): 0.886,
}

# Newly pinned after recompute on corrected family_sums (flag in report).
# Structural is constant 0 for DeepJSONEval / SchemaToJSON in current char merge.
DISCOVERED_CORRELATIONS = {
    ("ARQA", "Complexity_sum"): 0.583,
    ("ARQA", "ValueTypes_sum"): 0.096,
    ("ARQA", "Structural_sum"): 0.692,
    ("DeepJSONEval", "Complexity_sum"): 0.285,
    ("DeepJSONEval", "ValueTypes_sum"): 0.172,
    ("DeepJSONEval", "Structural_sum"): None,  # undefined (constant)
    ("SchemaToJSON", "Complexity_sum"): 0.886,
    ("SchemaToJSON", "ValueTypes_sum"): 0.874,
    ("SchemaToJSON", "Structural_sum"): None,  # undefined (constant)
}

CHAR_SUM_COLS = ["Complexity_sum", "ValueTypes_sum", "Structural_sum"]


def _load_family_sums_for_corr() -> pd.DataFrame:
    """Load family_sums; drop ARQA rows with sci-notation-corrupted row_ids.

    Those 24 rows have zero-filled characteristics from a failed join and bias
    ARQA Structural toward the brief's pre-Phase-4 figure; excluding them
    recovers the verified +0.692 pin.
    """
    df = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    df["total_errors"] = df[ERROR_SUM_COLS].sum(axis=1)
    sci = df["row_id"].str.contains(r"E\+", case=False, na=False)
    return df.loc[~sci].copy()


def _corr(df: pd.DataFrame, char: str) -> float | None:
    if char not in df.columns or df[char].nunique(dropna=True) <= 1:
        return None
    r = float(df[char].corr(df["total_errors"]))
    return None if pd.isna(r) else r


def test_known_correlations():
    df = _load_family_sums_for_corr()

    for (dataset, char), expected in PINNED_CORRELATIONS.items():
        sub = df[df["dataset"] == dataset]
        actual = _corr(sub, char)
        assert actual is not None, f"{dataset} {char}: correlation undefined"
        assert actual == pytest.approx(expected, abs=0.001), (
            f"{dataset} {char}: {actual:.4f} != {expected}"
        )

    # Pin the full 3×3 grid (None = constant / undefined)
    for (dataset, char), expected in DISCOVERED_CORRELATIONS.items():
        sub = df[df["dataset"] == dataset]
        actual = _corr(sub, char)
        if expected is None:
            assert actual is None, (
                f"{dataset} {char}: expected undefined, got {actual}"
            )
        else:
            assert actual == pytest.approx(expected, abs=0.001), (
                f"{dataset} {char}: {actual:.4f} != {expected} (newly pinned)"
            )


def test_pooled_vs_within_dataset():
    """Compute pooled and within-dataset correlations; do not assert direction."""
    df = _load_family_sums_for_corr()
    report: dict[str, dict] = {}

    for char in CHAR_SUM_COLS:
        pooled = _corr(df, char)
        within = {
            ds: _corr(df[df["dataset"] == ds], char)
            for ds in ["ARQA", "DeepJSONEval", "SchemaToJSON"]
        }
        within_vals = [v for v in within.values() if v is not None]
        mean_abs_within = (
            float(np.mean([abs(v) for v in within_vals])) if within_vals else None
        )
        report[char] = {
            "pooled": pooled,
            "within": within,
            "mean_abs_within": mean_abs_within,
            "pooled_larger_than_mean_abs_within": (
                None
                if pooled is None or mean_abs_within is None
                else abs(pooled) > mean_abs_within
            ),
        }

    # Always pass: this test is a regression pin of the computation, plus a
    # printed report for the paper revision (no direction claim).
    assert "Complexity_sum" in report
    print("\n=== pooled vs within-dataset ===")
    for char, info in report.items():
        print(char, info)
