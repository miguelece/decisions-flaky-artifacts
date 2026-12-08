| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway_p20 / raw | 0.067 | 0.073 | 0.0519 | 0.0512 | -0.351 | 0.0009 | -0.018 [-0.051, 0.080] | -0.073 [-0.145, 0.008] |
| codebert_ls_sixway_p20 / ts | 0.066 | 0.059 | 0.0240 | 0.0045 | -0.313 | 0.0007 |  |  |
| codebert_ls_sixway_p20 / bcts | 0.073 | 0.078 | 0.0248 | 0.0049 | -0.317 | 0.0013 |  |  |
| codebert_ls_sixway_p20 / bcts_em | 0.070 | 0.081 | 0.0367 | 0.0361 | -0.437 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.187 | 0.977 | 0.143 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.187 | 0.977 | 0.143 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.190 | 0.976 | 0.163 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.193 | 0.974 | 0.185 | 0.000 | 0.000 | 0.000 | 0.000 |
