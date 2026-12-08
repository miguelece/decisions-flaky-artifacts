| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.132 | 0.000 | 0.0262 | -0.0262 | 0.006 | 0.0006 | 0.039 [-0.027, 0.160] | -0.018 [-0.133, 0.105] |
| laya512_rlcd_advnone_sixway / ts | 0.136 | 0.000 | 0.0033 | -0.0031 | 0.050 | 0.0014 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.169 | 0.000 | 0.0091 | -0.0065 | 0.056 | 0.0026 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.110 | 0.111 | 0.3752 | 0.3752 | -4.427 | 0.0011 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.177 | 0.967 | 0.000 | 0.000 | 0.098 | 0.000 | 0.000 |
