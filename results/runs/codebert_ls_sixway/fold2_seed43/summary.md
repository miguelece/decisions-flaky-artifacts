| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.066 | 0.078 | 0.0443 | 0.0441 | -0.204 | 0.0008 | -0.018 [-0.043, 0.079] | -0.073 [-0.153, 0.016] |
| codebert_ls_sixway / ts | 0.066 | 0.078 | 0.0199 | -0.0004 | -0.168 | 0.0014 |  |  |
| codebert_ls_sixway / bcts | 0.075 | 0.102 | 0.0215 | 0.0015 | -0.193 | 0.0014 |  |  |
| codebert_ls_sixway / bcts_em | 0.060 | 0.105 | 0.0682 | 0.0673 | -0.440 | 0.0014 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.192 | 0.978 | 0.171 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.192 | 0.978 | 0.171 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.189 | 0.979 | 0.154 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.202 | 0.977 | 0.233 | 0.000 | 0.000 | 0.000 | 0.000 |
