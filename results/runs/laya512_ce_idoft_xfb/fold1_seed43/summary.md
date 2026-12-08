| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.934 | 0.115 | 0.0547 | -0.0048 | 0.059 | 0.0115 | 0.038 [-0.001, 0.076] | 0.037 [-0.006, 0.079] |
| laya512_ce_idoft_xfb / ts | 0.934 | 0.115 | 0.0544 | -0.0152 | 0.056 | 0.0114 |  |  |
| laya512_ce_idoft_xfb / platt | 0.934 | 0.081 | 0.0253 | 0.0080 | 0.080 | 0.0099 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.934 | 0.232 | 0.0981 | -0.0967 | -0.056 | 0.0108 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.934 | 0.081 | 0.0462 | 0.0130 | 0.070 | 0.0110 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
