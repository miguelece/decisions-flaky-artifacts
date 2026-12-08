| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.269 | 0.000 | 0.0272 | -0.0272 | -0.004 | 0.0000 | 0.168 [0.038, 0.262] | 0.046 [-0.176, 0.188] |
| codebert_ce_sixway_xrf / ts | 0.267 | 0.000 | 0.0185 | -0.0042 | 0.055 | 0.0035 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.266 | 0.000 | 0.0116 | -0.0028 | 0.089 | 0.0032 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.262 | 0.119 | 0.0690 | 0.0675 | -0.077 | 0.0043 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
