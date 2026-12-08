| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.091 | 0.134 | 0.3582 | 0.3582 | -4.437 | 0.0012 | 0.006 [-0.013, 0.066] | -0.048 [-0.143, 0.027] |
| codebert_focal_flakebench_sixway / ts | 0.089 | 0.164 | 0.1399 | 0.1399 | -2.244 | 0.0015 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.116 | 0.040 | 0.0242 | 0.0040 | -0.108 | 0.0017 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.083 | 0.089 | 0.0607 | 0.0607 | -0.557 | 0.0016 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.236 | 0.925 | 0.193 | 0.000 | 0.235 | 0.062 | 0.000 |
| ts | 0.236 | 0.925 | 0.193 | 0.000 | 0.235 | 0.062 | 0.000 |
| bcts | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.189 | 0.969 | 0.162 | 0.000 | 0.000 | 0.000 | 0.000 |
