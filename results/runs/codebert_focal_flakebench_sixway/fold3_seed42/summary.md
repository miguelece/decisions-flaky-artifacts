| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.176 | 0.199 | 0.3571 | 0.3571 | -5.136 | 0.0027 | 0.075 [-0.029, 0.181] | -0.047 [-0.228, 0.090] |
| codebert_focal_flakebench_sixway / ts | 0.172 | 0.227 | 0.2694 | 0.2694 | -4.197 | 0.0025 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.222 | 0.000 | 0.0112 | 0.0047 | 0.106 | 0.0039 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.222 | 0.004 | 0.6474 | 0.6474 | -13.391 | 0.0034 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.239 | 0.895 | 0.237 | 0.000 | 0.047 | 0.086 | 0.167 |
| ts | 0.239 | 0.895 | 0.237 | 0.000 | 0.047 | 0.086 | 0.167 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.021 | 0.105 | 0.000 | 0.020 | 0.000 | 0.000 | 0.000 |
