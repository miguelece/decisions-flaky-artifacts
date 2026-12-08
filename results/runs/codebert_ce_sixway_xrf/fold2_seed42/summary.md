| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.078 | 0.072 | 0.0398 | -0.0176 | -0.185 | 0.0008 | -0.006 [-0.031, 0.071] | -0.061 [-0.151, 0.018] |
| codebert_ce_sixway_xrf / ts | 0.078 | 0.059 | 0.0295 | 0.0050 | -0.227 | 0.0014 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.082 | 0.072 | 0.0250 | -0.0005 | -0.122 | 0.0013 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.082 | 0.044 | 0.0697 | 0.0697 | -0.401 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.975 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
