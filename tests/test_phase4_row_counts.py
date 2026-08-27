"""Phase 4: instance counts and merge row-count invariance."""
from __future__ import annotations

import pandas as pd
import pytest

from tests.conftest import (
    COMBINED_ERROR_CSV,
    FAMILY_SUMS_CSV,
    MERGED_CHARS_ERRORS_CSV,
    OUTPUTS,
)

N_MODELS = 4
N_METHODS = 3

# Paper claims 535 ARQA; committed combined CSV has 535 distinct ids when
# row_id is read as string. Sci-notation corruption drops 2 ids on float parse.
EXPECTED_INSTANCES = {
    "ARQA": 535,
    "DeepJSONEval": 263,  # 3156 / 12
    "SchemaToJSON": 500,  # 6000 / 12
}


def test_instance_counts():
    comb = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    for dataset, n_inst in EXPECTED_INSTANCES.items():
        sub = comb[comb["dataset"] == dataset]
        n_rows = len(sub)
        n_ids = sub["row_id"].nunique()
        assert n_ids == n_inst, f"{dataset}: {n_ids} instances, expected {n_inst}"
        assert n_rows == n_inst * N_MODELS * N_METHODS, (
            f"{dataset}: {n_rows} rows != {n_inst}×{N_MODELS}×{N_METHODS}"
        )


def test_no_rows_lost_in_merge():
    """Row count must be invariant from combined → family_sums."""
    comb = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    fam = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    assert len(fam) == len(comb) == 15_576


def test_arqa_qa_ids_not_parsed_as_float():
    """Two ARQA qa_ids contain literal 'e' and become sci-notation if floated."""
    arqa = pd.read_csv(
        OUTPUTS.parent.parent / "data" / "ARQA.csv",
        dtype=str,
    )
    fragile = {"76938134e1", "08554587e5"}
    assert fragile <= set(arqa["qa_id"]), "fixture qa_ids missing from ARQA.csv"

    # Reading without dtype=str must not be how the pipeline loads ids
    from scripts.merge_characteristics_errors import load_error_ids_as_strings

    ids = load_error_ids_as_strings(COMBINED_ERROR_CSV)
    assert fragile <= set(ids), (
        f"combined CSV lost fragile qa_ids after load; got sci-notation instead. "
        f"Present sci-like: {[i for i in ids if 'E+' in i or 'e+' in i][:5]}"
    )


def test_merged_includes_all_arqa_instances():
    """After fix, full_merged must include all 535 ARQA × 12 conditions."""
    merged = pd.read_csv(MERGED_CHARS_ERRORS_CSV, dtype={"row_id": str}, low_memory=False)
    arqa = merged[merged["dataset"] == "ARQA"]
    assert arqa["row_id"].nunique() == 535
    assert len(arqa) == 535 * N_MODELS * N_METHODS
