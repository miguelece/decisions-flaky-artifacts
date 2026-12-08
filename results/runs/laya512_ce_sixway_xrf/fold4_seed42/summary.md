| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.183 | 0.000 | 0.0254 | -0.0254 | 0.001 | 0.0000 | 0.090 [-0.013, 0.270] | 0.034 [-0.093, 0.191] |
| laya512_ce_sixway_xrf / ts | 0.187 | 0.000 | 0.0140 | -0.0030 | 0.052 | 0.0024 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.189 | 0.000 | 0.0083 | -0.0048 | 0.092 | 0.0029 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.113 | 0.158 | 0.1198 | 0.1198 | -0.949 | 0.0024 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.179 | 0.967 | 0.000 | 0.000 | 0.105 | 0.000 | 0.000 |
