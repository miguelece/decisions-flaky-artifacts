| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.902 | 0.146 | 0.0987 | 0.0892 | -0.013 | 0.0110 | 0.006 [-0.027, 0.059] | 0.008 [-0.019, 0.041] |
| laya512_ce_idoft_xfb / ts | 0.902 | 0.146 | 0.0832 | 0.0651 | 0.014 | 0.0112 |  |  |
| laya512_ce_idoft_xfb / platt | 0.902 | 0.144 | 0.0828 | 0.0615 | 0.011 | 0.0109 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.902 | -0.026 | 0.1599 | 0.1558 | -0.141 | 0.0076 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.902 | 0.144 | 0.0891 | 0.0705 | 0.001 | 0.0121 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
