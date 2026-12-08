| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.100 | 0.000 | 0.0309 | -0.0309 | -0.018 | 0.0010 | 0.039 [-0.026, 0.227] | 0.027 [-0.042, 0.212] |
| codebert_ce_sixway_xrf / ts | 0.101 | 0.000 | 0.0080 | -0.0061 | 0.016 | 0.0012 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.102 | 0.085 | 0.0253 | -0.0029 | -0.050 | 0.0019 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.099 | 0.088 | 0.1053 | 0.1047 | -0.421 | 0.0018 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.223 | 0.983 | 0.353 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
