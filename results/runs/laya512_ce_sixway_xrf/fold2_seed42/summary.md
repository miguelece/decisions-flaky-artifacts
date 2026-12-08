| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.094 | -0.004 | 0.0315 | -0.0234 | -0.028 | 0.0006 | 0.009 [-0.013, 0.094] | -0.045 [-0.143, 0.049] |
| laya512_ce_sixway_xrf / ts | 0.097 | -0.007 | 0.0182 | -0.0061 | -0.020 | 0.0008 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.103 | -0.008 | 0.0171 | -0.0071 | -0.011 | 0.0009 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.086 | -0.008 | 0.0116 | -0.0005 | -0.027 | 0.0006 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
