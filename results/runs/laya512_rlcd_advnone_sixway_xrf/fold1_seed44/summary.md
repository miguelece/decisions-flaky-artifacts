| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.108 | 0.000 | 0.0310 | -0.0310 | -0.011 | 0.0006 | 0.047 [0.006, 0.160] | 0.035 [-0.041, 0.144] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.109 | 0.000 | 0.0058 | -0.0048 | 0.036 | 0.0006 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.107 | 0.074 | 0.0098 | -0.0023 | 0.014 | 0.0006 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.116 | 0.000 | 0.1842 | 0.1832 | -1.277 | 0.0021 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
