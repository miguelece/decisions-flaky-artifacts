| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.140 | 0.000 | 0.0199 | -0.0199 | 0.011 | 0.0006 | 0.039 [-0.015, 0.108] | -0.083 [-0.224, 0.023] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.140 | 0.000 | 0.0055 | -0.0026 | 0.036 | 0.0012 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.123 | 0.000 | 0.0036 | -0.0024 | 0.043 | 0.0015 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.114 | 0.074 | 0.0885 | 0.0884 | -0.518 | 0.0020 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.197 | 0.978 | 0.000 | 0.125 | 0.077 | 0.000 | 0.000 |
