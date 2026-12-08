| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.043 | 0.026 | 0.0254 | 0.0253 | -0.245 | 0.0004 | -0.042 [-0.069, 0.025] | -0.096 [-0.183, -0.024] |
| codebert_ls / ts | 0.043 | 0.026 | 0.0227 | 0.0017 | -0.256 | 0.0003 |  |  |
| codebert_ls / platt | 0.043 | 0.009 | 0.0205 | -0.0009 | -0.199 | 0.0004 |  |  |
| codebert_ls / platt_em | 0.043 | 0.025 | 0.0196 | 0.0195 | -0.249 | 0.0004 |  |  |
| codebert_ls / known_prior | 0.043 | 0.026 | 0.0242 | 0.0242 | -0.242 | 0.0003 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
