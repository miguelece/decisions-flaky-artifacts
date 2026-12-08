| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.076 | 0.117 | 0.0325 | -0.0249 | -0.028 | 0.0008 | 0.015 [-0.039, 0.184] | 0.003 [-0.056, 0.166] |
| codebert_ce_sixway_xrf / ts | 0.076 | 0.095 | 0.0247 | -0.0032 | -0.064 | 0.0008 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.075 | 0.089 | 0.0286 | -0.0013 | -0.105 | 0.0009 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.075 | 0.074 | 0.0769 | 0.0769 | -0.340 | 0.0005 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.199 | 0.982 | 0.211 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.975 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
