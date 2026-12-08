| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.089 | -0.011 | 0.0297 | -0.0226 | -0.025 | 0.0016 | 0.028 [-0.006, 0.118] | 0.016 [-0.058, 0.107] |
| laya512_ce_sixway_xrf / ts | 0.090 | -0.011 | 0.0146 | -0.0001 | -0.018 | 0.0016 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.089 | 0.018 | 0.0177 | 0.0019 | -0.037 | 0.0018 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.066 | 0.085 | 0.2187 | 0.2187 | -1.863 | 0.0007 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.172 | 0.966 | 0.000 | 0.000 | 0.000 | 0.067 | 0.000 |
