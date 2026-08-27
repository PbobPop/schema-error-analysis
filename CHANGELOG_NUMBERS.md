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

_(populated after Phase 3)_

## Phase 4 — instance / row counts

_(populated after Phase 4)_
