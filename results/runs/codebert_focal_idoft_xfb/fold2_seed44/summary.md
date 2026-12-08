| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.946 | 0.345 | 0.2515 | -0.2515 | -0.354 | 0.0229 | 0.055 [0.021, 0.114] | 0.078 [0.018, 0.136] |
| codebert_focal_idoft_xfb / ts | 0.946 | 0.345 | 0.1907 | -0.1907 | -0.216 | 0.0229 |  |  |
| codebert_focal_idoft_xfb / platt | 0.946 | 0.350 | 0.0384 | 0.0265 | 0.159 | 0.0237 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.946 | 0.264 | 0.0860 | 0.0830 | 0.092 | 0.0218 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.946 | 0.293 | 0.0403 | 0.0235 | 0.155 | 0.0243 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
