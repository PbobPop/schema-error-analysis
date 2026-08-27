#!/usr/bin/env python3
"""
Compute the sum of each characteristic family and error family for every row.

Usage:
  python scripts/compute_family_sums.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = REPO_ROOT / "pipeline" / "outputs"
DATA = REPO_ROOT / "data"

COMBINED_ERROR_CSV = OUTPUTS / "full error analysis - combined_full_error_analysis.csv"
MERGED_CHARS_ERRORS_CSV = OUTPUTS / "full_merged_characteristics_and_errors.csv"
SCHEMA_TO_JSON_CSV = DATA / "SchemaToJSON.csv"
OUTPUT_CSV = OUTPUTS / "family_sums.csv"

# Back-compat alias
INPUT_CSV = MERGED_CHARS_ERRORS_CSV

# ---------- CHARACTERISTIC FAMILIES ----------
CHAR_FAMILIES = {
    "Complexity": [
        "gold_json_length",
        "nesting_depth",
        "total_object_count",
        "max_array_nesting_depth",
        "total_array_count",
        "max_array_length",
        "total_key_count",
        "unique_key_count",
        "max_key_length",
    ],
    "ValueTypes": [
        "long_text_value_count",
        "numeric_value_count",
        "alphanumeric_value_count",
        "max_value_length",
        "average_value_length",
    ],
    "Structural": [
        "char_has_table_cells",
        "char_has_text_spans",
        "table_cell_total_refs_count",
        "claim_count",
        "max_evidence_items_per_claim",
    ],
    "TableFeatures": [
        "escaping_count",
        "numeric_string_count",
        "cell_record_count",
        "duplicate_record_count",
        "table_cell_ref",
        "long_text",
    ],
    "SchemaFeatures": [
        "property_count",
        "has_enum",
        "array_of_objects",
        "array_of_primitives",
        "category",
    ],
}

# ---------- ERROR FAMILIES ----------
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

# Columns the detector emits that are not (yet) assigned to an error family.
# Authors must decide family membership; listing here only acknowledges the
# column exists so orphan detection stays explicit. See DECISIONS_REQUIRED.md.
INTENTIONALLY_EXCLUDED: list[str] = [
    "python_code_count",  # binary CSV rename: python_code_wrapping_count
    "wrong_nesting_depth_count",  # in binary CSV / paper Table 9; not in ERROR_FAMILIES
    "wrong_field_names_count",
    "trailing_commas_count",
    "unescaped_quotes_count",
]

ID_COLS = ["row_id", "dataset", "model", "method"]


def all_family_member_columns() -> list[str]:
    cols: list[str] = []
    for fam_cols in {**CHAR_FAMILIES, **ERROR_FAMILIES}.values():
        cols.extend(fam_cols)
    return cols


def coerce_family_columns(
    df: pd.DataFrame,
    families: dict[str, list[str]],
    *,
    require_all_members: bool = True,
) -> pd.DataFrame:
    """Coerce family member columns to numeric dtype; raise on failure.

    If require_all_members is True, every listed member column must be present
    (call ensure_family_columns first to fill missing members with 0).
    """
    out = df.copy()
    for fam, cols in families.items():
        missing = [c for c in cols if c not in out.columns]
        if missing:
            if require_all_members:
                raise KeyError(
                    f"{fam}: missing member columns {missing}; "
                    "refusing to silently sum a subset or set the family to 0"
                )
            cols = [c for c in cols if c in out.columns]
            if not cols:
                raise KeyError(f"{fam}: no member columns present in dataframe")

        for c in cols:
            out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0)
            if not pd.api.types.is_numeric_dtype(out[c]):
                raise TypeError(
                    f"{fam}.{c} has dtype {out[c].dtype} after coercion; "
                    "expected a numeric dtype "
                    "(object dtype causes string concatenation)"
                )
    return out


def ensure_family_columns(
    df: pd.DataFrame,
    families: dict[str, list[str]],
) -> pd.DataFrame:
    """Ensure every family member column exists (fill missing with 0)."""
    out = df.copy()
    for cols in families.values():
        for c in cols:
            if c not in out.columns:
                out[c] = 0
    return out


def compute_family_sums(df: pd.DataFrame) -> pd.DataFrame:
    """Return ID columns plus one ``*_sum`` column per characteristic/error family."""
    families = {**CHAR_FAMILIES, **ERROR_FAMILIES}
    work = ensure_family_columns(df, families)
    work = coerce_family_columns(work, families, require_all_members=True)

    result = work[ID_COLS].copy()
    for fam, cols in CHAR_FAMILIES.items():
        result[f"{fam}_sum"] = work[cols].sum(axis=1)
    for fam, cols in ERROR_FAMILIES.items():
        result[f"{fam}_sum"] = work[cols].sum(axis=1)
    # A2 canonical total_errors: sum of the five error-family sums
    err_sum_cols = [f"{fam}_sum" for fam in ERROR_FAMILIES]
    result["total_errors"] = result[err_sum_cols].sum(axis=1)
    return result


def _schema_to_json_chars() -> pd.DataFrame:
    """Map SchemaToJSON.csv rows onto schema_to_json_XXXXXX row_ids."""
    stj = pd.read_csv(SCHEMA_TO_JSON_CSV)
    stj = stj.reset_index(drop=True)
    stj["row_id"] = [f"schema_to_json_{i:06d}" for i in range(len(stj))]
    char_cols = [
        c for cols in CHAR_FAMILIES.values() for c in cols if c in stj.columns
    ]
    return stj[["row_id", *char_cols]].copy()


def build_merged_input() -> pd.DataFrame:
    """Build an all-dataset frame: combined errors + characteristic columns."""
    from scripts.merge_characteristics_errors import repair_row_ids

    errors = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    errors = repair_row_ids(errors)

    char_frames: list[pd.DataFrame] = []

    if MERGED_CHARS_ERRORS_CSV.exists():
        merged = pd.read_csv(
            MERGED_CHARS_ERRORS_CSV, dtype={"row_id": str}, low_memory=False
        )
        merged = repair_row_ids(merged)
        char_cols = [
            c
            for cols in CHAR_FAMILIES.values()
            for c in cols
            if c in merged.columns
        ]
        # Prefer instance-level chars from the full merge when present
        keep = [c for c in ID_COLS + char_cols if c in merged.columns]
        subset = merged[keep].drop_duplicates(ID_COLS)
        char_frames.append(subset)

    if SCHEMA_TO_JSON_CSV.exists():
        stj_chars = _schema_to_json_chars()
        stj_keys = errors.loc[errors["dataset"] == "SchemaToJSON", ID_COLS].copy()
        stj_merged = stj_keys.merge(stj_chars, on="row_id", how="left")
        char_frames.append(stj_merged)

    if char_frames:
        chars = pd.concat(char_frames, ignore_index=True, sort=False)
        chars = chars.drop_duplicates(ID_COLS)
        errors = errors.merge(chars, on=ID_COLS, how="left")

    return errors


def main() -> None:
    df = build_merged_input()
    print(f"Loaded {len(df)} rows for family-sum computation")

    result_df = compute_family_sums(df)

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    result_df.to_csv(OUTPUT_CSV, index=False)
    print(f"Family sums saved to: {OUTPUT_CSV}")
    print(f"Shape: {result_df.shape}")
    print(result_df.groupby("dataset").size())
    print(result_df.head(3).to_string())


if __name__ == "__main__":
    main()
