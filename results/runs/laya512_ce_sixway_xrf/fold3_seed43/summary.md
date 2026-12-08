| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.184 | 0.000 | 0.0236 | -0.0236 | 0.023 | 0.0002 | 0.083 [-0.008, 0.186] | -0.039 [-0.237, 0.125] |
| laya512_ce_sixway_xrf / ts | 0.178 | 0.000 | 0.0098 | -0.0020 | 0.068 | 0.0029 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.161 | 0.000 | 0.0075 | -0.0015 | 0.063 | 0.0026 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.126 | 0.004 | 0.1064 | 0.1064 | -0.571 | 0.0019 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
