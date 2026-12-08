| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce / raw | 0.114 | 0.000 | 0.0171 | -0.0171 | 0.020 | 0.0000 | 0.013 [-0.021, 0.074] | -0.109 [-0.251, 0.014] |
| laya512_ce / ts | 0.115 | 0.000 | 0.0046 | -0.0046 | 0.037 | 0.0009 |  |  |
| laya512_ce / platt | 0.114 | 0.000 | 0.0050 | -0.0050 | 0.035 | 0.0006 |  |  |
| laya512_ce / platt_em | 0.114 | 0.000 | 0.0139 | 0.0035 | 0.040 | 0.0014 |  |  |
| laya512_ce / known_prior | 0.114 | 0.000 | 0.0184 | -0.0184 | 0.017 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
