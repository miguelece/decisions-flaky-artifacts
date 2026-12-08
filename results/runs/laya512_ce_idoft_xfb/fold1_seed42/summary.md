| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.943 | 0.115 | 0.0926 | 0.0922 | 0.023 | 0.0113 | 0.047 [0.018, 0.092] | 0.046 [0.012, 0.095] |
| laya512_ce_idoft_xfb / ts | 0.943 | 0.115 | 0.0327 | 0.0260 | 0.098 | 0.0132 |  |  |
| laya512_ce_idoft_xfb / platt | 0.943 | 0.274 | 0.0431 | -0.0002 | 0.082 | 0.0143 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.943 | 0.229 | 0.0984 | -0.0983 | -0.060 | 0.0153 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.943 | 0.086 | 0.1002 | 0.0991 | 0.007 | 0.0108 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
