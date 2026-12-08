| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft / raw | 0.940 | 0.113 | 0.1041 | 0.1032 | -0.019 | 0.0078 | 0.048 [0.024, 0.093] | 0.071 [0.024, 0.113] |
| codebert_ce_idoft / ts | 0.940 | 0.113 | 0.0345 | 0.0223 | 0.076 | 0.0099 |  |  |
| codebert_ce_idoft / platt | 0.940 | 0.192 | 0.0455 | 0.0151 | 0.080 | 0.0132 |  |  |
| codebert_ce_idoft / platt_em | 0.940 | 0.080 | 0.0953 | 0.0953 | -0.009 | 0.0072 |  |  |
| codebert_ce_idoft / known_prior | 0.940 | 0.113 | 0.1069 | 0.1067 | -0.027 | 0.0078 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
