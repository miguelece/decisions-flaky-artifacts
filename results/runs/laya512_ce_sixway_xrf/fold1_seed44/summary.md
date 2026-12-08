| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.069 | 0.081 | 0.0290 | -0.0193 | -0.053 | 0.0005 | 0.008 [-0.033, 0.120] | -0.004 [-0.066, 0.103] |
| laya512_ce_sixway_xrf / ts | 0.073 | 0.095 | 0.0151 | -0.0036 | -0.042 | 0.0006 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.072 | 0.084 | 0.0146 | -0.0049 | -0.027 | 0.0005 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.086 | 0.105 | 0.2913 | 0.2913 | -2.518 | 0.0006 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.194 | 0.979 | 0.188 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.194 | 0.979 | 0.188 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.981 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
