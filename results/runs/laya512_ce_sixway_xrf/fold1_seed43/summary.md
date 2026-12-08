| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway_xrf / raw | 0.086 | 0.000 | 0.0134 | -0.0131 | 0.014 | 0.0009 | 0.025 [-0.007, 0.177] | 0.013 [-0.045, 0.155] |
| laya512_ce_sixway_xrf / ts | 0.087 | 0.000 | 0.0093 | -0.0091 | 0.016 | 0.0008 |  |  |
| laya512_ce_sixway_xrf / bcts | 0.086 | 0.031 | 0.0203 | -0.0057 | -0.030 | 0.0012 |  |  |
| laya512_ce_sixway_xrf / bcts_em | 0.091 | 0.117 | 0.1808 | 0.1802 | -1.173 | 0.0016 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.981 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
