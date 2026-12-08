| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.134 | 0.091 | 0.0280 | -0.0209 | -0.014 | 0.0011 | 0.042 [-0.041, 0.189] | -0.015 [-0.125, 0.122] |
| codebert_ce_sixway_xrf / ts | 0.134 | 0.088 | 0.0192 | -0.0060 | -0.013 | 0.0016 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.136 | 0.064 | 0.0138 | -0.0077 | 0.030 | 0.0016 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.138 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
