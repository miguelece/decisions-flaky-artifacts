| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.108 | 0.081 | 0.0316 | -0.0286 | -0.018 | 0.0012 | 0.023 [-0.005, 0.089] | -0.032 [-0.150, 0.068] |
| laya512_ce_sixway_xrf / ts | 0.105 | 0.081 | 0.0172 | -0.0108 | 0.012 | 0.0017 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.115 | 0.035 | 0.0179 | -0.0100 | -0.001 | 0.0012 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.093 | -0.006 | 0.0261 | -0.0227 | -0.009 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
