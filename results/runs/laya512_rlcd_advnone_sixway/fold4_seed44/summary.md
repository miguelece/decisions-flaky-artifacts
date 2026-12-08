| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.158 | 0.101 | 0.0305 | -0.0238 | -0.011 | 0.0015 | 0.066 [-0.034, 0.219] | 0.009 [-0.127, 0.152] |
| laya512_rlcd_advnone_sixway / ts | 0.165 | 0.070 | 0.0073 | 0.0016 | 0.029 | 0.0021 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.178 | 0.000 | 0.0096 | -0.0049 | 0.050 | 0.0025 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.116 | 0.119 | 0.3005 | 0.3005 | -2.912 | 0.0016 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.175 | 0.983 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.175 | 0.983 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.176 | 0.976 | 0.000 | 0.000 | 0.077 | 0.000 | 0.000 |
