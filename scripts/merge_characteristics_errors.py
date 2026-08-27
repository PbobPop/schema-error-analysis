"""Merge characteristic columns onto the combined error analysis CSV.

Always load ``row_id`` / ``qa_id`` as strings. Repair ARQA ids that were
corrupted to scientific notation when a literal ``e`` in the id was parsed
as a float exponent (``76938134e1`` → ``7.69E+08``).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.compute_family_sums import (
    CHAR_FAMILIES,
    DATA,
    OUTPUTS,
    SCHEMA_TO_JSON_CSV,
    compute_family_sums,
)

COMBINED_ERROR_CSV = OUTPUTS / "full error analysis - combined_full_error_analysis.csv"
BINARY_ERROR_CSV = OUTPUTS / "full_error_analysis_binary.csv"
MERGED_OUT = OUTPUTS / "full_merged_characteristics_and_errors.csv"
ARQA_CSV = DATA / "ARQA.csv"
DEEPJSON_CANDIDATES = [
    DATA / "DeepJSONEval.csv",
    DATA / "DeepJSONEval_English_characterized_numeric.csv",
    DATA / "DeepJSONEval_Nishka.csv",
]

FRAGILE_ARQA_IDS = ("76938134e1", "08554587e5")


def sci_notation_aliases(qa_id: str) -> set[str]:
    aliases = {qa_id}
    try:
        f = float(qa_id)
    except ValueError:
        return aliases
    aliases.update(
        {
            f"{f:.2E}",
            f"{f:.1E}",
            f"{f:.0E}",
            str(f),
            f"{f:g}",
        }
    )
    return aliases


def build_arqa_id_repair_map(arqa_csv: Path = ARQA_CSV) -> dict[str, str]:
    arqa = pd.read_csv(arqa_csv, dtype=str)
    repair: dict[str, str] = {}
    for qa_id in arqa["qa_id"]:
        for alias in sci_notation_aliases(qa_id):
            if alias != qa_id:
                repair[alias] = qa_id
    return repair


def repair_row_ids(
    df: pd.DataFrame, repair_map: dict[str, str] | None = None
) -> pd.DataFrame:
    out = df.copy()
    out["row_id"] = out["row_id"].astype(str)
    repair_map = repair_map or build_arqa_id_repair_map()
    out["row_id"] = out["row_id"].replace(repair_map)
    return out


def load_error_ids_as_strings(path: Path | str) -> list[str]:
    df = pd.read_csv(path, dtype={"row_id": str}, usecols=["row_id"], low_memory=False)
    df = repair_row_ids(df)
    return df["row_id"].tolist()


def _char_cols_present(frame: pd.DataFrame) -> list[str]:
    wanted = [c for cols in CHAR_FAMILIES.values() for c in cols]
    return [c for c in wanted if c in frame.columns]


def _load_arqa_chars() -> pd.DataFrame:
    arqa = pd.read_csv(ARQA_CSV, dtype=str)
    arqa = arqa.rename(columns={"qa_id": "row_id"})
    cols = _char_cols_present(arqa)
    out = arqa[["row_id", *cols]].copy()
    out["dataset"] = "ARQA"
    return out


def _load_deepjson_chars() -> pd.DataFrame:
    path = next((p for p in DEEPJSON_CANDIDATES if p.exists()), None)
    if path is None:
        return pd.DataFrame(columns=["row_id", "dataset"])
    dj = pd.read_csv(path, dtype=str)
    dj = dj.reset_index(drop=True)
    dj["row_id"] = [f"deepjson_{i}" for i in range(len(dj))]
    cols = _char_cols_present(dj)
    out = dj[["row_id", *cols]].copy()
    out["dataset"] = "DeepJSONEval"
    return out


def _load_schematojson_chars() -> pd.DataFrame:
    stj = pd.read_csv(SCHEMA_TO_JSON_CSV, dtype=str)
    stj = stj.reset_index(drop=True)
    stj["row_id"] = [f"schema_to_json_{i:06d}" for i in range(len(stj))]
    cols = _char_cols_present(stj)
    out = stj[["row_id", *cols]].copy()
    out["dataset"] = "SchemaToJSON"
    return out


def merge_characteristics_and_errors(
    combined_csv: Path = COMBINED_ERROR_CSV,
) -> pd.DataFrame:
    errors = pd.read_csv(combined_csv, dtype={"row_id": str}, low_memory=False)
    errors = repair_row_ids(errors)

    chars = pd.concat(
        [_load_arqa_chars(), _load_deepjson_chars(), _load_schematojson_chars()],
        ignore_index=True,
        sort=False,
    )
    return errors.merge(chars, on=["row_id", "dataset"], how="left")


def repair_committed_error_csvs() -> None:
    repair_map = build_arqa_id_repair_map()
    for path in (COMBINED_ERROR_CSV, BINARY_ERROR_CSV):
        if not path.exists():
            continue
        df = pd.read_csv(path, dtype={"row_id": str}, low_memory=False)
        before = set(df["row_id"])
        df = repair_row_ids(df, repair_map)
        after = set(df["row_id"])
        df.to_csv(path, index=False)
        print(f"Repaired {path.name}: +{after - before} -{before - after}")


def main() -> None:
    repair_committed_error_csvs()
    merged = merge_characteristics_and_errors()
    MERGED_OUT.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(MERGED_OUT, index=False)
    print(f"Wrote {MERGED_OUT} shape={merged.shape}")
    print(merged.groupby("dataset").size())
    arqa = merged[merged["dataset"] == "ARQA"]
    print(f"ARQA instances: {arqa['row_id'].nunique()} (expect 535)")
    missing = set(FRAGILE_ARQA_IDS) - set(arqa["row_id"])
    if missing:
        raise SystemExit(f"fragile ids still missing: {missing}")

    # Refresh family_sums using repaired combined CSV
    from scripts import compute_family_sums as cfs

    # Ensure build path also sees repaired ids
    fam = compute_family_sums(cfs.build_merged_input())
    fam.to_csv(cfs.OUTPUT_CSV, index=False)
    print(f"Refreshed {cfs.OUTPUT_CSV} shape={fam.shape}")


if __name__ == "__main__":
    main()
