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

_(populated after Phase 2)_

## Phase 3 — Table 2 / total_errors

_(populated after Phase 3)_

## Phase 4 — instance / row counts

_(populated after Phase 4)_
