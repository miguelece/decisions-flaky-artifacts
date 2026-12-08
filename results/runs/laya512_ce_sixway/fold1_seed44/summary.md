| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_ce_sixway / raw | 0.082 | 0.000 | 0.0264 | -0.0264 | -0.014 | 0.0005 | 0.021 [-0.020, 0.147] | 0.009 [-0.047, 0.129] |
| laya512_ce_sixway / ts | 0.082 | 0.000 | 0.0032 | -0.0032 | 0.010 | 0.0006 |  |  |
| laya512_ce_sixway / bcts | 0.070 | 0.025 | 0.0113 | 0.0015 | -0.040 | 0.0009 |  |  |
| laya512_ce_sixway / bcts_em | 0.059 | 0.039 | 0.4238 | 0.4238 | -5.482 | 0.0004 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| ts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts | 0.164 | 0.982 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| bcts_em | 0.162 | 0.895 | 0.080 | 0.000 | 0.000 | 0.000 | 0.000 |
