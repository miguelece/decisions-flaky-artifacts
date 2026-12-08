| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.963 | 0.408 | 0.1008 | 0.0827 | 0.127 | 0.0269 | 0.096 [0.045, 0.147] | 0.107 [0.050, 0.165] |
| kev4b_idoft_xfb / ts | 0.963 | 0.408 | 0.0580 | 0.0046 | 0.241 | 0.0376 |  |  |
| kev4b_idoft_xfb / platt | 0.963 | 0.418 | 0.0535 | -0.0180 | 0.238 | 0.0346 |  |  |
| kev4b_idoft_xfb / platt_em | 0.963 | 0.416 | 0.0792 | -0.0510 | 0.224 | 0.0372 |  |  |
| kev4b_idoft_xfb / known_prior | 0.963 | 0.408 | 0.1020 | 0.0841 | 0.125 | 0.0277 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
