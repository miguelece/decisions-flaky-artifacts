| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft / raw | 0.958 | 0.393 | 0.0499 | 0.0418 | 0.226 | 0.0312 | 0.062 [0.033, 0.103] | 0.061 [0.031, 0.108] |
| laya512_rlcd_advnone_idoft / ts | 0.958 | 0.393 | 0.0272 | -0.0126 | 0.230 | 0.0297 |  |  |
| laya512_rlcd_advnone_idoft / platt | 0.958 | 0.345 | 0.0262 | -0.0005 | 0.221 | 0.0301 |  |  |
| laya512_rlcd_advnone_idoft / platt_em | 0.958 | 0.374 | 0.1880 | -0.1841 | -0.098 | 0.0324 |  |  |
| laya512_rlcd_advnone_idoft / known_prior | 0.958 | 0.400 | 0.0561 | 0.0527 | 0.215 | 0.0296 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
