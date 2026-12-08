| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.185 | 0.000 | 0.0291 | -0.0287 | 0.003 | 0.0010 | 0.084 [-0.011, 0.168] | -0.038 [-0.220, 0.107] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.183 | 0.000 | 0.0060 | -0.0028 | 0.069 | 0.0027 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.185 | 0.000 | 0.0052 | -0.0042 | 0.069 | 0.0031 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.119 | 0.128 | 0.2425 | 0.2425 | -1.984 | 0.0014 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
