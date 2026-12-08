| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_xfb / raw | 0.951 | 0.000 | 0.0853 | 0.0847 | 0.015 | 0.0142 | 0.084 [0.038, 0.133] | 0.095 [0.042, 0.152] |
| codebert_ce_idoft_xfb / ts | 0.951 | 0.000 | 0.0531 | 0.0179 | 0.084 | 0.0158 |  |  |
| codebert_ce_idoft_xfb / platt | 0.951 | 0.115 | 0.0228 | 0.0099 | 0.128 | 0.0166 |  |  |
| codebert_ce_idoft_xfb / platt_em | 0.951 | 0.000 | 0.1271 | 0.1271 | -0.093 | 0.0033 |  |  |
| codebert_ce_idoft_xfb / known_prior | 0.951 | 0.000 | 0.0896 | 0.0890 | 0.005 | 0.0119 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
