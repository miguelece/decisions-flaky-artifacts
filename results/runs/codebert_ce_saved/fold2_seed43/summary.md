| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.094 | 0.000 | 0.0310 | -0.0294 | -0.018 | 0.0000 | 0.010 [-0.009, 0.098] | -0.045 [-0.152, 0.062] |
| codebert_ce_saved / ts | 0.094 | 0.000 | 0.0099 | -0.0070 | 0.020 | 0.0009 |  |  |
| codebert_ce_saved / platt | 0.094 | -0.009 | 0.0161 | -0.0015 | -0.038 | 0.0020 |  |  |
| codebert_ce_saved / platt_em | 0.094 | 0.026 | 0.0236 | 0.0236 | -0.145 | 0.0018 |  |  |
| codebert_ce_saved / known_prior | 0.094 | 0.000 | 0.0310 | -0.0295 | -0.018 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
