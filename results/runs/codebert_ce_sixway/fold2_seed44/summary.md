| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.092 | -0.016 | 0.0383 | -0.0240 | -0.218 | 0.0005 | 0.007 [-0.015, 0.105] | -0.047 [-0.127, 0.046] |
| codebert_ce_sixway / ts | 0.093 | -0.017 | 0.0167 | -0.0013 | -0.166 | 0.0012 |  |  |
| codebert_ce_sixway / bcts | 0.095 | 0.010 | 0.0190 | -0.0000 | -0.211 | 0.0020 |  |  |
| codebert_ce_sixway / bcts_em | 0.095 | 0.004 | 0.0353 | 0.0337 | -0.244 | 0.0020 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.173 | 0.977 | 0.000 | 0.062 | 0.000 | 0.000 | 0.000 |
