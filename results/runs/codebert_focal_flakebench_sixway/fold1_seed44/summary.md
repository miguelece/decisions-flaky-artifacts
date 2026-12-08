| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| codebert_focal_flakebench_sixway / raw | 0.097 | 0.122 | 0.3732 | 0.3732 | -4.389 | 0.0014 | 0.036 [-0.010, 0.151] | 0.024 [-0.050, 0.140] |
| codebert_focal_flakebench_sixway / ts | 0.094 | 0.101 | 0.2082 | 0.2082 | -2.274 | 0.0010 |  |  |
| codebert_focal_flakebench_sixway / bcts | 0.110 | 0.079 | 0.0156 | -0.0086 | 0.010 | 0.0016 |  |  |
| codebert_focal_flakebench_sixway / bcts_em | 0.053 | -0.004 | 0.0474 | 0.0474 | -0.121 | 0.0003 |  |  |
| length (T3) | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary (T3) | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.220 | 0.934 | 0.208 | 0.000 | 0.000 | 0.133 | 0.046 |
| ts | 0.220 | 0.934 | 0.208 | 0.000 | 0.000 | 0.133 | 0.046 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
