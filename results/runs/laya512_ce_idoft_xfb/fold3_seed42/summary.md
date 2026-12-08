| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.953 | 0.276 | 0.0307 | 0.0034 | 0.144 | 0.0213 | 0.086 [0.039, 0.130] | 0.097 [0.044, 0.150] |
| laya512_ce_idoft_xfb / ts | 0.953 | 0.276 | 0.0290 | 0.0004 | 0.144 | 0.0215 |  |  |
| laya512_ce_idoft_xfb / platt | 0.953 | 0.139 | 0.0341 | 0.0147 | 0.134 | 0.0201 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.953 | 0.000 | 0.1458 | 0.1458 | -0.171 | 0.0000 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.953 | 0.276 | 0.0363 | 0.0115 | 0.144 | 0.0211 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
