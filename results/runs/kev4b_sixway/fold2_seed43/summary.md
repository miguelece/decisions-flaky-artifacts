| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.104 | -0.004 | 0.0301 | -0.0263 | -0.017 | 0.0003 | 0.019 [-0.009, 0.126] | -0.035 [-0.133, 0.074] |
| kev4b_sixway / ts | 0.105 | 0.064 | 0.0203 | -0.0079 | 0.006 | 0.0015 |  |  |
| kev4b_sixway / bcts | 0.124 | -0.007 | 0.0200 | -0.0076 | 0.001 | 0.0028 |  |  |
| kev4b_sixway / bcts_em | 0.116 | -0.006 | 0.0232 | -0.0171 | 0.009 | 0.0021 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
