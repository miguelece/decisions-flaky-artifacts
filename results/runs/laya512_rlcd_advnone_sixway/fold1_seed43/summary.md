| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_sixway / raw | 0.101 | 0.000 | 0.0260 | -0.0183 | 0.000 | 0.0014 | 0.040 [-0.004, 0.214] | 0.028 [-0.024, 0.190] |
| laya512_rlcd_advnone_sixway / ts | 0.104 | 0.000 | 0.0249 | -0.0041 | -0.019 | 0.0012 |  |  |
| laya512_rlcd_advnone_sixway / bcts | 0.096 | 0.000 | 0.0258 | -0.0039 | -0.017 | 0.0014 |  |  |
| laya512_rlcd_advnone_sixway / bcts_em | 0.062 | -0.019 | 0.1710 | 0.1710 | -1.186 | 0.0005 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.163 | 0.977 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
