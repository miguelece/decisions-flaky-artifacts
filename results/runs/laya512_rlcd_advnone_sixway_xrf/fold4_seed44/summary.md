| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.100 | 0.000 | 0.0099 | -0.0088 | 0.025 | 0.0004 | 0.007 [-0.071, 0.149] | -0.049 [-0.159, 0.091] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.101 | 0.000 | 0.0055 | 0.0012 | 0.031 | 0.0007 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.117 | 0.000 | 0.0089 | -0.0036 | 0.040 | 0.0015 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.098 | 0.068 | 0.0461 | 0.0461 | -0.227 | 0.0013 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.185 | 0.978 | 0.000 | 0.000 | 0.133 | 0.000 | 0.000 |
