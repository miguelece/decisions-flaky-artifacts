| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_idoft_xfb / raw | 0.968 | 0.534 | 0.0670 | 0.0358 | 0.310 | 0.0451 | 0.101 [0.046, 0.156] | 0.112 [0.051, 0.173] |
| kev4b_idoft_xfb / ts | 0.968 | 0.534 | 0.0430 | -0.0317 | 0.356 | 0.0469 |  |  |
| kev4b_idoft_xfb / platt | 0.968 | 0.554 | 0.0844 | -0.0833 | 0.242 | 0.0462 |  |  |
| kev4b_idoft_xfb / platt_em | 0.968 | 0.493 | 0.2413 | -0.2403 | -0.218 | 0.0450 |  |  |
| kev4b_idoft_xfb / known_prior | 0.968 | 0.529 | 0.0654 | 0.0382 | 0.310 | 0.0468 |  |  |
| length | 0.867 | 0.000 | 0.0207 | -0.0076 | -0.011 | 0.0009 | | |
| length+boundary | 0.856 | 0.000 | 0.0453 | -0.0029 | -0.053 | 0.0014 | | |
