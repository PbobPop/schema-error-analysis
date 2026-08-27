# Changelog of published numbers that move

Track every paper-facing value that changes as the analysis pipeline is repaired.

Format: `old → new` — location (table / figure / section)

## Phase 1 — family_sums concatenation

Root cause: object-dtype member columns made `DataFrame.sum(axis=1)` concatenate digit strings.
`family_sums.csv` regenerated (15,552 → **15,576** rows).

Example row-level magnitude collapse (feeds Figures 7–12 box/forest plots):

| quantity | old (concat) | new (numeric sum) | appears in |
|---|---|---|---|
| Schema_Error_sum (sample ARQA row `2202f19313`) | 4000 | 4 | Fig 7–12 family components / total_errors |
| Content_sum (same row) | 10200 (typical concat) | 12 | same |
| typical plot `total_errors` median scale | ~10³–10⁵ | tens–hundreds | Figures 7–12 box plots |

Row count: **15,552 → 15,576** — now matches combined error CSV (Phase 4 will explain the prior −24).

## Phase 2 — correlations

Per-dataset Pearson correlations of characteristic family sums vs family-sum
`total_errors` (Figures 7–9). Corrected after Phase 1. Values marked
**(newly pinned)** were not in the brief’s verified set.

| dataset | family | published | corrected | flags |
|---|---|---|---|---|
| ARQA | Structural | +0.68 | **+0.692** | crosses neither 0.7 |
| ARQA | Complexity | — | **+0.583** (newly pinned) | crosses 0.5 |
| ARQA | Value Types | — | **+0.096** (newly pinned) | |
| DeepJSONEval | Complexity | +0.13 | **+0.285** | |
| DeepJSONEval | Value Types | — | **+0.172** (newly pinned) | |
| DeepJSONEval | Structural | — | undefined (constant 0) | |
| SchemaToJSON | Complexity | +0.17 | **+0.886** | **crosses 0.3 / 0.5 / 0.7**; large revision |
| SchemaToJSON | Value Types | — | **+0.874** (newly pinned) | crosses 0.7 |
| SchemaToJSON | Structural | — | undefined (constant 0) | |

Pooled matrix (Figure 6 analogue, all datasets):

| family | pooled r | vs mean \|within\| | note |
|---|---|---|---|
| Complexity | **+0.893** | pooled larger | |
| Value Types | **+0.551** | pooled larger | |
| Structural | **−0.209** | within larger (ARQA +0.692) | **sign flip vs within-ARQA** |
| Table Features | **+0.884** | — | |
| Schema Features | **−0.143** | — | |

Paper claim about pooled vs within is under revision; no direction asserted in tests.

## Phase 3 — Table 2 / total_errors

**A2 resolved:** Table 2 now uses family-sum `total_errors` (domain-specific out).

| cell | old (raw incl. domain-specific) | new (canonical family-sum) | notes |
|---|---|---|---|
| ARQA × few_shot | 27.1 | **23.0** | |
| ARQA × nl_to_format | 28.0 | **23.2** | |
| ARQA × zero_shot | 28.0 | **23.6** | |
| DeepJSONEval × few_shot | 20.1 | **16.4** | |
| DeepJSONEval × nl_to_format | 8.9 | **7.6** | |
| DeepJSONEval × zero_shot | 7.2 | **6.2** | |
| SchemaToJSON × few_shot | 352.2 | **343.0** | |
| SchemaToJSON × nl_to_format | 266.0 | **260.0** | |
| SchemaToJSON × zero_shot | 319.7 | **311.5** | |

§5.3 should say: leaf counts in the five families are summed to `total_errors`;
rates are `1{total_errors>0}`. Do not claim Table 2 is binarized.

## Mechanical / semantic (abstract)

See `reports/mechanical_semantic_correlation.md`.

| analysis | mechanical × Complexity | semantic × Complexity |
|---|---|---|
| Pooled **binary** (normalized) | +0.120 | +0.137 |
| Pooled **count** (confounded by STJ size) | +0.877 | +0.868 |
| DeepJSONEval binary | +0.107 | **+0.274** |

**Abstract:** do not contrast mechanical vs semantic sharply on Complexity
(binary pooled nearly equal). Prefer per-dataset claims; delete the pooling
paragraph that inverts under corrected sums.

## Phase 4 — instance / row counts

| quantity | old | new | notes |
|---|---|---|---|
| ARQA instances | 533 (merged/family_sums) / paper 535 | **535** | `76938134e1`, `08554587e5` repaired from `7.69E+08` / `8.55E+11` |
| Total analysis rows | 15,552 | **15,576** | matches combined; paper's 15,576 was correct |
| `full_merged_...` rows | 9,552 (ARQA+DJE only) | **15,576** (all three datasets) | SchemaToJSON restored |

## Phase 2 — correlations (re-check after Phase 4)

ARQA Structural pin **+0.692** still holds after repairing the 24 rows (chars restored).

## Phase 8 — figures

Regenerated under `pipeline/outputs/visualizations/`:
- `forest_plots/{ARQA,DeepJSONEval,SchemaToJSON}_forest_plot.png`
- `boxplots_pretty_final/{ARQA,DeepJSONEval,SchemaToJSON}_boxplot.png`
- `heatmaps/*_characteristic_heatmap.png` (still driven by stub per-run
  `error_analysis.csv` files with ~5 rows — **not** the corrected family_sums;
  Figures 7–9 from forest_plot are the authoritative corrected correlations)

Box-plot medians now fall in tens–hundreds (not 10³–10⁵).
