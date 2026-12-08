| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.103 | 0.000 | 0.0313 | 0.0257 | -0.004 | 0.0007 | 0.018 [-0.001, 0.081] | -0.036 [-0.125, 0.042] |
| codebert_ls / ts | 0.103 | 0.000 | 0.0067 | -0.0067 | 0.010 | 0.0000 |  |  |
| codebert_ls / platt | 0.103 | 0.092 | 0.0220 | 0.0023 | -0.153 | 0.0014 |  |  |
| codebert_ls / platt_em | 0.103 | 0.101 | 0.0339 | 0.0338 | -0.277 | 0.0017 |  |  |
| codebert_ls / known_prior | 0.103 | 0.000 | 0.0308 | 0.0244 | -0.002 | 0.0007 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
