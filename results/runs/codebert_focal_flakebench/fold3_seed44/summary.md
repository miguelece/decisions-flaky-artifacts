| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench / raw | 0.243 | 0.245 | 0.2184 | 0.2184 | -1.475 | 0.0040 | 0.142 [0.014, 0.242] | 0.020 [-0.190, 0.166] |
| codebert_focal_flakebench / ts | 0.243 | 0.245 | 0.0447 | 0.0446 | -0.264 | 0.0051 |  |  |
| codebert_focal_flakebench / platt | 0.243 | 0.000 | 0.0109 | -0.0024 | 0.086 | 0.0036 |  |  |
| codebert_focal_flakebench / platt_em | 0.243 | 0.282 | 0.0961 | 0.0958 | -0.229 | 0.0047 |  |  |
| codebert_focal_flakebench / known_prior | 0.243 | 0.000 | 0.0203 | -0.0203 | 0.017 | 0.0004 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |
