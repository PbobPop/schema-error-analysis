"""Phase 5: taxonomy drift between detector, ERROR_FAMILIES, and paper Table 9."""
from __future__ import annotations

import pytest

from scripts.compute_family_sums import ERROR_FAMILIES, coerce_family_columns
import pandas as pd

# Detector general leaves emitted by ErrorDetector.detect_all (non-dataset-specific).
DETECTOR_GENERAL_LEAVES = [
    "truncated_count",
    "repetition_count",
    "markdown_code_fence_count",
    "python_code_count",
    "hallucinated_fields_count",
    "wrong_field_names_count",
    "missing_fields_count",
    "different_language_count",
    "empty_response_count",
    "placeholder_values_count",
    "backslash_issues_count",
    "wrong_nesting_count",
    "wrong_types_count",
    "longer_shorter_count",
    "wrong_order_count",
    "explanatory_text_count",
    "incorrect_values_count",
    "invalid_json_syntax_count",
    "trailing_commas_count",
    "unescaped_quotes_count",
]

# Paper Table 9 (encoded from brief + §3.3 notes). DECISION REQUIRED where
# this diverges from ERROR_FAMILIES — the failing assertion enumerates them.
PAPER_TABLE9 = {
    "Completion": [
        "truncated_count",
        "repetition_count",
        "empty_response_count",
    ],
    "Syntax": [
        "invalid_json_syntax_count",
        "backslash_issues_count",
        "trailing_commas_count",
        "unescaped_quotes_count",
    ],
    "Contamination": [
        "markdown_code_fence_count",
        "explanatory_text_count",
        "different_language_count",  # paper §3.3; code puts this in Content
        "python_code_wrapping_count",  # paper/binary name; detector: python_code_count
    ],
    "Schema_Error": [
        "hallucinated_fields_count",
        "missing_fields_count",
        "wrong_nesting_count",
        "wrong_nesting_depth_count",  # paper Table 9; absent from ERROR_FAMILIES
        "wrong_types_count",
        "wrong_order_count",
        "wrong_field_names_count",
    ],
    "Content": [
        "incorrect_values_count",
        "placeholder_values_count",
        "longer_shorter_count",
        # paper does NOT put different_language here
    ],
}


def test_no_silent_zero_families():
    """Missing member columns must raise, not silently become 0."""
    df = pd.DataFrame({"row_id": [1]})
    with pytest.raises(KeyError, match="missing member columns|no member columns"):
        coerce_family_columns(df, ERROR_FAMILIES, require_all_members=True)


def test_no_orphan_error_columns():
    from scripts.compute_family_sums import INTENTIONALLY_EXCLUDED

    classified: dict[str, str] = {}
    for fam, cols in ERROR_FAMILIES.items():
        for c in cols:
            assert c not in classified, f"{c} in both {classified[c]} and {fam}"
            classified[c] = fam
    for c in INTENTIONALLY_EXCLUDED:
        assert c not in classified, f"{c} both excluded and in {classified[c]}"
        classified[c] = "INTENTIONALLY_EXCLUDED"

    orphans = [c for c in DETECTOR_GENERAL_LEAVES if c not in classified]
    # Also accept binary rename alias
    if "python_code_wrapping_count" not in classified and "python_code_count" in classified:
        pass
    assert orphans == [], (
        "Unclassified detector leaves (assign to a family or INTENTIONALLY_EXCLUDED): "
        + ", ".join(orphans)
    )


@pytest.mark.xfail(
    reason="DECISION REQUIRED: code ERROR_FAMILIES vs paper Table 9 — see DECISIONS_REQUIRED.md",
    strict=False,
)
def test_family_membership_matches_paper():
    """Enumerate divergences between code ERROR_FAMILIES and paper Table 9."""
    code = {fam: set(cols) for fam, cols in ERROR_FAMILIES.items()}
    paper = {fam: set(cols) for fam, cols in PAPER_TABLE9.items()}

    divergences: list[str] = []
    for fam in sorted(set(code) | set(paper)):
        only_code = code.get(fam, set()) - paper.get(fam, set())
        only_paper = paper.get(fam, set()) - code.get(fam, set())
        for c in sorted(only_code):
            divergences.append(f"{c}: in code[{fam}] but not paper Table 9[{fam}]")
        for c in sorted(only_paper):
            divergences.append(f"{c}: in paper Table 9[{fam}] but not code[{fam}]")

    assert divergences == [], (
        "Taxonomy divergences (DECISION REQUIRED — see DECISIONS_REQUIRED.md):\n"
        + "\n".join(divergences)
    )
