| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.955 | 0.000 | 0.0945 | 0.0929 | -0.001 | 0.0272 | 0.064 [0.022, 0.133] | 0.087 [0.018, 0.164] |
| laya512_ce_idoft_xfb / ts | 0.955 | 0.000 | 0.0950 | 0.0186 | 0.087 | 0.0226 |  |  |
| laya512_ce_idoft_xfb / platt | 0.955 | 0.198 | 0.0653 | 0.0042 | 0.158 | 0.0288 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.955 | 0.198 | 0.0582 | 0.0095 | 0.156 | 0.0284 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.955 | 0.000 | 0.0991 | 0.0975 | -0.013 | 0.0199 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
