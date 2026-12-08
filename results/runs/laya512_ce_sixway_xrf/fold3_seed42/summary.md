| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.152 | 0.000 | 0.0252 | -0.0229 | 0.030 | 0.0023 | 0.051 [-0.035, 0.155] | -0.071 [-0.241, 0.067] |
| laya512_ce_sixway_xrf / ts | 0.155 | 0.000 | 0.0064 | -0.0006 | 0.065 | 0.0027 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.134 | -0.004 | 0.0051 | 0.0004 | 0.038 | 0.0023 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.052 | 0.038 | 0.3626 | 0.3626 | -4.671 | 0.0006 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.171 | 0.910 | 0.000 | 0.000 | 0.091 | 0.022 | 0.000 |
