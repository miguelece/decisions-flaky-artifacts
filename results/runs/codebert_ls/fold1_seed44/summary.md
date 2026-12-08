| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.076 | 0.068 | 0.0271 | 0.0271 | -0.074 | 0.0005 | 0.015 [-0.030, 0.144] | 0.003 [-0.064, 0.128] |
| codebert_ls / ts | 0.076 | 0.068 | 0.0143 | -0.0021 | -0.063 | 0.0005 |  |  |
| codebert_ls / platt | 0.076 | 0.041 | 0.0174 | 0.0001 | -0.119 | 0.0004 |  |  |
| codebert_ls / platt_em | 0.076 | 0.033 | 0.0121 | 0.0121 | -0.148 | 0.0004 |  |  |
| codebert_ls / known_prior | 0.076 | 0.052 | 0.0310 | 0.0310 | -0.084 | 0.0005 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
