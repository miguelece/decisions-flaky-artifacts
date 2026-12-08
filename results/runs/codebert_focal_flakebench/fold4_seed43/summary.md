| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.106 | 0.124 | 0.1173 | 0.1173 | -0.693 | 0.0014 | 0.013 [-0.064, 0.159] | -0.043 [-0.159, 0.091] |
| codebert_focal_flakebench / ts | 0.106 | 0.124 | 0.0545 | 0.0545 | -0.497 | 0.0016 |  |  |
| codebert_focal_flakebench / platt | 0.106 | 0.000 | 0.0093 | -0.0063 | 0.025 | 0.0010 |  |  |
| codebert_focal_flakebench / platt_em | 0.106 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_focal_flakebench / known_prior | 0.106 | 0.000 | 0.0252 | -0.0246 | 0.003 | 0.0006 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
