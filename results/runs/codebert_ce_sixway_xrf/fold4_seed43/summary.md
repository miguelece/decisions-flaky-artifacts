| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.162 | 0.000 | 0.0293 | -0.0293 | -0.015 | 0.0000 | 0.069 [-0.051, 0.242] | 0.013 [-0.137, 0.178] |
| codebert_ce_sixway_xrf / ts | 0.165 | 0.000 | 0.0041 | -0.0041 | 0.040 | 0.0013 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.171 | 0.081 | 0.0113 | -0.0059 | 0.063 | 0.0030 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.154 | 0.000 | 0.0114 | -0.0114 | 0.047 | 0.0017 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
