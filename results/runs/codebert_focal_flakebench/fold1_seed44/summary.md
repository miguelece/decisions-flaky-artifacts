| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.096 | 0.094 | 0.1748 | 0.1745 | -1.105 | 0.0011 | 0.035 [-0.027, 0.227] | 0.022 [-0.047, 0.203] |
| codebert_focal_flakebench / ts | 0.096 | 0.094 | 0.0526 | 0.0235 | -0.386 | 0.0014 |  |  |
| codebert_focal_flakebench / platt | 0.096 | 0.080 | 0.0256 | -0.0012 | -0.049 | 0.0011 |  |  |
| codebert_focal_flakebench / platt_em | 0.096 | 0.108 | 0.0267 | 0.0026 | -0.066 | 0.0013 |  |  |
| codebert_focal_flakebench / known_prior | 0.096 | 0.000 | 0.0246 | -0.0246 | -0.009 | 0.0002 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
