| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.085 | -0.009 | 0.0275 | -0.0180 | -0.014 | 0.0012 | 0.024 [-0.020, 0.185] | 0.012 [-0.039, 0.159] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.086 | -0.009 | 0.0277 | -0.0031 | -0.041 | 0.0011 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.085 | 0.000 | 0.0264 | -0.0038 | -0.029 | 0.0010 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.051 | 0.013 | 0.2168 | 0.2168 | -1.847 | 0.0004 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.177 | 0.969 | 0.000 | 0.000 | 0.000 | 0.095 | 0.000 |
