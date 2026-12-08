| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.192 | 0.000 | 0.0085 | -0.0076 | 0.063 | 0.0019 | 0.091 [-0.017, 0.169] | -0.032 [-0.213, 0.096] |
| laya512_rlcd_advnone_sixway / ts | 0.193 | 0.000 | 0.0064 | 0.0039 | 0.069 | 0.0025 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.195 | 0.000 | 0.0035 | -0.0007 | 0.076 | 0.0024 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.126 | 0.000 | 0.9127 | 0.9127 | -26.458 | 0.0002 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.015 | 0.000 | 0.000 | 0.000 | 0.080 | 0.000 | 0.009 |
