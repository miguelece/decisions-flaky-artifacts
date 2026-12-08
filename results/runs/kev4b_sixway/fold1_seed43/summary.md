| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| kev4b_sixway / raw | 0.129 | 0.119 | 0.0330 | -0.0223 | -0.052 | 0.0013 | 0.068 [0.035, 0.214] | 0.055 [0.006, 0.197] |
| kev4b_sixway / ts | 0.125 | 0.104 | 0.0183 | -0.0018 | -0.029 | 0.0012 |  |  |
| kev4b_sixway / bcts | 0.118 | 0.140 | 0.0234 | -0.0058 | -0.034 | 0.0014 |  |  |
| kev4b_sixway / bcts_em | 0.079 | 0.074 | 0.2086 | 0.2086 | -1.695 | 0.0009 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.316 | 0.981 | 0.250 | 0.667 | 0.000 | 0.000 | 0.000 |
| ts | 0.316 | 0.981 | 0.250 | 0.667 | 0.000 | 0.000 | 0.000 |
| bcts | 0.335 | 0.981 | 0.182 | 0.667 | 0.000 | 0.182 | 0.000 |
| bcts_em | 0.221 | 0.953 | 0.111 | 0.000 | 0.000 | 0.167 | 0.097 |
