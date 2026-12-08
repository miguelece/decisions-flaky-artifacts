| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.234 | 0.000 | 0.0270 | -0.0270 | -0.004 | 0.0000 | 0.133 [0.038, 0.239] | 0.011 [-0.176, 0.146] |
| codebert_ce_sixway / ts | 0.241 | 0.000 | 0.0134 | -0.0049 | 0.051 | 0.0026 |  |  |
| codebert_ce_sixway / bcts | 0.236 | 0.000 | 0.0069 | -0.0021 | 0.100 | 0.0031 |  |  |
| codebert_ce_sixway / bcts_em | 0.240 | 0.268 | 0.0997 | 0.0997 | -0.282 | 0.0039 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
