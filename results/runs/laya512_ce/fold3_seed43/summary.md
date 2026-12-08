| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce / raw | 0.179 | 0.000 | 0.0204 | -0.0200 | 0.044 | 0.0018 | 0.078 [-0.009, 0.144] | -0.044 [-0.208, 0.064] |
| laya512_ce / ts | 0.179 | 0.000 | 0.0098 | -0.0034 | 0.072 | 0.0029 |  |  |
| laya512_ce / platt | 0.179 | 0.000 | 0.0086 | -0.0028 | 0.075 | 0.0028 |  |  |
| laya512_ce / platt_em | 0.179 | 0.083 | 0.0451 | 0.0449 | -0.028 | 0.0030 |  |  |
| laya512_ce / known_prior | 0.179 | 0.000 | 0.0212 | -0.0210 | 0.039 | 0.0017 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
