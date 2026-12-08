| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft_comments_p20 / raw | 0.938 | 0.343 | 0.1402 | 0.0053 | -0.045 | 0.0242 | 0.042 [0.008, 0.073] | 0.045 [0.009, 0.072] |
| codebert_ce_idoft_comments_p20 / ts | 0.938 | 0.343 | 0.1018 | -0.0162 | 0.048 | 0.0244 |  |  |
| codebert_ce_idoft_comments_p20 / platt | 0.938 | 0.316 | 0.0828 | 0.0595 | 0.119 | 0.0242 |  |  |
| codebert_ce_idoft_comments_p20 / platt_em | 0.938 | 0.150 | 0.1152 | 0.1146 | 0.053 | 0.0219 |  |  |
| codebert_ce_idoft_comments_p20 / known_prior | 0.938 | 0.339 | 0.1469 | -0.0063 | -0.076 | 0.0252 |  |  |
| length | 0.896 | 0.000 | 0.0543 | 0.0389 | 0.001 | 0.0040 | | |
| length+boundary | 0.894 | 0.000 | 0.0507 | 0.0432 | -0.002 | 0.0018 | | |
