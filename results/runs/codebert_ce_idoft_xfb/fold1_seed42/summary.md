| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_xfb / raw | 0.948 | 0.081 | 0.0860 | 0.0733 | 0.010 | 0.0089 | 0.052 [0.024, 0.092] | 0.051 [0.021, 0.093] |
| codebert_ce_idoft_xfb / ts | 0.948 | 0.081 | 0.0484 | -0.0113 | 0.077 | 0.0126 |  |  |
| codebert_ce_idoft_xfb / platt | 0.948 | 0.000 | 0.0417 | 0.0181 | 0.040 | 0.0073 |  |  |
| codebert_ce_idoft_xfb / platt_em | 0.948 | 0.000 | 0.5185 | -0.5183 | -2.139 | 0.0121 |  |  |
| codebert_ce_idoft_xfb / known_prior | 0.948 | 0.081 | 0.0890 | 0.0824 | -0.001 | 0.0064 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
