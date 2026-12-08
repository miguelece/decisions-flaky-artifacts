| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.947 | 0.066 | 0.0690 | 0.0219 | 0.053 | 0.0131 | 0.080 [0.040, 0.122] | 0.091 [0.043, 0.142] |
| laya512_ce_idoft_xfb / ts | 0.947 | 0.066 | 0.0517 | 0.0118 | 0.058 | 0.0121 |  |  |
| laya512_ce_idoft_xfb / platt | 0.947 | 0.094 | 0.0558 | 0.0099 | 0.055 | 0.0123 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.947 | 0.000 | 0.1458 | 0.1458 | -0.171 | 0.0000 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.947 | 0.047 | 0.0676 | 0.0299 | 0.049 | 0.0117 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
