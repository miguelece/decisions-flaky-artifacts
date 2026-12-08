| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.179 | 0.251 | 0.3240 | 0.3240 | -3.693 | 0.0034 | 0.078 [0.004, 0.161] | -0.044 [-0.204, 0.083] |
| codebert_focal_flakebench_sixway / ts | 0.177 | 0.274 | 0.1179 | 0.1179 | -1.496 | 0.0037 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.181 | 0.000 | 0.0101 | 0.0022 | 0.098 | 0.0039 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.123 | 0.008 | 0.7010 | 0.7010 | -15.810 | 0.0013 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.204 | 0.953 | 0.175 | 0.000 | 0.098 | 0.000 | 0.000 |
| ts | 0.204 | 0.953 | 0.175 | 0.000 | 0.098 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.040 | 0.096 | 0.000 | 0.133 | 0.000 | 0.011 | 0.000 |
