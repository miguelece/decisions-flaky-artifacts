| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| laya512_rlcd_advnone_idoft / raw | 0.951 | 0.115 | 0.0803 | 0.0681 | 0.063 | 0.0253 | 0.059 [0.018, 0.127] | 0.082 [0.012, 0.165] |
| laya512_rlcd_advnone_idoft / ts | 0.951 | 0.115 | 0.0451 | 0.0206 | 0.114 | 0.0250 |  |  |
| laya512_rlcd_advnone_idoft / platt | 0.951 | 0.196 | 0.0391 | 0.0071 | 0.139 | 0.0249 |  |  |
| laya512_rlcd_advnone_idoft / platt_em | 0.951 | 0.151 | 0.0425 | 0.0239 | 0.128 | 0.0247 |  |  |
| laya512_rlcd_advnone_idoft / known_prior | 0.951 | 0.115 | 0.0853 | 0.0739 | 0.051 | 0.0265 |  |  |
| length | 0.892 | 0.000 | 0.0449 | -0.0100 | 0.006 | 0.0021 | | |
| length+boundary | 0.869 | 0.000 | 0.0501 | -0.0011 | -0.003 | 0.0029 | | |
