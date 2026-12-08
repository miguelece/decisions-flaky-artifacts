| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_comments / raw | 0.953 | 0.000 | 0.0924 | 0.0924 | 0.028 | 0.0153 | 0.085 [0.037, 0.137] | 0.096 [0.041, 0.154] |
| codebert_ce_idoft_comments / ts | 0.953 | 0.000 | 0.0455 | 0.0046 | 0.116 | 0.0168 |  |  |
| codebert_ce_idoft_comments / platt | 0.953 | 0.289 | 0.0286 | -0.0241 | 0.127 | 0.0180 |  |  |
| codebert_ce_idoft_comments / platt_em | 0.953 | 0.314 | 0.1068 | -0.1068 | 0.011 | 0.0172 |  |  |
| codebert_ce_idoft_comments / known_prior | 0.953 | 0.000 | 0.0960 | 0.0960 | 0.018 | 0.0145 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
