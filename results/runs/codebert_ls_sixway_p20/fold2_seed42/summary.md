| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway_p20 / raw | 0.057 | 0.059 | 0.0528 | 0.0528 | -0.332 | 0.0006 | -0.027 [-0.062, 0.091] | -0.082 [-0.147, 0.009] |
| codebert_ls_sixway_p20 / ts | 0.057 | 0.060 | 0.0264 | 0.0032 | -0.275 | 0.0009 |  |  |
| codebert_ls_sixway_p20 / bcts | 0.062 | 0.062 | 0.0250 | 0.0026 | -0.267 | 0.0007 |  |  |
| codebert_ls_sixway_p20 / bcts_em | 0.055 | 0.078 | 0.0535 | 0.0530 | -0.451 | 0.0009 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.180 | 0.977 | 0.105 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.180 | 0.977 | 0.105 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.187 | 0.977 | 0.146 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.169 | 0.975 | 0.000 | 0.041 | 0.000 | 0.000 | 0.000 |
