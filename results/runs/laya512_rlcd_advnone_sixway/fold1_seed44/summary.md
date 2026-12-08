| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.093 | 0.000 | 0.0164 | -0.0164 | 0.004 | 0.0005 | 0.032 [-0.016, 0.220] | 0.020 [-0.055, 0.207] |
| laya512_rlcd_advnone_sixway / ts | 0.093 | 0.000 | 0.0077 | -0.0054 | 0.011 | 0.0003 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.092 | 0.079 | 0.0300 | 0.0017 | -0.070 | 0.0013 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.076 | 0.053 | 0.0957 | 0.0956 | -0.733 | 0.0010 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.161 | 0.963 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
