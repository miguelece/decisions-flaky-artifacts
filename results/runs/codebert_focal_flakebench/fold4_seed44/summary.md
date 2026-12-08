| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.099 | 0.154 | 0.2622 | 0.2622 | -4.651 | 0.0012 | 0.006 [-0.074, 0.121] | -0.050 [-0.170, 0.058] |
| codebert_focal_flakebench / ts | 0.099 | 0.154 | 0.3856 | 0.3856 | -5.187 | 0.0011 |  |  |
| codebert_focal_flakebench / platt | 0.099 | 0.000 | 0.0196 | -0.0084 | 0.005 | 0.0007 |  |  |
| codebert_focal_flakebench / platt_em | 0.099 | 0.000 | 0.0329 | -0.0329 | -0.034 | 0.0000 |  |  |
| codebert_focal_flakebench / known_prior | 0.099 | 0.121 | 0.0763 | 0.0560 | -1.240 | 0.0015 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |
