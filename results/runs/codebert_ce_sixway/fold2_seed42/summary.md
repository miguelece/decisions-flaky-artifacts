| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway / raw | 0.076 | 0.038 | 0.0357 | -0.0195 | -0.167 | 0.0009 | -0.008 [-0.035, 0.068] | -0.063 [-0.141, 0.006] |
| codebert_ce_sixway / ts | 0.077 | 0.028 | 0.0203 | 0.0004 | -0.158 | 0.0012 |  |  |
| codebert_ce_sixway / bcts | 0.082 | 0.031 | 0.0198 | -0.0012 | -0.134 | 0.0013 |  |  |
| codebert_ce_sixway / bcts_em | 0.085 | 0.110 | 0.0642 | 0.0642 | -0.338 | 0.0012 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.173 | 0.979 | 0.059 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.976 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
