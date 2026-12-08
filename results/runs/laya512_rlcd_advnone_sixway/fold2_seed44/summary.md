| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.105 | 0.000 | 0.0295 | -0.0285 | -0.007 | 0.0005 | 0.021 [0.002, 0.086] | -0.034 [-0.142, 0.038] |
| laya512_rlcd_advnone_sixway / ts | 0.105 | 0.000 | 0.0152 | -0.0105 | 0.026 | 0.0013 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.112 | -0.013 | 0.0187 | -0.0078 | 0.005 | 0.0021 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.097 | -0.013 | 0.0204 | -0.0102 | -0.007 | 0.0019 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.981 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
