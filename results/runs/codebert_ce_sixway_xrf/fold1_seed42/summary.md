| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.096 | 0.000 | 0.0296 | -0.0296 | -0.009 | 0.0011 | 0.035 [-0.036, 0.231] | 0.023 [-0.049, 0.213] |
| codebert_ce_sixway_xrf / ts | 0.097 | 0.000 | 0.0138 | -0.0073 | 0.011 | 0.0017 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.100 | 0.202 | 0.0230 | -0.0054 | -0.026 | 0.0017 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.099 | 0.000 | 0.0166 | -0.0090 | 0.009 | 0.0017 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
