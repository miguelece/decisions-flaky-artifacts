| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.052 | 0.039 | 0.0544 | 0.0537 | -0.393 | 0.0004 | -0.032 [-0.053, 0.020] | -0.087 [-0.173, -0.021] |
| codebert_ls_sixway / ts | 0.052 | 0.040 | 0.0246 | 0.0049 | -0.355 | 0.0004 |  |  |
| codebert_ls_sixway / bcts | 0.066 | 0.030 | 0.0287 | 0.0096 | -0.493 | 0.0006 |  |  |
| codebert_ls_sixway / bcts_em | 0.063 | 0.052 | 0.1037 | 0.1037 | -0.803 | 0.0008 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.180 | 0.976 | 0.105 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.180 | 0.976 | 0.105 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.177 | 0.974 | 0.089 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.184 | 0.972 | 0.133 | 0.000 | 0.000 | 0.000 | 0.000 |
