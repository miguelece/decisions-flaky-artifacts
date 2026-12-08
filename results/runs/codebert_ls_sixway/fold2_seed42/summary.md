| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.064 | 0.045 | 0.0568 | 0.0565 | -0.335 | 0.0005 | -0.020 [-0.043, 0.028] | -0.075 [-0.163, -0.009] |
| codebert_ls_sixway / ts | 0.064 | 0.046 | 0.0235 | 0.0026 | -0.275 | 0.0008 |  |  |
| codebert_ls_sixway / bcts | 0.071 | 0.042 | 0.0235 | 0.0035 | -0.304 | 0.0005 |  |  |
| codebert_ls_sixway / bcts_em | 0.060 | 0.055 | 0.1183 | 0.1179 | -0.749 | 0.0009 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.179 | 0.977 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.179 | 0.977 | 0.098 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.179 | 0.977 | 0.095 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.188 | 0.973 | 0.105 | 0.049 | 0.000 | 0.000 | 0.000 |
