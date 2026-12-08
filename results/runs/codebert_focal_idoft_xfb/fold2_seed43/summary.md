| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.938 | 0.217 | 0.4099 | -0.4099 | -1.258 | 0.0130 | 0.047 [0.018, 0.091] | 0.070 [0.013, 0.128] |
| codebert_focal_idoft_xfb / ts | 0.938 | 0.217 | 0.3542 | -0.3542 | -1.007 | 0.0000 |  |  |
| codebert_focal_idoft_xfb / platt | 0.938 | 0.127 | 0.0251 | 0.0163 | 0.082 | 0.0092 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.938 | 0.000 | 0.1329 | 0.1329 | -0.123 | 0.0019 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.938 | 0.095 | 0.0448 | -0.0448 | 0.070 | 0.0096 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
