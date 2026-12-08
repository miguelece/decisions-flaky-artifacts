| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.185 | 0.064 | 0.0214 | 0.0015 | 0.036 | 0.0028 | 0.084 [0.012, 0.186] | -0.038 [-0.210, 0.124] |
| laya512_ce_sixway_xrf / ts | 0.180 | 0.150 | 0.0239 | 0.0229 | -0.041 | 0.0027 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.168 | 0.000 | 0.0047 | 0.0015 | 0.070 | 0.0022 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.099 | 0.000 | 0.9675 | 0.9675 | -29.749 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.021 | 0.000 | 0.000 | 0.000 | 0.115 | 0.011 | 0.000 |
