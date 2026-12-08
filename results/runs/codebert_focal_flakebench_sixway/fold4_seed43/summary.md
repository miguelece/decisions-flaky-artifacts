| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.168 | 0.178 | 0.3837 | 0.3837 | -5.254 | 0.0024 | 0.075 [-0.034, 0.245] | 0.019 [-0.119, 0.177] |
| codebert_focal_flakebench_sixway / ts | 0.152 | 0.164 | 0.2289 | 0.2289 | -3.403 | 0.0018 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.182 | 0.000 | 0.0113 | -0.0108 | 0.073 | 0.0020 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.040 | 0.023 | 0.5071 | 0.5071 | -8.672 | 0.0003 |  |  |
| length (T3) | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary (T3) | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.229 | 0.900 | 0.200 | 0.118 | 0.098 | 0.061 | 0.000 |
| ts | 0.229 | 0.900 | 0.200 | 0.118 | 0.098 | 0.061 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.145 | 0.727 | 0.000 | 0.000 | 0.082 | 0.055 | 0.004 |
