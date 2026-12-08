| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.102 | 0.000 | 0.0261 | -0.0237 | 0.001 | 0.0006 | 0.017 [-0.019, 0.090] | -0.037 [-0.154, 0.049] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.101 | 0.000 | 0.0102 | -0.0058 | 0.017 | 0.0009 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.139 | 0.134 | 0.0165 | -0.0063 | 0.011 | 0.0015 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.106 | 0.001 | 0.0301 | -0.0082 | -0.163 | 0.0014 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.976 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
