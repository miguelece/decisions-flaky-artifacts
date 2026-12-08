| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.135 | 0.081 | 0.0260 | -0.0234 | 0.016 | 0.0014 | 0.042 [-0.063, 0.188] | -0.014 [-0.155, 0.115] |
| codebert_ce / ts | 0.135 | 0.081 | 0.0123 | -0.0043 | 0.031 | 0.0014 |  |  |
| codebert_ce / platt | 0.135 | 0.000 | 0.0104 | -0.0054 | 0.036 | 0.0012 |  |  |
| codebert_ce / platt_em | 0.135 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ce / known_prior | 0.135 | 0.081 | 0.0257 | -0.0237 | 0.016 | 0.0011 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
