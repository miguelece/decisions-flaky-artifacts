| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.118 | 0.022 | 0.0376 | -0.0145 | -0.221 | 0.0012 | 0.025 [-0.051, 0.137] | -0.031 [-0.153, 0.074] |
| laya512_rlcd_advnone_sixway / ts | 0.119 | 0.061 | 0.0151 | 0.0096 | -0.134 | 0.0024 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.130 | -0.008 | 0.0118 | -0.0024 | 0.005 | 0.0021 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.098 | 0.135 | 0.2174 | 0.2174 | -1.933 | 0.0015 |  |  |
| length | 0.093 | 0.000 | 0.0021 | 0.0019 | 0.021 | 0.0004 | | |
| length+boundary | 0.149 | 0.212 | 0.0044 | 0.0024 | 0.062 | 0.0020 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.184 | 0.976 | 0.000 | 0.125 | 0.000 | 0.000 | 0.000 |
| ts | 0.184 | 0.976 | 0.000 | 0.125 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.200 | 0.945 | 0.000 | 0.140 | 0.118 | 0.000 | 0.000 |
