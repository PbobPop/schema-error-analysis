# Mechanical vs semantic correlations

Canonical `total_errors` (A2): sum of five ERROR_FAMILIES (domain-specific out).

Source: `pipeline/outputs/family_sums.csv` (15576 rows).

## Abstract verdict

Normalization: `binary` = presence (rate); `count` = family-group sum.
Ceiling note: ARQA semantic presence ≈ 100%, so binary correlations there
are attenuated — prefer **within-dataset count** for ARQA claims.

### Within-dataset count × Complexity (primary)
- **ARQA**: mechanical +0.069, semantic +0.653
- **DeepJSONEval**: mechanical +0.145, semantic +0.325
- **SchemaToJSON**: mechanical +0.871, semantic +0.848

### Pooled binary × Complexity (normalized rates)
- mechanical: +0.120
- semantic: +0.137

### Claim
Within datasets, **semantic** error counts associate more strongly with Complexity than mechanical (ARQA +0.65 vs +0.07; DeepJSONEval +0.32 vs +0.14). SchemaToJSON both high (~0.85) via size. **Rewrite the abstract around a semantic–complexity association; do not claim a primary mechanical/syntax–complexity link. Delete the §6.3 pooling paragraph.**

### Pooling caution (binary × Complexity)
- mechanical binary: pooled r=+0.120, mean within=+0.086
- semantic binary: pooled r=+0.137, mean within=+0.113

### Count pooling (the §6.3 trap)
- mechanical count: pooled r=+0.877, mean |within|=0.362 (within=['+0.069', '+0.145', '+0.871']) — pooled inflated by SchemaToJSON
- semantic count: pooled r=+0.868, mean |within|=0.609 (within=['+0.653', '+0.325', '+0.848']) — pooled inflated by SchemaToJSON

## Full table

See `pipeline/outputs/mechanical_semantic_correlations.csv`.

       scope normalization error_group characteristic      r     n  error_mean  error_rate
      pooled         count  mechanical     Complexity +0.877 15576   80.864150    0.871983
      pooled         count    semantic     Complexity +0.868 15576   48.187853    0.912750
      pooled        binary  mechanical     Complexity +0.120 15576    0.871983    0.871983
      pooled        binary    semantic     Complexity +0.137 15576    0.912750    0.912750
        ARQA         count  mechanical     Complexity +0.069  6420    3.689720    0.932555
        ARQA         count    semantic     Complexity +0.653  6420   19.577259    0.999844
        ARQA        binary  mechanical     Complexity +0.035  6420    0.932555    0.932555
        ARQA        binary    semantic     Complexity +0.014  6420    0.999844    0.999844
DeepJSONEval         count  mechanical     Complexity +0.145  3156    2.917617    0.687262
DeepJSONEval         count    semantic     Complexity +0.325  3156    7.143219    0.632763
DeepJSONEval        binary  mechanical     Complexity +0.107  3156    0.687262    0.687262
DeepJSONEval        binary    semantic     Complexity +0.274  3156    0.632763    0.632763
SchemaToJSON         count  mechanical     Complexity +0.871  6000  204.440667    0.904333
SchemaToJSON         count    semantic     Complexity +0.848  6000  100.390667    0.966833
SchemaToJSON        binary  mechanical     Complexity +0.116  6000    0.904333    0.904333
SchemaToJSON        binary    semantic     Complexity +0.052  6000    0.966833    0.966833
