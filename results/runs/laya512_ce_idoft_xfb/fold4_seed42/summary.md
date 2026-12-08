| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.910 | 0.169 | 0.1366 | 0.1246 | -0.080 | 0.0084 | 0.014 [-0.019, 0.061] | 0.016 [-0.011, 0.046] |
| laya512_ce_idoft_xfb / ts | 0.910 | 0.169 | 0.0920 | 0.0484 | 0.006 | 0.0095 |  |  |
| laya512_ce_idoft_xfb / platt | 0.910 | 0.099 | 0.0850 | 0.0530 | 0.013 | 0.0095 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.910 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.910 | 0.160 | 0.1377 | 0.1144 | -0.077 | 0.0088 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
