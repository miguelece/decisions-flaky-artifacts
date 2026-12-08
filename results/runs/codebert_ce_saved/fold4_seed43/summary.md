| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.119 | 0.062 | 0.0323 | -0.0135 | -0.044 | 0.0016 | 0.026 [-0.069, 0.210] | -0.031 [-0.157, 0.132] |
| codebert_ce_saved / ts | 0.119 | 0.062 | 0.0231 | 0.0031 | -0.057 | 0.0016 |  |  |
| codebert_ce_saved / platt | 0.119 | 0.000 | 0.0125 | -0.0066 | 0.032 | 0.0014 |  |  |
| codebert_ce_saved / platt_em | 0.119 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_ce_saved / known_prior | 0.119 | 0.073 | 0.0319 | -0.0140 | -0.039 | 0.0019 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
