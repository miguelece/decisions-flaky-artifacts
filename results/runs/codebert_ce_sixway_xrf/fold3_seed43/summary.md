| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.202 | 0.000 | 0.0290 | -0.0290 | -0.011 | 0.0002 | 0.101 [0.006, 0.222] | -0.021 [-0.193, 0.131] |
| codebert_ce_sixway_xrf / ts | 0.204 | 0.000 | 0.0065 | -0.0065 | 0.048 | 0.0022 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.206 | 0.000 | 0.0067 | -0.0064 | 0.060 | 0.0035 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.202 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
