| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.096 | 0.064 | 0.0289 | -0.0265 | -0.016 | 0.0004 | 0.012 [-0.010, 0.089] | -0.043 [-0.138, 0.039] |
| laya512_ce_sixway / ts | 0.099 | 0.046 | 0.0102 | -0.0064 | 0.011 | 0.0008 |  |  |
| laya512_ce_sixway / bcts | 0.101 | 0.075 | 0.0147 | -0.0060 | -0.004 | 0.0011 |  |  |
| laya512_ce_sixway / bcts_em | 0.100 | 0.040 | 0.0173 | -0.0096 | 0.000 | 0.0011 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.179 | 0.982 | 0.091 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.179 | 0.982 | 0.091 | 0.000 | 0.000 | 0.000 | 0.000 |
