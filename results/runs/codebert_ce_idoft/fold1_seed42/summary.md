| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft / raw | 0.944 | 0.078 | 0.0938 | 0.0790 | -0.018 | 0.0057 | 0.048 [0.023, 0.092] | 0.047 [0.019, 0.093] |
| codebert_ce_idoft / ts | 0.944 | 0.078 | 0.0579 | -0.0120 | 0.059 | 0.0118 |  |  |
| codebert_ce_idoft / platt | 0.944 | 0.000 | 0.0356 | 0.0112 | 0.049 | 0.0076 |  |  |
| codebert_ce_idoft / platt_em | 0.944 | 0.000 | 0.8582 | -0.8582 | -6.053 | 0.0000 |  |  |
| codebert_ce_idoft / known_prior | 0.944 | 0.055 | 0.0954 | 0.0870 | -0.025 | 0.0050 |  |  |
| length | 0.896 | 0.000 | 0.0338 | -0.0301 | 0.002 | 0.0019 | | |
| length+boundary | 0.897 | 0.000 | 0.0281 | -0.0220 | 0.015 | 0.0030 | | |
