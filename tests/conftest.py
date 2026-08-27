"""Shared fixtures and paths for pipeline regression tests."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OUTPUTS = REPO_ROOT / "pipeline" / "outputs"

FAMILY_SUMS_CSV = OUTPUTS / "family_sums.csv"
COMBINED_ERROR_CSV = OUTPUTS / "full error analysis - combined_full_error_analysis.csv"
BINARY_ERROR_CSV = OUTPUTS / "full_error_analysis_binary.csv"
MERGED_CHARS_ERRORS_CSV = OUTPUTS / "full_merged_characteristics_and_errors.csv"

ERROR_FAMILIES = {
    "Completion": [
        "truncated_count",
        "repetition_count",
        "empty_response_count",
    ],
    "Syntax": [
        "invalid_json_syntax_count",
        "backslash_issues_count",
    ],
    "Contamination": [
        "markdown_code_fence_count",
        "explanatory_text_count",
    ],
    "Schema_Error": [
        "hallucinated_fields_count",
        "missing_fields_count",
        "wrong_nesting_count",
        "wrong_types_count",
        "wrong_order_count",
    ],
    "Content": [
        "incorrect_values_count",
        "placeholder_values_count",
        "longer_shorter_count",
        "different_language_count",
    ],
}

JOIN_KEYS = ["row_id", "dataset", "model", "method"]


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT
