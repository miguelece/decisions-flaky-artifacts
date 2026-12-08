| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_comments / raw | 0.924 | 0.000 | 0.1039 | 0.1037 | -0.045 | 0.0052 | 0.032 [0.006, 0.082] | 0.055 [0.006, 0.103] |
| codebert_ce_idoft_comments / ts | 0.924 | 0.000 | 0.0485 | 0.0185 | 0.045 | 0.0079 |  |  |
| codebert_ce_idoft_comments / platt | 0.924 | 0.011 | 0.0421 | 0.0127 | 0.042 | 0.0074 |  |  |
| codebert_ce_idoft_comments / platt_em | 0.924 | 0.000 | 0.1078 | 0.1078 | -0.061 | 0.0044 |  |  |
| codebert_ce_idoft_comments / known_prior | 0.924 | 0.000 | 0.1073 | 0.1073 | -0.052 | 0.0054 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
