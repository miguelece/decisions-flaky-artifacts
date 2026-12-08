| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_comments / raw | 0.937 | 0.351 | 0.1445 | -0.0063 | -0.077 | 0.0236 | 0.041 [0.007, 0.071] | 0.043 [0.007, 0.070] |
| codebert_ce_idoft_comments / ts | 0.937 | 0.351 | 0.1089 | -0.0277 | 0.023 | 0.0247 |  |  |
| codebert_ce_idoft_comments / platt | 0.937 | 0.316 | 0.0802 | 0.0601 | 0.112 | 0.0236 |  |  |
| codebert_ce_idoft_comments / platt_em | 0.937 | 0.190 | 0.1128 | 0.1104 | 0.061 | 0.0229 |  |  |
| codebert_ce_idoft_comments / known_prior | 0.937 | 0.346 | 0.1553 | -0.0180 | -0.107 | 0.0249 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
