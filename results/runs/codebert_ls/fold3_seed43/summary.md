| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.191 | 0.082 | 0.0368 | 0.0241 | 0.008 | 0.0026 | 0.090 [0.015, 0.195] | -0.032 [-0.196, 0.112] |
| codebert_ls / ts | 0.192 | 0.082 | 0.0067 | -0.0058 | 0.018 | 0.0010 |  |  |
| codebert_ls / platt | 0.191 | 0.136 | 0.0077 | -0.0052 | 0.032 | 0.0023 |  |  |
| codebert_ls / platt_em | 0.191 | 0.136 | 0.0089 | -0.0070 | 0.030 | 0.0023 |  |  |
| codebert_ls / known_prior | 0.191 | 0.082 | 0.0281 | 0.0194 | 0.013 | 0.0018 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
