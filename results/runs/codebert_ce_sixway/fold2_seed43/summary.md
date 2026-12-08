| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.103 | 0.000 | 0.0292 | -0.0291 | -0.015 | 0.0000 | 0.019 [-0.003, 0.102] | -0.036 [-0.152, 0.067] |
| codebert_ce_sixway / ts | 0.103 | 0.000 | 0.0078 | -0.0052 | 0.029 | 0.0012 |  |  |
| codebert_ce_sixway / bcts | 0.105 | 0.000 | 0.0110 | -0.0022 | 0.012 | 0.0019 |  |  |
| codebert_ce_sixway / bcts_em | 0.102 | 0.003 | 0.0471 | 0.0471 | -0.195 | 0.0021 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
