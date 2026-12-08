| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone / raw | 0.067 | 0.000 | 0.0150 | -0.0149 | 0.000 | 0.0001 | 0.006 [-0.030, 0.101] | -0.006 [-0.073, 0.086] |
| laya512_rlcd_advnone / ts | 0.067 | 0.000 | 0.0046 | -0.0036 | 0.005 | 0.0002 |  |  |
| laya512_rlcd_advnone / platt | 0.067 | -0.004 | 0.0266 | 0.0050 | -0.071 | 0.0005 |  |  |
| laya512_rlcd_advnone / platt_em | 0.067 | 0.056 | 0.0752 | 0.0702 | -0.578 | 0.0006 |  |  |
| laya512_rlcd_advnone / known_prior | 0.067 | 0.000 | 0.0137 | -0.0135 | 0.001 | 0.0001 |  |  |
| length | 0.061 | 0.000 | 0.0080 | -0.0003 | -0.001 | 0.0002 | | |
| length+boundary | 0.073 | 0.045 | 0.0114 | 0.0002 | -0.012 | 0.0008 | | |
