| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_saved / raw | 0.092 | 0.000 | 0.0314 | -0.0314 | -0.029 | 0.0000 | 0.008 [-0.007, 0.062] | -0.047 [-0.149, 0.031] |
| codebert_ce_saved / ts | 0.092 | 0.000 | 0.0073 | -0.0058 | 0.004 | 0.0000 |  |  |
| codebert_ce_saved / platt | 0.092 | -0.000 | 0.0210 | 0.0055 | -0.274 | 0.0017 |  |  |
| codebert_ce_saved / platt_em | 0.092 | 0.086 | 0.0604 | 0.0602 | -0.459 | 0.0021 |  |  |
| codebert_ce_saved / known_prior | 0.092 | 0.000 | 0.0315 | -0.0315 | -0.029 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
