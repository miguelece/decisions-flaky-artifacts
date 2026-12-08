# Zero-shot Clef, Clef-flash and Jev

> **Superseded (2026-11-02).** Six-way BCTS rows use the default fit; models ranked on pooled AUPRC. Use results/per_category/per_category.md (categorization, fix-absent BCTS); results/fold_detection/fold_detection.md (detection, fold-averaged); results/decisions/decisions.md (hosted BCTS for decisions) instead.

Calibration fitted per fold on validation ids only; test folds pooled. Raw = probabilities as returned. Baseline comparisons use raw AUPRC (project-clustered paired bootstrap, 1,000 resamples).

| Model | Spend (USD) |
|---|---|
| clef | 1.7617 |
| clef-flash | 0.6606 |
| jev | 0.4841 |

## clef: flakebench, binary question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef flakebench flaky / raw | 0.116 | 0.189 | 0.1231 | 0.1231 | -1.149 | 0.0016 | 0.041 [0.008, 0.091] | -0.017 [-0.080, 0.041] |
| clef flakebench flaky / ts | 0.114 | 0.189 | 0.0897 | 0.0897 | -1.107 | 0.0016 |  |  |
| clef flakebench flaky / platt | 0.105 | -0.002 | 0.0106 | -0.0067 | 0.032 | 0.0014 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.063 / -1.150 | 0.116 / -1.060 | 0.170 / -1.383 | 0.155 / -1.005 |
| ts | 0.063 / -1.112 | 0.116 / -1.000 | 0.170 / -1.399 | 0.155 / -0.920 |
| platt | 0.063 / -0.028 | 0.116 / 0.034 | 0.170 / 0.055 | 0.155 / 0.068 |

## clef: flakebench, six-way question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef flakebench category / raw | 0.127 | 0.188 | 0.2037 | 0.2037 | -2.514 | 0.0017 | 0.052 [0.018, 0.103] | -0.006 [-0.077, 0.052] |
| clef flakebench category / ts | 0.131 | 0.184 | 0.1425 | 0.1425 | -2.176 | 0.0016 |  |  |
| clef flakebench category / bcts | 0.127 | 0.068 | 0.0142 | -0.0044 | 0.023 | 0.0017 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.254 | 0.933 | 0.159 | 0.158 | 0.102 | 0.115 | 0.053 |
| ts | 0.254 | 0.933 | 0.159 | 0.158 | 0.102 | 0.115 | 0.053 |
| bcts | 0.179 | 0.982 | 0.045 | 0.000 | 0.000 | 0.049 | 0.000 |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.112 / -1.776 | 0.179 / -2.447 | 0.210 / -3.048 | 0.107 / -2.816 |
| ts | 0.112 / -1.394 | 0.178 / -2.081 | 0.207 / -2.759 | 0.108 / -2.505 |
| bcts | 0.108 / -0.010 | 0.174 / 0.004 | 0.180 / 0.061 | 0.118 / 0.039 |

## clef: idoft, binary question (3693 tests, 3128 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef idoft flaky / raw | 0.854 | 0.037 | 0.6693 | -0.6684 | -3.719 | 0.0008 | -0.027 [-0.057, 0.008] | -0.019 [-0.059, 0.026] |
| clef idoft flaky / ts | 0.853 | 0.037 | 0.3470 | -0.3470 | -0.929 | 0.0000 |  |  |
| clef idoft flaky / platt | 0.850 | 0.000 | 0.0172 | 0.0109 | -0.012 | 0.0004 |  |  |
| length | 0.881 | 0.000 | 0.0192 | -0.0020 | 0.001 | 0.0008 | | |
| length+boundary | 0.873 | 0.000 | 0.0241 | 0.0045 | -0.009 | 0.0007 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.871 / -4.137 | 0.899 / -3.685 | 0.871 / -4.141 | 0.780 / -3.081 |
| ts | 0.871 / -1.055 | 0.899 / -1.007 | 0.871 / -1.007 | 0.780 / -0.708 |
| platt | 0.871 / -0.029 | 0.798 / -0.002 | 0.871 / -0.004 | 0.780 / -0.019 |

## clef-flash: flakebench, binary question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef-flash flakebench flaky / raw | 0.075 | 0.082 | 0.2027 | 0.2027 | -1.616 | 0.0007 | 0.000 [-0.022, 0.026] | -0.058 [-0.115, -0.017] |
| clef-flash flakebench flaky / ts | 0.074 | 0.082 | 0.0717 | 0.0683 | -0.897 | 0.0007 |  |  |
| clef-flash flakebench flaky / platt | 0.070 | 0.000 | 0.0112 | -0.0054 | 0.006 | 0.0002 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.061 / -1.453 | 0.065 / -1.753 | 0.112 / -1.540 | 0.083 / -1.723 |
| ts | 0.061 / -0.791 | 0.065 / -0.976 | 0.112 / -0.826 | 0.083 / -0.999 |
| platt | 0.061 / -0.012 | 0.065 / -0.002 | 0.112 / 0.022 | 0.083 / 0.016 |

## clef-flash: flakebench, six-way question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef-flash flakebench category / raw | 0.100 | 0.125 | 0.4280 | 0.4280 | -6.915 | 0.0013 | 0.026 [0.001, 0.066] | -0.032 [-0.092, 0.016] |
| clef-flash flakebench category / ts | 0.102 | 0.132 | 0.3315 | 0.3315 | -5.566 | 0.0013 |  |  |
| clef-flash flakebench category / bcts | 0.100 | -0.005 | 0.0131 | -0.0040 | 0.012 | 0.0012 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.208 | 0.870 | 0.136 | 0.094 | 0.065 | 0.044 | 0.036 |
| ts | 0.208 | 0.870 | 0.136 | 0.094 | 0.065 | 0.044 | 0.036 |
| bcts | 0.164 | 0.983 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.136 / -5.722 | 0.125 / -7.006 | 0.123 / -7.413 | 0.090 / -7.567 |
| ts | 0.134 / -4.108 | 0.128 / -5.217 | 0.121 / -6.368 | 0.091 / -6.638 |
| bcts | 0.127 / 0.029 | 0.110 / -0.031 | 0.120 / 0.040 | 0.099 / 0.010 |

