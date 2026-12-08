| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_xfb / raw | 0.939 | 0.113 | 0.1055 | 0.1055 | -0.025 | 0.0073 | 0.047 [0.024, 0.091] | 0.070 [0.024, 0.111] |
| codebert_ce_idoft_xfb / ts | 0.939 | 0.113 | 0.0336 | 0.0224 | 0.074 | 0.0102 |  |  |
| codebert_ce_idoft_xfb / platt | 0.939 | 0.190 | 0.0419 | 0.0153 | 0.079 | 0.0126 |  |  |
| codebert_ce_idoft_xfb / platt_em | 0.939 | 0.080 | 0.0983 | 0.0983 | -0.017 | 0.0081 |  |  |
| codebert_ce_idoft_xfb / known_prior | 0.939 | 0.080 | 0.1095 | 0.1088 | -0.033 | 0.0081 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
