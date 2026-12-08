| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.069 | 0.106 | 0.2287 | 0.2287 | -2.738 | 0.0010 | -0.016 [-0.043, 0.025] | -0.070 [-0.165, -0.009] |
| codebert_focal_flakebench_sixway / ts | 0.066 | 0.090 | 0.1479 | 0.1479 | -2.356 | 0.0007 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.114 | 0.081 | 0.0292 | 0.0048 | -0.207 | 0.0018 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.116 | 0.114 | 0.0375 | 0.0303 | -0.524 | 0.0020 |  |  |
| length (T3) | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary (T3) | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.247 | 0.927 | 0.174 | 0.049 | 0.129 | 0.154 | 0.048 |
| ts | 0.247 | 0.927 | 0.174 | 0.049 | 0.129 | 0.154 | 0.048 |
| bcts | 0.203 | 0.976 | 0.074 | 0.000 | 0.167 | 0.000 | 0.000 |
| bcts_em | 0.237 | 0.967 | 0.211 | 0.082 | 0.160 | 0.000 | 0.000 |
