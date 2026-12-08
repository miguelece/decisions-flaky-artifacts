| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.955 | 0.140 | 0.0210 | 0.0103 | 0.133 | 0.0175 | 0.059 [0.032, 0.108] | 0.058 [0.028, 0.109] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.955 | 0.140 | 0.0226 | 0.0092 | 0.133 | 0.0177 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.955 | 0.216 | 0.0392 | 0.0005 | 0.133 | 0.0200 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.955 | 0.245 | 0.1177 | -0.1169 | -0.056 | 0.0190 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.955 | 0.115 | 0.0335 | 0.0276 | 0.126 | 0.0189 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
