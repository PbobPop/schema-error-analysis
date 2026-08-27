"""Phase 3: canonical total_errors (A2 resolved = family-sum, domain-specific out)."""
from __future__ import annotations

import pandas as pd
import pytest

from tests.conftest import COMBINED_ERROR_CSV, FAMILY_SUMS_CSV, MERGED_CHARS_ERRORS_CSV


def test_domain_specific_inclusion_is_explicit():
    from scripts.total_errors import compute_total_errors

    row = pd.Series(
        {
            "truncated_count": 1,
            "repetition_count": 0,
            "hallucinated_fields_count": 2,
            "schematojson_cell_value_errors": 5,
            "arqa_claim_errors": 3,
            "deepjson_type_errors": 0,
        }
    )
    with pytest.raises(TypeError):
        compute_total_errors(row)  # type: ignore[call-arg]

    without = compute_total_errors(row, include_domain_specific=False)
    with_ds = compute_total_errors(row, include_domain_specific=True)
    assert without == 3  # canonical leaves only
    assert with_ds == 11


def test_canonical_matches_family_sums():
    from scripts.total_errors import (
        add_canonical_total_errors,
        canonical_total_errors,
    )

    fs = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str}, nrows=20)
    fs = add_canonical_total_errors(fs)
    comb = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    keys = ["row_id", "dataset", "model", "method"]
    m = fs.merge(comb, on=keys, how="inner", suffixes=("_fs", ""))
    for _, row in m.iterrows():
        leaf_total = canonical_total_errors(row)
        assert leaf_total == pytest.approx(float(row["total_errors_fs"]), abs=1e-6)


def test_table2_reproduces_canonical():
    """Table 2 from family-sum total_errors (A2)."""
    from scripts.total_errors import table2_means

    means = table2_means(FAMILY_SUMS_CSV)
    # Newly pinned after A2 (old paper Table 2 used raw incl. domain-specific)
    expected = {
        ("ARQA", "few_shot"): 23.0,
        ("ARQA", "nl_to_format"): 23.2,
        ("ARQA", "zero_shot"): 23.6,
        ("DeepJSONEval", "few_shot"): 16.4,
        ("DeepJSONEval", "nl_to_format"): 7.6,
        ("DeepJSONEval", "zero_shot"): 6.2,
        ("SchemaToJSON", "few_shot"): 343.0,
        ("SchemaToJSON", "nl_to_format"): 260.0,
        ("SchemaToJSON", "zero_shot"): 311.5,
    }
    for key, exp in expected.items():
        assert means[key] == pytest.approx(exp, abs=0.05), f"{key}: {means.get(key)} != {exp}"


def test_merged_has_all_datasets():
    """A3: canonical merged CSV includes SchemaToJSON."""
    m = pd.read_csv(MERGED_CHARS_ERRORS_CSV, dtype={"row_id": str}, usecols=["dataset"])
    counts = m["dataset"].value_counts().to_dict()
    assert counts.get("ARQA") == 6420
    assert counts.get("DeepJSONEval") == 3156
    assert counts.get("SchemaToJSON") == 6000
    assert len(m) == 15_576


def test_total_errors_definition_is_consistent():
    from scripts.total_errors import (
        compute_total_errors,
        total_errors_from_error_dict,
        canonical_total_errors,
    )

    errors = {
        "truncated_count": 1,
        "missing_fields_count": 4,
        "schematojson_cell_value_errors": 7,
    }
    series = pd.Series(errors)
    assert canonical_total_errors(series) == 5
    assert compute_total_errors(series, include_domain_specific=False) == 5
    assert total_errors_from_error_dict(errors, include_domain_specific=True) == 12
