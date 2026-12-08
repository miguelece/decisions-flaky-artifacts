| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ls_sixway / raw | 0.167 | 0.000 | 0.0387 | 0.0387 | -0.030 | 0.0004 | 0.066 [0.009, 0.140] | -0.056 [-0.212, 0.058] |
| codebert_ls_sixway / ts | 0.167 | 0.000 | 0.0055 | -0.0055 | 0.008 | 0.0000 |  |  |
| codebert_ls_sixway / bcts | 0.166 | 0.000 | 0.0112 | -0.0046 | 0.054 | 0.0023 |  |  |
| codebert_ls_sixway / bcts_em | 0.164 | 0.000 | 0.0359 | 0.0354 | 0.019 | 0.0024 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
