| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.068 | 0.136 | 0.3321 | 0.3321 | -4.420 | 0.0009 | -0.017 [-0.039, 0.031] | -0.072 [-0.171, -0.003] |
| codebert_focal_flakebench_sixway / ts | 0.065 | 0.111 | 0.2177 | 0.2177 | -3.479 | 0.0008 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.101 | 0.021 | 0.0216 | -0.0042 | -0.050 | 0.0017 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.057 | 0.018 | 0.0420 | 0.0263 | -0.322 | 0.0002 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.193 | 0.897 | 0.208 | 0.000 | 0.000 | 0.050 | 0.000 |
| ts | 0.193 | 0.897 | 0.208 | 0.000 | 0.000 | 0.050 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.188 | 0.976 | 0.000 | 0.000 | 0.000 | 0.154 | 0.000 |
