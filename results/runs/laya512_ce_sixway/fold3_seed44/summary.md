| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.193 | 0.000 | 0.0125 | -0.0073 | 0.104 | 0.0038 | 0.092 [0.014, 0.238] | -0.030 [-0.175, 0.119] |
| laya512_ce_sixway / ts | 0.193 | 0.000 | 0.0068 | 0.0032 | 0.106 | 0.0042 |  |  |
| laya512_ce_sixway / bcts | 0.194 | 0.000 | 0.0092 | -0.0033 | 0.076 | 0.0037 |  |  |
| laya512_ce_sixway / bcts_em | 0.195 | 0.274 | 0.3519 | 0.3519 | -3.943 | 0.0033 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
