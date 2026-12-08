| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_idoft_xfb / raw | 0.911 | 0.290 | 0.1916 | -0.1653 | -0.273 | 0.0266 | 0.019 [-0.018, 0.084] | 0.042 [-0.009, 0.091] |
| codebert_focal_idoft_xfb / ts | 0.911 | 0.290 | 0.1819 | -0.1511 | -0.280 | 0.0283 |  |  |
| codebert_focal_idoft_xfb / platt | 0.911 | 0.413 | 0.0761 | 0.0118 | 0.146 | 0.0273 |  |  |
| codebert_focal_idoft_xfb / platt_em | 0.911 | 0.438 | 0.0729 | 0.0277 | 0.157 | 0.0254 |  |  |
| codebert_focal_idoft_xfb / known_prior | 0.911 | 0.408 | 0.0745 | 0.0293 | 0.160 | 0.0285 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
