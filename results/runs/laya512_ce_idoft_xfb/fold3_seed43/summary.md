| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.953 | 0.000 | 0.0649 | 0.0602 | 0.096 | 0.0176 | 0.085 [0.035, 0.135] | 0.096 [0.040, 0.154] |
| laya512_ce_idoft_xfb / ts | 0.953 | 0.000 | 0.0281 | -0.0115 | 0.135 | 0.0182 |  |  |
| laya512_ce_idoft_xfb / platt | 0.953 | 0.000 | 0.0287 | -0.0111 | 0.135 | 0.0175 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.953 | 0.133 | 0.0479 | -0.0459 | 0.118 | 0.0186 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.953 | 0.000 | 0.0743 | 0.0653 | 0.088 | 0.0185 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
