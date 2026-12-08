| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.044 | 0.052 | 0.1113 | 0.0589 | -2.092 | 0.0004 | -0.018 [-0.062, 0.064] | -0.030 [-0.087, 0.037] |
| codebert_ce_balanced / ts | 0.044 | 0.052 | 0.1207 | 0.1207 | -1.630 | 0.0005 |  |  |
| codebert_ce_balanced / platt | 0.044 | 0.000 | 0.0167 | -0.0060 | -0.017 | 0.0001 |  |  |
| codebert_ce_balanced / platt_em | 0.044 | 0.000 | 0.0352 | -0.0352 | -0.037 | 0.0000 |  |  |
| codebert_ce_balanced / known_prior | 0.044 | 0.039 | 0.0729 | 0.0146 | -0.870 | 0.0005 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
