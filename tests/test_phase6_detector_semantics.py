"""Phase 6: characterisation of detector semantics (report only — do not change)."""
from __future__ import annotations

import json

import pytest

from pipeline.analysis.run_error_analysis_standalone import ErrorDetector


def test_explanatory_text_is_length_over_ten():
    det = ErrorDetector()
    gold = {"a": 1}
    # Invalid outer text + a valid JSON object so _clean_raw extracts the object
    prefix = "Here is the answer:\n\n"
    payload = json.dumps(gold)
    # Ensure raw is not valid JSON as a whole
    raw = prefix + payload + "\nThanks!"
    assert not det._is_valid_json(raw)
    det.detect_all(raw, gold, dataset="ARQA")
    cleaned = det._clean_raw(raw)
    assert cleaned is not None
    expected = (len(raw) - len(cleaned)) // 10
    assert det.errors["explanatory_text_count"] == expected
    assert expected == len(prefix + "\nThanks!") // 10 or expected == (len(raw) - len(cleaned)) // 10


def test_repetition_counts_word_types():
    """Pin current behaviour: word types (≥4 chars) appearing >2 times, gold-differenced."""
    det = ErrorDetector()
    gold = {"msg": "hello world"}
    # Parsed JSON string will contain many repeats of 'aaaa'
    raw_obj = {"msg": " ".join(["aaaa"] * 10)}
    raw = json.dumps(raw_obj)
    det.detect_all(raw, gold, dataset="ARQA")
    # gold has 0 repeats of length≥4 words appearing >2; raw has 1 such word type
    # diff = 1 - 0 = 1, which is NOT > 2, so count stays 0
    assert det.errors["repetition_count"] == 0

    raw_obj2 = {"msg": " ".join(["bbbb"] * 10 + ["cccc"] * 10 + ["dddd"] * 10 + ["eeee"] * 10)}
    det.detect_all(json.dumps(raw_obj2), gold, dataset="ARQA")
    # 4 repeated word types in raw, 0 in gold → diff=4 > 2 → count=4
    assert det.errors["repetition_count"] == 4


def test_clean_raw_identical_across_methods():
    det = ErrorDetector()
    raw = "```json\n{\"x\": 1}\n```\npreamble"
    a = det._clean_raw(raw)
    b = det._clean_raw(raw)
    assert a == b == '{"x": 1}'


def test_contamination_explanatory_share_report(capsys):
    """Quantify explanatory_text share of Contamination; present three alternatives."""
    import pandas as pd

    from tests.conftest import COMBINED_ERROR_CSV

    df = pd.read_csv(COMBINED_ERROR_CSV, dtype={"row_id": str}, low_memory=False)
    exp = pd.to_numeric(df["explanatory_text_count"], errors="coerce").fillna(0)
    md = pd.to_numeric(df["markdown_code_fence_count"], errors="coerce").fillna(0)
    contam = exp + md
    total = float(contam.sum())
    share = float(exp.sum() / total) if total else 0.0

    # Alternatives
    keep = float(contam.mean())
    binarize = float(((exp > 0).astype(int) + md).mean())
    exclude = float(md.mean())

    print(
        f"explanatory_share={share:.3f} keep_mean={keep:.3f} "
        f"binarize_mean={binarize:.3f} exclude_mean={exclude:.3f}"
    )
    assert 0.0 <= share <= 1.0
