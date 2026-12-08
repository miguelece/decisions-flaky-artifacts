| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.120 | 0.099 | 0.3220 | 0.3220 | -3.467 | 0.0015 | 0.059 [0.001, 0.242] | 0.047 [-0.029, 0.230] |
| codebert_focal_flakebench_sixway / ts | 0.112 | 0.103 | 0.0901 | 0.0901 | -1.246 | 0.0014 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.126 | 0.080 | 0.0200 | -0.0060 | 0.011 | 0.0017 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.081 | 0.081 | 0.1510 | 0.1510 | -0.880 | 0.0006 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.203 | 0.953 | 0.169 | 0.000 | 0.095 | 0.000 | 0.000 |
| ts | 0.203 | 0.953 | 0.169 | 0.000 | 0.095 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
