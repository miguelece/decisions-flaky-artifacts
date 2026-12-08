| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.151 | 0.118 | 0.3701 | 0.3701 | -6.329 | 0.0022 | 0.067 [0.027, 0.189] | 0.012 [-0.096, 0.137] |
| kev4b_balanced / ts | 0.151 | 0.118 | 0.4130 | 0.4130 | -5.776 | 0.0025 |  |  |
| kev4b_balanced / platt | 0.151 | 0.000 | 0.0081 | -0.0064 | 0.065 | 0.0024 |  |  |
| kev4b_balanced / platt_em | 0.151 | 0.000 | 0.0226 | -0.0226 | 0.030 | 0.0013 |  |  |
| kev4b_balanced / known_prior | 0.151 | 0.191 | 0.0331 | 0.0322 | -0.123 | 0.0028 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
