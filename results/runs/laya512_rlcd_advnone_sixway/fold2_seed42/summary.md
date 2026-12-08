| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.099 | -0.004 | 0.0314 | -0.0246 | -0.030 | 0.0006 | 0.015 [-0.007, 0.085] | -0.040 [-0.133, 0.045] |
| laya512_rlcd_advnone_sixway / ts | 0.111 | 0.064 | 0.0169 | -0.0056 | -0.012 | 0.0009 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.111 | 0.000 | 0.0141 | -0.0076 | 0.008 | 0.0008 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.101 | 0.000 | 0.0209 | -0.0180 | -0.005 | 0.0007 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
