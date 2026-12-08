| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.176 | 0.201 | 0.4076 | 0.4076 | -5.613 | 0.0027 | 0.075 [-0.014, 0.154] | -0.047 [-0.217, 0.080] |
| codebert_focal_flakebench_sixway / ts | 0.151 | 0.212 | 0.2768 | 0.2768 | -3.398 | 0.0027 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.226 | 0.000 | 0.0079 | 0.0028 | 0.112 | 0.0038 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.224 | 0.277 | 0.2098 | 0.2097 | -1.816 | 0.0041 |  |  |
| length (T3) | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary (T3) | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.230 | 0.917 | 0.206 | 0.000 | 0.088 | 0.111 | 0.056 |
| ts | 0.230 | 0.917 | 0.206 | 0.000 | 0.088 | 0.111 | 0.056 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.185 | 0.958 | 0.150 | 0.000 | 0.000 | 0.000 | 0.000 |
