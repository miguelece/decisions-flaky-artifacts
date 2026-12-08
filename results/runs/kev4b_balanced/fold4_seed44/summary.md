| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_balanced / raw | 0.117 | 0.127 | 0.3475 | 0.3475 | -5.724 | 0.0015 | 0.024 [-0.039, 0.126] | -0.032 [-0.135, 0.059] |
| kev4b_balanced / ts | 0.117 | 0.127 | 0.3787 | 0.3787 | -5.469 | 0.0016 |  |  |
| kev4b_balanced / platt | 0.117 | 0.083 | 0.0152 | -0.0008 | -0.002 | 0.0016 |  |  |
| kev4b_balanced / platt_em | 0.117 | 0.083 | 0.0152 | -0.0007 | -0.002 | 0.0016 |  |  |
| kev4b_balanced / known_prior | 0.117 | 0.041 | 0.0198 | 0.0175 | -0.064 | 0.0015 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
