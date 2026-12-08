| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.054 | 0.034 | 0.0254 | 0.0250 | -0.046 | 0.0006 | -0.007 [-0.041, 0.060] | -0.020 [-0.088, 0.042] |
| codebert_ls / ts | 0.054 | 0.034 | 0.0112 | -0.0047 | -0.034 | 0.0003 |  |  |
| codebert_ls / platt | 0.054 | 0.055 | 0.0153 | -0.0017 | -0.101 | 0.0004 |  |  |
| codebert_ls / platt_em | 0.054 | 0.055 | 0.0153 | -0.0014 | -0.102 | 0.0004 |  |  |
| codebert_ls / known_prior | 0.054 | 0.034 | 0.0288 | 0.0288 | -0.055 | 0.0003 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
