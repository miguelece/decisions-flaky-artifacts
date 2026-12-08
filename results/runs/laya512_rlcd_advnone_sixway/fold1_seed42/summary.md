| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.093 | 0.000 | 0.0305 | -0.0282 | -0.001 | 0.0018 | 0.032 [-0.013, 0.205] | 0.019 [-0.042, 0.180] |
| laya512_rlcd_advnone_sixway / ts | 0.092 | 0.000 | 0.0183 | -0.0058 | 0.009 | 0.0017 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.093 | 0.046 | 0.0246 | -0.0014 | -0.033 | 0.0019 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.061 | 0.091 | 0.2500 | 0.2500 | -2.264 | 0.0009 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.169 | 0.966 | 0.000 | 0.000 | 0.000 | 0.049 | 0.000 |
