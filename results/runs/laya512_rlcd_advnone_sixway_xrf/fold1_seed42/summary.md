| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.127 | 0.000 | 0.0311 | -0.0304 | 0.003 | 0.0012 | 0.066 [0.007, 0.260] | 0.054 [-0.023, 0.240] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.127 | 0.000 | 0.0153 | -0.0067 | 0.032 | 0.0018 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.127 | 0.138 | 0.0212 | -0.0051 | 0.007 | 0.0020 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.089 | 0.100 | 0.2170 | 0.2170 | -1.583 | 0.0009 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.177 | 0.969 | 0.000 | 0.000 | 0.000 | 0.000 | 0.091 |
