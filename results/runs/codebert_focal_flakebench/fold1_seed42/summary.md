| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.052 | 0.000 | 0.2391 | 0.2391 | -1.825 | 0.0003 | -0.009 [-0.034, 0.021] | -0.021 [-0.093, 0.014] |
| codebert_focal_flakebench / ts | 0.052 | 0.000 | 0.0274 | 0.0039 | -0.064 | 0.0002 |  |  |
| codebert_focal_flakebench / platt | 0.052 | 0.000 | 0.0311 | 0.0058 | -0.086 | 0.0002 |  |  |
| codebert_focal_flakebench / platt_em | 0.052 | 0.020 | 0.0899 | 0.0767 | -0.731 | 0.0003 |  |  |
| codebert_focal_flakebench / known_prior | 0.052 | 0.000 | 0.0209 | -0.0209 | -0.009 | 0.0000 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
