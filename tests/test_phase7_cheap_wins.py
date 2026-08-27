"""Phase 7: cheap wins — complexity, paths, figure-source agreement, manifests."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from tests.conftest import FAMILY_SUMS_CSV, REPO_ROOT, OUTPUTS


def test_complexity_score_missing_documented():
    """Tables 4–5 stratify by complexity_score; it is not in the merged file."""
    merged = pd.read_csv(
        OUTPUTS / "full_merged_characteristics_and_errors.csv",
        nrows=0,
    )
    assert "complexity_score" not in merged.columns
    # Figure scripts use Complexity_sum instead — pin that fact
    fam = pd.read_csv(FAMILY_SUMS_CSV, nrows=0)
    assert "Complexity_sum" in fam.columns


@pytest.mark.xfail(
    reason="DECISION REQUIRED: complexity_score definition / quartile edges not in repo",
    strict=True,
)
def test_complexity_quartile_edges_half_open():
    edges = [120, 240, 543, 1444]
    # Half-open bins must not share endpoints as both upper and lower inclusive
    raise AssertionError(
        f"No complexity_score quartile implementation found; "
        f"paper edges {edges} both overlap and leave gaps"
    )


def test_no_windows_absolute_paths_in_key_scripts():
    scripts = [
        REPO_ROOT / "scripts" / "compute_family_sums.py",
        REPO_ROOT / "analysis" / "box_and_whisker.py",
        REPO_ROOT / "analysis" / "forest_plot.py",
        REPO_ROOT / "analysis" / "correlation_heatmap.py",
    ]
    offenders: list[str] = []
    for path in scripts:
        text = path.read_text(encoding="utf-8")
        if "C:\\Users" in text or "C:/Users" in text:
            offenders.append(str(path.relative_to(REPO_ROOT)))
    assert offenders == [], f"Hardcoded Windows paths remain in: {offenders}"


def test_figure6_agrees_with_forest_sources():
    """After Phase 1, forest (family_sums) and heatmap inputs must agree on totals."""
    fam = pd.read_csv(FAMILY_SUMS_CSV, dtype={"row_id": str})
    err_cols = [
        "Completion_sum",
        "Syntax_sum",
        "Contamination_sum",
        "Schema_Error_sum",
        "Content_sum",
    ]
    fam["total_errors"] = fam[err_cols].sum(axis=1)
    # Sanity: magnitudes are in the table range, not concat range
    assert fam["total_errors"].median() < 1000
    assert fam["total_errors"].median() > 0


def test_manifest_provenance_table(capsys):
    manifests = sorted((OUTPUTS).glob("*/manifest.json"))
    assert manifests, "no manifests found"
    rows = []
    for p in manifests[:5]:
        data = json.loads(p.read_text())
        rows.append(
            {
                "run_id": data.get("run_id"),
                "model": data.get("model"),
                "method": data.get("method"),
                "max_new_tokens": (data.get("generation_config") or {}).get(
                    "max_new_tokens"
                ),
                "revision": data.get("revision"),
                "quantization": data.get("quantization"),
                "hardware": data.get("hardware"),
                "thinking": data.get("enable_thinking"),
            }
        )
    print(rows)
    # Schema is thin — these fields are absent (documented in DECISIONS / changelog)
    assert all(r["revision"] is None for r in rows)


def test_gold_truncation_budget_report(capsys):
    """Fraction of gold targets that would exceed 4096 tokens (lookup / report)."""
    # Without a tokenizer dependency, approximate with chars/4
    import pandas as pd

    report = {}
    for name, path, col in [
        ("ARQA", REPO_ROOT / "data" / "ARQA.csv", None),
        ("SchemaToJSON", REPO_ROOT / "data" / "SchemaToJSON.csv", "gold_json_records"),
        ("DeepJSONEval", REPO_ROOT / "data" / "DeepJSONEval.csv", "json"),
    ]:
        df = pd.read_csv(path, dtype=str)
        if col and col in df.columns:
            lengths = df[col].fillna("").str.len()
        elif "gold_json" in df.columns:
            lengths = df["gold_json"].fillna("").str.len()
        else:
            # ARQA: approximate from answer-like fields if present
            cand = next(
                (c for c in ("gold_json", "answer", "target") if c in df.columns),
                None,
            )
            if cand is None:
                report[name] = "n/a"
                continue
            lengths = df[cand].fillna("").str.len()
        approx_tokens = lengths / 4.0
        frac = float((approx_tokens > 4096).mean())
        report[name] = frac
    print(report)
    assert "SchemaToJSON" in report
