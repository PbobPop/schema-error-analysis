"""Phase 8: regenerated figures must show plausible total_errors magnitudes."""
from __future__ import annotations

import pandas as pd

from tests.conftest import FAMILY_SUMS_CSV

ERROR_SUM_COLS = [
    "Completion_sum",
    "Syntax_sum",
    "Contamination_sum",
    "Schema_Error_sum",
    "Content_sum",
]


def test_boxplot_magnitudes_are_plausible():
    """Stratification tables cite totals ~23–880; concat bug produced 10³–10⁵."""
    df = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    df["total_errors"] = df[ERROR_SUM_COLS].sum(axis=1)
    med = float(df["total_errors"].median())
    p99 = float(df["total_errors"].quantile(0.99))
    assert med < 1_000, f"median total_errors={med} still looks concatenated"
    assert p99 < 50_000, f"p99 total_errors={p99} still looks concatenated"
    assert med >= 1, f"median total_errors={med} unexpectedly near zero"

    for ds, upper in [
        ("ARQA", 5_000),
        ("DeepJSONEval", 20_000),
        ("SchemaToJSON", 100_000),
    ]:
        sub = df[df["dataset"] == ds]["total_errors"]
        assert float(sub.median()) < upper, (
            f"{ds} median {sub.median()} exceeds plausible bound {upper}"
        )
