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
Not derivable from the old `full_merged_...` (no SchemaToJSON). After Phase 4
the regenerated merged file includes SchemaToJSON and can reproduce these.

**ARQA few-shot:** with all **535** instances the mean rounds to **27.1** (matches
paper). The **27.2** figure came from the 533-instance sci-notation artefact.

Options:
1. Standardize the paper on **raw** (B) — rewrite §5.3; keep Table 2.
2. Standardize on **binary** (A) — regenerate Table 2 (means collapse toward 0–1).
3. Standardize on **family-sum** (C) — regenerate Table 2; domain-specific errors disappear from totals.
4. Keep mixed definitions but label each table/figure explicitly.

Canonical helpers: `scripts/total_errors.py` (`include_domain_specific` required, no default).

---

## Phase 5 — Taxonomy mismatches (code vs paper Table 9)

Divergences enumerated by `tests/test_phase5_taxonomy.py`
(`test_family_membership_matches_paper`, xfail):

| Leaf | Code | Paper (fixture) | Options |
|---|---|---|---|
| `different_language_count` | **Content** | **Contamination** (§3.3) | Move in code / change paper / keep both labeled |
| `python_code_count` | orphan (listed `INTENTIONALLY_EXCLUDED`); binary rename `python_code_wrapping_count` | Contamination as wrapping | Assign family + unify name / exclude from totals |
| `wrong_nesting_depth_count` | absent from `ERROR_FAMILIES` | Schema_Error | Add to family / drop from Table 9 |
| `wrong_field_names_count` | computed then dropped | Schema_Error (fixture) | Add / exclude intentionally |
| `trailing_commas_count` | computed then dropped | Syntax (fixture) | Add / exclude |
| `unescaped_quotes_count` | computed then dropped | Syntax (fixture) | Add / exclude |

Do **not** change detector detection logic until authors choose.

---

## Phase 6 — `explanatory_text_count` semantics

`_detect_explanatory_text` returns `(len(raw) - len(cleaned)) // 10` — a
character-length proxy, not a count of explanatory spans. It feeds Contamination
and therefore family-sum `total_errors`.

Measured on repaired combined CSV:

| Alternative | Mean Contamination (markdown + explanatory) |
|---|---|
| **Keep** (current) | ~1.295 |
| **Binarize** explanatory (`>0 → 1`) | ~1.157 |
| **Exclude** explanatory | ~0.681 |

Explanatory share of Contamination volume: **~47.4%**.

`_detect_repetition` counts word types (≥4 chars, frequency >2) in
`json.dumps(parsed)` vs gold, differenced, thresholded at diff > 2 — not
repetition *loops*.

`_clean_raw` strips ```` ```json ```` / ```` ```python ```` fences then takes the
greedy first-`{`-to-last-`}` (or `[`…`]`) span; identical for all prompting
methods.

**NL→format “separation module” (§5.2):** exists as
`Generator._parse_nl_to_format_response` in `pipeline/src/generation.py`
(PART1/PART2 parsing). It is **not** a separate model call / generation stage —
prompt asks for two parts in one response, then a parser splits them. If the
Limitations paragraph assumes a distinct second-pass formatter, that claim is
overstated relative to the code.

---

## Phase 7 — `complexity_score`

Not defined anywhere in the repo. Tables 4–5 stratification / quartile edges
(120, 240, 543, 1444) cannot be reproduced. Figure scripts use `Complexity_sum`.

Options: define and implement `complexity_score`; or rewrite tables to use
`Complexity_sum`; or recover the definition from author notes outside the repo.
