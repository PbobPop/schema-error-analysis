# Decisions required (do not resolve in code)

Judgement calls for the paper authors. Each item lists options and impact.
Resolved items are marked **RESOLVED**.

## A2 — `total_errors` definition — **RESOLVED**

**Choice:** canonical `total_errors` = sum of the five `ERROR_FAMILIES` member
leaves (equivalently, sum of the five `*_sum` columns in `family_sums.csv`).

| Rule | Value |
|---|---|
| Domain-specific leaves (`arqa_*`, `schematojson_*`/`s2j_*`, `deepjson_*`/`dj_*`) | **OUT** |
| `INTENTIONALLY_EXCLUDED` orphans | **OUT** until A6 |
| §5.3 “binarized” language | means `1{total_errors > 0}` derived from this count, not a separate leaf definition |
| Table 2 | recomputed from this definition (see CHANGELOG_NUMBERS.md) |

Helpers: `scripts/total_errors.py` (`canonical_total_errors`, `add_canonical_total_errors`).

## A3 — Canonical merged CSV — **RESOLVED**

`pipeline/outputs/full_merged_characteristics_and_errors.csv` regenerated with
all three datasets (**15,576** rows). SchemaToJSON Table 2 no longer needs a
side channel.

---

## A5 — `explanatory_text_count` semantics — still open

`_detect_explanatory_text` returns `(len(raw) - len(cleaned)) // 10`.
Alternatives: binarize / exclude / keep. Measured share of Contamination volume ≈47%.

## A6 — Taxonomy mismatches (code vs paper Table 9) — still open

See Phase 5 xfail test. Do not change detector detection logic until chosen.

## A9 — `complexity_score` — still open

Not in repo; figure scripts use `Complexity_sum`.
