| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_ce_sixway_xrf / raw | 0.094 | 0.016 | 0.0363 | -0.0249 | -0.147 | 0.0002 | 0.010 [-0.005, 0.073] | -0.045 [-0.142, 0.036] |
| codebert_ce_sixway_xrf / ts | 0.094 | 0.014 | 0.0159 | -0.0021 | -0.115 | 0.0008 |  |  |
| codebert_ce_sixway_xrf / bcts | 0.096 | 0.004 | 0.0204 | 0.0032 | -0.245 | 0.0012 |  |  |
| codebert_ce_sixway_xrf / bcts_em | 0.094 | 0.104 | 0.1260 | 0.1260 | -0.798 | 0.0016 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.163 | 0.980 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.172 | 0.976 | 0.000 | 0.057 | 0.000 | 0.000 | 0.000 |
