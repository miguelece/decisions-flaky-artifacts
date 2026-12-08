| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.967 | 0.408 | 0.0844 | 0.0820 | 0.210 | 0.0366 | 0.071 [0.044, 0.121] | 0.070 [0.041, 0.126] |
| kev4b_idoft_xfb / ts | 0.967 | 0.408 | 0.0361 | -0.0025 | 0.271 | 0.0370 |  |  |
| kev4b_idoft_xfb / platt | 0.967 | 0.435 | 0.0365 | -0.0074 | 0.279 | 0.0372 |  |  |
| kev4b_idoft_xfb / platt_em | 0.967 | 0.448 | 0.2332 | -0.2332 | -0.178 | 0.0371 |  |  |
| kev4b_idoft_xfb / known_prior | 0.967 | 0.382 | 0.0895 | 0.0876 | 0.192 | 0.0347 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
