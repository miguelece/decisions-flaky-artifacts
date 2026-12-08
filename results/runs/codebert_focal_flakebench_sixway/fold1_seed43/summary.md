| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.153 | 0.139 | 0.4262 | 0.4262 | -5.430 | 0.0017 | 0.092 [0.032, 0.305] | 0.079 [0.012, 0.280] |
| codebert_focal_flakebench_sixway / ts | 0.137 | 0.141 | 0.0839 | 0.0839 | -0.870 | 0.0017 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.128 | 0.000 | 0.0193 | -0.0090 | 0.018 | 0.0017 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.040 | 0.000 | 0.0352 | -0.0352 | -0.037 | 0.0000 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.194 | 0.963 | 0.202 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.194 | 0.963 | 0.202 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
