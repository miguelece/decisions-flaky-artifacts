| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.117 | 0.000 | 0.0254 | -0.0254 | -0.004 | 0.0000 | 0.033 [-0.009, 0.106] | -0.022 [-0.158, 0.081] |
| codebert_ce / ts | 0.117 | 0.000 | 0.0062 | -0.0062 | 0.027 | 0.0010 |  |  |
| codebert_ce / platt | 0.117 | 0.000 | 0.0038 | -0.0030 | 0.037 | 0.0011 |  |  |
| codebert_ce / platt_em | 0.117 | 0.000 | 0.0362 | 0.0362 | -0.060 | 0.0012 |  |  |
| codebert_ce / known_prior | 0.117 | 0.000 | 0.0256 | -0.0256 | -0.005 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
