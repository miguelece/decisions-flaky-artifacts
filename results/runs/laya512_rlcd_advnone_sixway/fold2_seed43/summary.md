| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.082 | 0.000 | 0.0309 | -0.0283 | -0.021 | 0.0002 | -0.002 [-0.017, 0.050] | -0.057 [-0.153, 0.017] |
| laya512_rlcd_advnone_sixway / ts | 0.085 | 0.000 | 0.0124 | -0.0060 | 0.004 | 0.0011 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.087 | 0.055 | 0.0188 | -0.0011 | -0.081 | 0.0015 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.088 | 0.044 | 0.0174 | 0.0132 | -0.242 | 0.0016 |  |  |
| length | 0.084 | 0.000 | 0.0043 | -0.0028 | 0.016 | 0.0005 | | |
| length+boundary | 0.139 | 0.205 | 0.0048 | -0.0035 | 0.052 | 0.0019 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.163 | 0.979 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.162 | 0.973 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
