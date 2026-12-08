| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_balanced / raw | 0.068 | 0.082 | 0.0690 | 0.0482 | -1.183 | 0.0009 | -0.017 [-0.031, 0.007] | -0.071 [-0.181, -0.013] |
| codebert_ce_balanced / ts | 0.068 | 0.082 | 0.0679 | 0.0679 | -1.078 | 0.0008 |  |  |
| codebert_ce_balanced / platt | 0.068 | 0.000 | 0.0140 | -0.0046 | -0.009 | 0.0003 |  |  |
| codebert_ce_balanced / platt_em | 0.068 | 0.000 | 0.0125 | 0.0002 | -0.015 | 0.0004 |  |  |
| codebert_ce_balanced / known_prior | 0.068 | -0.015 | 0.0390 | -0.0182 | -0.128 | 0.0003 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |
