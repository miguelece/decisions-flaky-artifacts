| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.948 | 0.000 | 0.0716 | 0.0367 | 0.057 | 0.0125 | 0.052 [0.027, 0.086] | 0.052 [0.021, 0.088] |
| laya512_ce_idoft_xfb / ts | 0.948 | 0.000 | 0.0411 | -0.0130 | 0.069 | 0.0112 |  |  |
| laya512_ce_idoft_xfb / platt | 0.948 | 0.000 | 0.0363 | -0.0109 | 0.072 | 0.0104 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.948 | 0.248 | 0.2005 | -0.2005 | -0.393 | 0.0144 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.948 | 0.000 | 0.0730 | 0.0498 | 0.055 | 0.0125 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
