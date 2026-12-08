| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.208 | 0.000 | 0.0242 | -0.0242 | -0.009 | 0.0000 | 0.107 [0.015, 0.236] | -0.016 [-0.191, 0.129] |
| codebert_ce_sixway_xrf / ts | 0.208 | 0.000 | 0.0052 | -0.0052 | 0.022 | 0.0000 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.213 | 0.000 | 0.0076 | -0.0073 | 0.063 | 0.0025 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.223 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
