"""Phase 3: one canonical total_errors definition (DECISION REQUIRED on which paper uses)."""
from __future__ import annotations

import pandas as pd
import pytest

from tests.conftest import COMBINED_ERROR_CSV, MERGED_CHARS_ERRORS_CSV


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
    # No default: both keyword args required / both branches explicit
    with pytest.raises(TypeError):
        compute_total_errors(row)  # type: ignore[call-arg]

    without = compute_total_errors(row, include_domain_specific=False)
    with_ds = compute_total_errors(row, include_domain_specific=True)
    assert without == 3  # 1 + 2 general
    assert with_ds == 11  # +5 +3 domain-specific


def test_table2_reproduces():
    """Table 2 ARQA / DeepJSONEval cells from raw total_errors means by method."""
    from scripts.total_errors import table2_means

    means = table2_means(MERGED_CHARS_ERRORS_CSV)
    expected = {
        ("ARQA", "few_shot"): 27.2,
        ("ARQA", "nl_to_format"): 28.0,
        ("ARQA", "zero_shot"): 28.0,
        ("DeepJSONEval", "few_shot"): 20.1,
        ("DeepJSONEval", "nl_to_format"): 8.9,
        ("DeepJSONEval", "zero_shot"): 7.2,
    }
    for key, exp in expected.items():
        assert key in means
        assert means[key] == pytest.approx(exp, abs=0.05)


def test_schematojson_table2_from_combined():
    """SchemaToJSON Table 2 is mean raw total_errors from the combined CSV."""
    from scripts.total_errors import table2_means_from_combined

    means = table2_means_from_combined(COMBINED_ERROR_CSV, dataset="SchemaToJSON")
    assert means["few_shot"] == pytest.approx(352.2, abs=0.05)
    assert means["nl_to_format"] == pytest.approx(266.0, abs=0.05)
    assert means["zero_shot"] == pytest.approx(319.7, abs=0.05)


def test_total_errors_definition_is_consistent():
    """Every entry point must return the same value for the same row + flag."""
    from scripts.total_errors import (
        compute_total_errors,
        total_errors_from_error_dict,
    )

    errors = {
        "truncated_count": 1,
        "missing_fields_count": 4,
        "schematojson_cell_value_errors": 7,
    }
    series = pd.Series(errors)
    a = compute_total_errors(series, include_domain_specific=True)
    b = total_errors_from_error_dict(errors, include_domain_specific=True)
    assert a == b == 12
    c = compute_total_errors(series, include_domain_specific=False)
    d = total_errors_from_error_dict(errors, include_domain_specific=False)
    assert c == d == 5


@pytest.mark.xfail(
    reason=(
        "DECISION REQUIRED: paper §5.3 describes binarized total_errors while "
        "Table 2 uses raw leaf counts. Authors must choose; do not resolve here."
    ),
    strict=True,
)
def test_paper_metric_choice_unresolved():
    """Placeholder that must remain xfail until authors pick a definition."""
    raise AssertionError(
        "Unresolved: use binary (§5.3), raw leaf counts (Table 2), "
        "or family-sum total_errors (figures)?"
    )
