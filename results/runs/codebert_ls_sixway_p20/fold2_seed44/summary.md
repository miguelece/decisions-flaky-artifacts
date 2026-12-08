| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway_p20 / raw | 0.057 | 0.070 | 0.0569 | 0.0569 | -0.425 | 0.0005 | -0.027 [-0.053, 0.047] | -0.082 [-0.169, -0.007] |
| codebert_ls_sixway_p20 / ts | 0.057 | 0.074 | 0.0247 | 0.0080 | -0.384 | 0.0004 |  |  |
| codebert_ls_sixway_p20 / bcts | 0.066 | 0.080 | 0.0229 | 0.0045 | -0.295 | 0.0007 |  |  |
| codebert_ls_sixway_p20 / bcts_em | 0.041 | 0.000 | 0.6528 | 0.6528 | -13.049 | 0.0004 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.192 | 0.976 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.192 | 0.976 | 0.174 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.189 | 0.977 | 0.160 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.002 | 0.000 | 0.000 | 0.000 | 0.000 | 0.010 | 0.000 |
