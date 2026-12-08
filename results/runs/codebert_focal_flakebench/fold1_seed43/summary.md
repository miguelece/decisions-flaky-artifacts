| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.067 | 0.110 | 0.1928 | 0.1928 | -1.175 | 0.0007 | 0.006 [-0.026, 0.086] | -0.006 [-0.084, 0.074] |
| codebert_focal_flakebench / ts | 0.067 | 0.110 | 0.0356 | 0.0036 | -0.208 | 0.0018 |  |  |
| codebert_focal_flakebench / platt | 0.067 | 0.012 | 0.0293 | -0.0034 | -0.093 | 0.0014 |  |  |
| codebert_focal_flakebench / platt_em | 0.067 | -0.016 | 0.0296 | -0.0107 | -0.063 | 0.0016 |  |  |
| codebert_focal_flakebench / known_prior | 0.067 | 0.000 | 0.0240 | -0.0240 | -0.011 | 0.0000 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
