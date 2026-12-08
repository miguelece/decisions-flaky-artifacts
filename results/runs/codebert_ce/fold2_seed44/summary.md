| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce / raw | 0.057 | 0.000 | 0.0303 | -0.0303 | -0.028 | 0.0000 | -0.027 [-0.039, -0.002] | -0.082 [-0.191, -0.019] |
| codebert_ce / ts | 0.058 | 0.000 | 0.0068 | -0.0052 | -0.001 | 0.0000 |  |  |
| codebert_ce / platt | 0.057 | -0.017 | 0.0161 | 0.0010 | -0.218 | 0.0004 |  |  |
| codebert_ce / platt_em | 0.057 | -0.020 | 0.0581 | 0.0579 | -0.340 | 0.0008 |  |  |
| codebert_ce / known_prior | 0.057 | 0.000 | 0.0304 | -0.0304 | -0.028 | 0.0000 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
