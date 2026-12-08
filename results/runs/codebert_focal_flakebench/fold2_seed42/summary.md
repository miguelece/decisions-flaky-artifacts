| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.106 | 0.028 | 0.2456 | 0.2456 | -2.039 | 0.0014 | 0.021 [-0.009, 0.099] | -0.033 [-0.147, 0.066] |
| codebert_focal_flakebench / ts | 0.106 | 0.028 | 0.0505 | 0.0331 | -0.204 | 0.0016 |  |  |
| codebert_focal_flakebench / platt | 0.106 | 0.000 | 0.0037 | -0.0027 | 0.032 | 0.0006 |  |  |
| codebert_focal_flakebench / platt_em | 0.106 | 0.000 | 0.0554 | 0.0554 | -0.156 | 0.0016 |  |  |
| codebert_focal_flakebench / known_prior | 0.106 | 0.000 | 0.0192 | -0.0192 | 0.003 | 0.0000 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
