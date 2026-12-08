| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.067 | 0.000 | 0.0245 | -0.0243 | -0.014 | 0.0000 | -0.017 [-0.033, 0.014] | -0.072 [-0.175, -0.009] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.069 | 0.000 | 0.0043 | -0.0042 | 0.009 | 0.0000 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.092 | 0.000 | 0.0096 | -0.0085 | 0.014 | 0.0004 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.114 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
