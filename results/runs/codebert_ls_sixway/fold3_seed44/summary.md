| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.258 | 0.000 | 0.0397 | 0.0397 | -0.021 | 0.0001 | 0.157 [0.033, 0.260] | 0.035 [-0.161, 0.188] |
| codebert_ls_sixway / ts | 0.256 | 0.000 | 0.0056 | -0.0056 | 0.015 | 0.0000 |  |  |
| codebert_ls_sixway / bcts | 0.257 | 0.000 | 0.0098 | -0.0031 | 0.103 | 0.0042 |  |  |
| codebert_ls_sixway / bcts_em | 0.241 | 0.000 | 0.9629 | 0.9629 | -29.469 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.002 | 0.000 | 0.000 | 0.000 | 0.000 | 0.010 | 0.000 |
