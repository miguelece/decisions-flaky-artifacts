| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.105 | 0.000 | 0.0314 | -0.0264 | -0.016 | 0.0010 | 0.021 [0.001, 0.087] | -0.034 [-0.145, 0.052] |
| laya512_ce_sixway_xrf / ts | 0.108 | -0.006 | 0.0133 | -0.0065 | 0.009 | 0.0011 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.117 | 0.032 | 0.0159 | -0.0051 | 0.001 | 0.0018 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.114 | 0.069 | 0.0247 | -0.0087 | -0.041 | 0.0016 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.178 | 0.982 | 0.087 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.176 | 0.980 | 0.074 | 0.000 | 0.000 | 0.000 | 0.000 |
