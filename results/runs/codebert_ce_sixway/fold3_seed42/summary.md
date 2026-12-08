| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.217 | 0.000 | 0.0239 | -0.0239 | -0.008 | 0.0000 | 0.116 [0.024, 0.259] | -0.007 [-0.171, 0.143] |
| codebert_ce_sixway / ts | 0.217 | 0.000 | 0.0048 | -0.0048 | 0.022 | 0.0000 |  |  |
| codebert_ce_sixway / bcts | 0.225 | 0.000 | 0.0074 | -0.0066 | 0.063 | 0.0023 |  |  |
| codebert_ce_sixway / bcts_em | 0.227 | 0.000 | 0.0325 | -0.0325 | -0.034 | 0.0000 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
