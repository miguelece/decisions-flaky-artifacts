| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway_xrf / raw | 0.098 | 0.045 | 0.0345 | -0.0226 | -0.069 | 0.0014 | 0.013 [-0.011, 0.082] | -0.041 [-0.147, 0.044] |
| laya512_rlcd_advnone_sixway_xrf / ts | 0.099 | 0.069 | 0.0161 | -0.0025 | -0.041 | 0.0013 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts | 0.102 | 0.069 | 0.0191 | -0.0011 | -0.082 | 0.0012 |  |  |
| laya512_rlcd_advnone_sixway_xrf / bcts_em | 0.108 | 0.112 | 0.0182 | 0.0119 | -0.177 | 0.0019 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.174 | 0.980 | 0.065 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.174 | 0.980 | 0.065 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.179 | 0.978 | 0.095 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.188 | 0.976 | 0.151 | 0.000 | 0.000 | 0.000 | 0.000 |
