| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls / raw | 0.072 | 0.076 | 0.0384 | 0.0382 | -0.372 | 0.0013 | -0.013 [-0.044, 0.092] | -0.067 [-0.135, 0.012] |
| codebert_ls / ts | 0.072 | 0.076 | 0.0299 | 0.0112 | -0.397 | 0.0014 |  |  |
| codebert_ls / platt | 0.072 | 0.065 | 0.0219 | 0.0007 | -0.165 | 0.0016 |  |  |
| codebert_ls / platt_em | 0.072 | 0.067 | 0.0261 | 0.0256 | -0.265 | 0.0014 |  |  |
| codebert_ls / known_prior | 0.072 | 0.076 | 0.0375 | 0.0370 | -0.367 | 0.0014 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
