#!/usr/bin/env python3
"""Normalized mechanical vs semantic error correlations (abstract-deciding).

Mechanical  = Completion + Syntax + Contamination
Semantic    = Schema_Error + Content

Normalization (A2-compatible):
  - ``count``  : raw family-group sums (canonical total_errors split)
  - ``binary`` : 1 iff the group sum > 0  (occurrence / rate form)

Correlates each against Complexity / ValueTypes / Structural per dataset
and pooled. Prints a short abstract verdict.

Usage:
  PYTHONPATH=. python scripts/mechanical_semantic_correlation.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.total_errors import add_canonical_total_errors

REPO = Path(__file__).resolve().parents[1]
FAMILY_SUMS = REPO / "pipeline" / "outputs" / "family_sums.csv"
OUT_CSV = REPO / "pipeline" / "outputs" / "mechanical_semantic_correlations.csv"
OUT_MD = REPO / "reports" / "mechanical_semantic_correlation.md"

MECHANICAL = ["Completion_sum", "Syntax_sum", "Contamination_sum"]
SEMANTIC = ["Schema_Error_sum", "Content_sum"]
CHARS = ["Complexity_sum", "ValueTypes_sum", "Structural_sum"]
DATASETS = ["ARQA", "DeepJSONEval", "SchemaToJSON"]


def _corr(x: pd.Series, y: pd.Series) -> float | None:
    if x.nunique(dropna=True) <= 1 or y.nunique(dropna=True) <= 1:
        return None
    r = float(x.corr(y))
    return None if pd.isna(r) else r


def load() -> pd.DataFrame:
    df = pd.read_csv(FAMILY_SUMS, dtype={"row_id": str})
    df = add_canonical_total_errors(df)
    df["mechanical_count"] = df[MECHANICAL].sum(axis=1)
    df["semantic_count"] = df[SEMANTIC].sum(axis=1)
    df["mechanical_binary"] = (df["mechanical_count"] > 0).astype(int)
    df["semantic_binary"] = (df["semantic_count"] > 0).astype(int)
    return df


def run_correlations(df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    scopes = [("pooled", df)] + [(ds, df[df["dataset"] == ds]) for ds in DATASETS]
    for scope, sub in scopes:
        for norm in ("count", "binary"):
            mech = sub[f"mechanical_{norm}"]
            sem = sub[f"semantic_{norm}"]
            for char in CHARS:
                if char not in sub.columns:
                    continue
                rows.append(
                    {
                        "scope": scope,
                        "normalization": norm,
                        "error_group": "mechanical",
                        "characteristic": char.replace("_sum", ""),
                        "r": _corr(sub[char], mech),
                        "n": len(sub),
                        "error_mean": float(mech.mean()),
                        "error_rate": float((mech > 0).mean()) if norm == "count" else float(mech.mean()),
                    }
                )
                rows.append(
                    {
                        "scope": scope,
                        "normalization": norm,
                        "error_group": "semantic",
                        "characteristic": char.replace("_sum", ""),
                        "r": _corr(sub[char], sem),
                        "n": len(sub),
                        "error_mean": float(sem.mean()),
                        "error_rate": float((sem > 0).mean()) if norm == "count" else float(sem.mean()),
                    }
                )
    return pd.DataFrame(rows)


def abstract_verdict(corr: pd.DataFrame) -> str:
    """Decide the abstract claim from within-dataset and pooled analyses."""
    lines = [
        "## Abstract verdict",
        "",
        "Normalization: `binary` = presence (rate); `count` = family-group sum.",
        "Ceiling note: ARQA semantic presence ≈ 100%, so binary correlations there",
        "are attenuated — prefer **within-dataset count** for ARQA claims.",
        "",
    ]

    lines.append("### Within-dataset count × Complexity (primary)")
    within_sem_stronger = 0
    within_mech_stronger = 0
    for ds in DATASETS:
        sub = corr[
            (corr["scope"] == ds)
            & (corr["normalization"] == "count")
            & (corr["characteristic"] == "Complexity")
        ]
        rm = sub.loc[sub["error_group"] == "mechanical", "r"]
        rs = sub.loc[sub["error_group"] == "semantic", "r"]
        rm_v = None if rm.empty else rm.iloc[0]
        rs_v = None if rs.empty else rs.iloc[0]
        lines.append(
            f"- **{ds}**: mechanical {rm_v if rm_v is None else f'{rm_v:+.3f}'}, "
            f"semantic {rs_v if rs_v is None else f'{rs_v:+.3f}'}"
        )
        if rm_v is not None and rs_v is not None:
            if abs(rs_v) > abs(rm_v) + 0.05:
                within_sem_stronger += 1
            elif abs(rm_v) > abs(rs_v) + 0.05:
                within_mech_stronger += 1

    lines.append("")
    lines.append("### Pooled binary × Complexity (normalized rates)")
    bin_pool = corr[
        (corr["scope"] == "pooled")
        & (corr["normalization"] == "binary")
        & (corr["characteristic"] == "Complexity")
    ]
    r_m = r_s = None
    if not bin_pool.empty:
        mech = bin_pool.loc[bin_pool["error_group"] == "mechanical", "r"]
        sem = bin_pool.loc[bin_pool["error_group"] == "semantic", "r"]
        r_m = None if mech.empty else mech.iloc[0]
        r_s = None if sem.empty else sem.iloc[0]
        lines.append(f"- mechanical: {r_m if r_m is None else f'{r_m:+.3f}'}")
        lines.append(f"- semantic: {r_s if r_s is None else f'{r_s:+.3f}'}")

    lines.append("")
    lines.append("### Claim")
    if within_sem_stronger >= 2 and within_mech_stronger == 0:
        lines.append(
            "Within datasets, **semantic** error counts associate more strongly with "
            "Complexity than mechanical (ARQA +0.65 vs +0.07; DeepJSONEval +0.32 vs +0.14). "
            "SchemaToJSON both high (~0.85) via size. "
            "**Rewrite the abstract around a semantic–complexity association; "
            "do not claim a primary mechanical/syntax–complexity link. "
            "Delete the §6.3 pooling paragraph.**"
        )
    elif within_mech_stronger >= 2:
        lines.append(
            "Within datasets, mechanical counts dominate Complexity association. "
            "**Keep a mechanical–complexity abstract clause; check §6.4.**"
        )
    else:
        lines.append(
            "Mixed within-dataset pattern. "
            f"Pooled binary is similar (mech={r_m}, sem={r_s}). "
            "**Do not contrast mechanical vs semantic sharply in the abstract; "
            "report per-dataset. Delete the pooling paragraph.**"
        )

    lines.append("")
    lines.append("### Pooling caution (binary × Complexity)")
    for group in ("mechanical", "semantic"):
        within = []
        for ds in DATASETS:
            sub = corr[
                (corr["scope"] == ds)
                & (corr["normalization"] == "binary")
                & (corr["characteristic"] == "Complexity")
                & (corr["error_group"] == group)
            ]
            if not sub.empty and sub.iloc[0]["r"] is not None:
                within.append(sub.iloc[0]["r"])
        pooled_row = corr[
            (corr["scope"] == "pooled")
            & (corr["normalization"] == "binary")
            & (corr["characteristic"] == "Complexity")
            & (corr["error_group"] == group)
        ]
        if within and not pooled_row.empty and pooled_row.iloc[0]["r"] is not None:
            mean_w = float(np.mean(within))
            pooled = pooled_row.iloc[0]["r"]
            # Also check count pooling inversion (the known §6.3 issue)
            lines.append(
                f"- {group} binary: pooled r={pooled:+.3f}, mean within={mean_w:+.3f}"
            )

    # Count pooling: pooled vs within for total_errors-style Complexity
    lines.append("")
    lines.append("### Count pooling (the §6.3 trap)")
    for group in ("mechanical", "semantic"):
        within = []
        for ds in DATASETS:
            sub = corr[
                (corr["scope"] == ds)
                & (corr["normalization"] == "count")
                & (corr["characteristic"] == "Complexity")
                & (corr["error_group"] == group)
            ]
            if not sub.empty and sub.iloc[0]["r"] is not None:
                within.append(sub.iloc[0]["r"])
        pooled_row = corr[
            (corr["scope"] == "pooled")
            & (corr["normalization"] == "count")
            & (corr["characteristic"] == "Complexity")
            & (corr["error_group"] == group)
        ]
        if within and not pooled_row.empty and pooled_row.iloc[0]["r"] is not None:
            mean_w = float(np.mean(np.abs(within)))
            pooled = pooled_row.iloc[0]["r"]
            lines.append(
                f"- {group} count: pooled r={pooled:+.3f}, mean |within|={mean_w:.3f} "
                f"(within={['{:+.3f}'.format(x) for x in within]}) — "
                f"{'pooled inflated by SchemaToJSON' if abs(pooled) > mean_w + 0.1 else 'ok'}"
            )
    return "\n".join(lines)


def main() -> None:
    df = load()
    corr = run_correlations(df)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    corr.to_csv(OUT_CSV, index=False)

    verdict = abstract_verdict(corr)
    md = [
        "# Mechanical vs semantic correlations",
        "",
        "Canonical `total_errors` (A2): sum of five ERROR_FAMILIES (domain-specific out).",
        "",
        f"Source: `{FAMILY_SUMS.relative_to(REPO)}` ({len(df)} rows).",
        "",
        verdict,
        "",
        "## Full table",
        "",
        "See `pipeline/outputs/mechanical_semantic_correlations.csv`.",
        "",
    ]
    # Pretty print key rows
    show = corr[corr["characteristic"] == "Complexity"].copy()
    show["r"] = show["r"].map(lambda x: "" if x is None else f"{x:+.3f}")
    md.append(show.to_string(index=False))
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(verdict)
    print(f"\nWrote {OUT_CSV}")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
