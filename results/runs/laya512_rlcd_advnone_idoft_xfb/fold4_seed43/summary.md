| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft_xfb / raw | 0.945 | 0.121 | 0.0867 | 0.0677 | 0.077 | 0.0178 | 0.049 [0.012, 0.098] | 0.052 [0.010, 0.108] |
| laya512_rlcd_advnone_idoft_xfb / ts | 0.945 | 0.121 | 0.0734 | 0.0522 | 0.096 | 0.0228 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt | 0.945 | 0.099 | 0.0698 | 0.0615 | 0.094 | 0.0228 |  |  |
| laya512_rlcd_advnone_idoft_xfb / platt_em | 0.945 | 0.000 | 0.1780 | 0.1780 | -0.217 | 0.0000 |  |  |
| laya512_rlcd_advnone_idoft_xfb / known_prior | 0.945 | 0.153 | 0.0836 | 0.0459 | 0.089 | 0.0199 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
