# Decisions required (do not resolve in code)

Judgement calls for the paper authors. Each item lists options and impact.
**No choice is made here.**

## Phase 3 — Which `total_errors` definition should the paper use?

Three incompatible definitions exist:

| Source | Definition | ARQA mean (approx) | Used by |
|---|---|---|---|
| A. `full_error_analysis_binary.csv` | Global binary 0/1 per response | ~1.0 | §5.3 narrative |
| B. `full_merged_...` / combined `total_errors` | Sum of positive raw leaf counts (incl. domain-specific) | ~28 (ARQA) | **Table 2** |
| C. `family_sums` figure path | Sum of five error-family sums (excludes domain-specific + orphans) | lower than B | Figures 7–12 |

**SchemaToJSON Table 2 provenance:** method means of raw `total_errors` in
`full error analysis - combined_full_error_analysis.csv`
→ few_shot 352.2, nl_to_format 266.0, zero_shot 319.7.
Not derivable from `full_merged_characteristics_and_errors.csv` (no SchemaToJSON).

**ARQA few-shot:** source mean rounds to **27.2**; paper prints **27.1** (stale or alternate rounding).

Options:
1. Standardize the paper on **raw** (B) — rewrite §5.3; keep Table 2.
2. Standardize on **binary** (A) — regenerate Table 2 (means collapse toward 0–1).
3. Standardize on **family-sum** (C) — regenerate Table 2; domain-specific errors disappear from totals.
4. Keep mixed definitions but label each table/figure explicitly.

Canonical helpers live in `scripts/total_errors.py` with required
`include_domain_specific: bool` (no default).

## Phase 5 — Taxonomy mismatches (code vs paper Table 9)

Listed after Phase 5 tests enumerate divergences.

## Phase 6 — `explanatory_text_count` semantics

Character-length/10 proxy feeding Contamination. Alternatives: binarize / exclude / keep.
