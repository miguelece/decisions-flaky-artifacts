| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.152 | 0.148 | 0.2797 | 0.2797 | -4.536 | 0.0021 | 0.067 [0.029, 0.164] | 0.013 [-0.110, 0.113] |
| kev4b_balanced / ts | 0.152 | 0.148 | 0.3528 | 0.3528 | -4.526 | 0.0022 |  |  |
| kev4b_balanced / platt | 0.152 | 0.000 | 0.0097 | -0.0088 | 0.057 | 0.0017 |  |  |
| kev4b_balanced / platt_em | 0.152 | 0.000 | 0.0339 | -0.0339 | -0.035 | 0.0000 |  |  |
| kev4b_balanced / known_prior | 0.152 | 0.219 | 0.0380 | 0.0261 | -0.249 | 0.0024 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
