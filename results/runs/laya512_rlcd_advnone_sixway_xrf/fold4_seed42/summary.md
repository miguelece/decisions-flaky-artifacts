| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.122 | 0.096 | 0.0315 | -0.0126 | -0.081 | 0.0026 | 0.030 [-0.047, 0.166] | -0.027 [-0.153, 0.100] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.125 | 0.087 | 0.0202 | 0.0121 | -0.080 | 0.0028 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.151 | 0.000 | 0.0121 | -0.0067 | 0.056 | 0.0025 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.081 | 0.112 | 0.2994 | 0.2994 | -3.233 | 0.0009 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.203 | 0.980 | 0.000 | 0.235 | 0.000 | 0.000 | 0.000 |
| ts | 0.203 | 0.980 | 0.000 | 0.235 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.167 | 0.929 | 0.000 | 0.000 | 0.073 | 0.000 | 0.000 |
