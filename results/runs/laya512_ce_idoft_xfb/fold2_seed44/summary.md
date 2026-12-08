| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_idoft_xfb / raw | 0.940 | 0.125 | 0.1092 | 0.1023 | -0.026 | 0.0105 | 0.048 [0.013, 0.110] | 0.071 [0.010, 0.133] |
| laya512_ce_idoft_xfb / ts | 0.940 | 0.125 | 0.0232 | 0.0061 | 0.087 | 0.0128 |  |  |
| laya512_ce_idoft_xfb / platt | 0.940 | 0.143 | 0.0254 | -0.0026 | 0.086 | 0.0128 |  |  |
| laya512_ce_idoft_xfb / platt_em | 0.940 | 0.185 | 0.0542 | -0.0521 | 0.056 | 0.0141 |  |  |
| laya512_ce_idoft_xfb / known_prior | 0.940 | 0.125 | 0.1131 | 0.1054 | -0.034 | 0.0108 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
