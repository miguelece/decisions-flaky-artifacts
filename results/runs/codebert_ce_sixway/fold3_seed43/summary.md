| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.237 | 0.000 | 0.0278 | -0.0278 | 0.009 | 0.0007 | 0.136 [0.024, 0.269] | 0.014 [-0.164, 0.166] |
| codebert_ce_sixway / ts | 0.238 | 0.000 | 0.0082 | -0.0054 | 0.080 | 0.0037 |  |  |
| codebert_ce_sixway / bcts | 0.238 | 0.000 | 0.0067 | -0.0051 | 0.088 | 0.0035 |  |  |
| codebert_ce_sixway / bcts_em | 0.250 | 0.000 | 0.0058 | -0.0058 | 0.108 | 0.0041 |  |  |
| length | 0.101 | 0.000 | 0.0144 | 0.0052 | 0.029 | 0.0011 | | |
| length+boundary | 0.223 | 0.235 | 0.0140 | 0.0052 | 0.075 | 0.0028 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