## clef-flash: idoft, binary question (3693 tests, 3128 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| clef-flash idoft flaky / raw | 0.893 | 0.054 | 0.6087 | -0.6087 | -2.891 | 0.0023 | 0.012 [-0.015, 0.037] | 0.021 [-0.018, 0.057] |
| clef-flash idoft flaky / ts | 0.889 | 0.054 | 0.3470 | -0.3470 | -0.929 | 0.0000 |  |  |
| clef-flash idoft flaky / platt | 0.883 | 0.000 | 0.0425 | 0.0170 | -0.005 | 0.0028 |  |  |
| length | 0.881 | 0.000 | 0.0192 | -0.0020 | 0.001 | 0.0008 | | |
| length+boundary | 0.873 | 0.000 | 0.0241 | 0.0045 | -0.009 | 0.0007 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.893 / -3.235 | 0.937 / -2.856 | 0.870 / -3.223 | 0.865 / -2.385 |
| ts | 0.893 / -1.055 | 0.937 / -1.007 | 0.870 / -1.007 | 0.865 / -0.708 |
| platt | 0.893 / -0.014 | 0.937 / 0.047 | 0.870 / -0.057 | 0.865 / -0.002 |

## jev: flakebench, binary question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| jev flakebench flaky / raw | 0.100 | 0.175 | 0.2035 | 0.2035 | -1.949 | 0.0013 | 0.026 [-0.002, 0.067] | -0.033 [-0.092, 0.018] |
| jev flakebench flaky / ts | 0.100 | 0.175 | 0.1407 | 0.1407 | -1.753 | 0.0013 |  |  |
| jev flakebench flaky / platt | 0.098 | 0.000 | 0.0122 | -0.0071 | 0.025 | 0.0011 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.074 / -1.632 | 0.095 / -2.155 | 0.128 / -2.046 | 0.140 / -1.972 |
| ts | 0.074 / -1.458 | 0.095 / -1.905 | 0.128 / -1.890 | 0.140 / -1.768 |
| platt | 0.074 / -0.005 | 0.095 / 0.021 | 0.128 / 0.038 | 0.140 / 0.047 |

## jev: flakebench, six-way question (8210 tests, 276 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| jev flakebench category / raw | 0.130 | 0.210 | 0.1973 | 0.1973 | -3.135 | 0.0019 | 0.055 [0.022, 0.106] | -0.003 [-0.074, 0.058] |
| jev flakebench category / ts | 0.129 | 0.205 | 0.2216 | 0.2216 | -3.283 | 0.0019 |  |  |
| jev flakebench category / bcts | 0.130 | 0.067 | 0.0154 | -0.0051 | 0.009 | 0.0015 |  |  |
| length | 0.075 | 0.000 | 0.0024 | 0.0010 | 0.016 | 0.0004 | | |
| length+boundary | 0.133 | 0.173 | 0.0028 | 0.0011 | 0.043 | 0.0015 | | |

| Method | Macro-F1 (six-way, pooled) | non-flaky | async wait | concurrency | time | unordered collections | test order dependency |
|---|---|---|---|---|---|---|---|
| raw | 0.248 | 0.915 | 0.176 | 0.115 | 0.123 | 0.111 | 0.047 |
| ts | 0.248 | 0.915 | 0.176 | 0.115 | 0.123 | 0.111 | 0.047 |
| bcts | 0.174 | 0.982 | 0.059 | 0.000 | 0.000 | 0.000 | 0.000 |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.113 / -2.245 | 0.126 / -3.165 | 0.168 / -3.915 | 0.142 / -3.252 |
| ts | 0.114 / -2.254 | 0.132 / -3.166 | 0.173 / -4.113 | 0.142 / -3.645 |
| bcts | 0.115 / -0.036 | 0.150 / -0.057 | 0.187 / 0.077 | 0.158 / 0.056 |

## jev: idoft, binary question (3693 tests, 3128 flaky)

| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |
|---|---|---|---|---|---|---|---|---|
| jev idoft flaky / raw | 0.890 | 0.106 | 0.5796 | -0.5796 | -2.692 | 0.0024 | 0.009 [-0.016, 0.032] | 0.018 [-0.012, 0.050] |
| jev idoft flaky / ts | 0.889 | 0.106 | 0.3470 | -0.3470 | -0.929 | 0.0000 |  |  |
| jev idoft flaky / platt | 0.880 | -0.009 | 0.0588 | 0.0040 | -0.054 | 0.0023 |  |  |
| length | 0.881 | 0.000 | 0.0192 | -0.0020 | 0.001 | 0.0008 | | |
| length+boundary | 0.873 | 0.000 | 0.0241 | 0.0045 | -0.009 | 0.0007 | | |

Per fold (AUPRC / Brier skill):

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| raw | 0.893 / -3.137 | 0.940 / -2.514 | 0.876 / -3.157 | 0.847 / -2.112 |
| ts | 0.893 / -1.055 | 0.940 / -1.007 | 0.876 / -1.007 | 0.847 / -0.708 |
| platt | 0.893 / -0.131 | 0.940 / 0.031 | 0.876 / -0.116 | 0.847 / -0.017 |
