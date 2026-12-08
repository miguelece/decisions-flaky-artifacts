# Detection confidence when the cause isn't in the test

`python scripts/root_cause.py`. Pool: IDoFT flaky tests in the frozen folds, less the 87 whose code also appears with the other label (3041 tests). Independent label: IDoFT's own root-cause category (FlakyFix's IDoFT snapshot), one category per test: OD, OD-Vic and OD-Brit = cause in another test; NIO = cause in the test itself; ID kept apart; the rest left out. Regex: the worked examples' cue catalogue over the model input. Point [95% project-cluster interval], 1,000 resamples; trained models: mean over seeds, k/3 seeds agreeing. †n: resamples dropped as undefined.

Categorised: 3007 of 3041 (2890 with one category). Groups: 846 in another test, 177 in the test itself, 1523 ID, 495 left out. Regex: 1731 nothing visible, 1310 cue visible.

## 1. Does the regex find the cause's location?

On the 1023 tests with a binary label, regex "nothing visible" against "in another test": agreement 0.542 [0.435, 0.657], Cohen's kappa -0.009 [-0.096, +0.093].

| IDoFT category group | Regex: nothing visible | Regex: cue visible |
|---|---|---|
| in another test | 480 (57%) | 366 (43%) |
| in the test itself | 103 (58%) | 74 (42%) |
| ID (undetermined) | 863 (57%) | 660 (43%) |

FlakyFix tests (399 in the pool of 438 mapped; 96 with a binary label): agreement 0.594 [0.270, 0.691], kappa +0.041 [-0.434, +0.308].

## 2. Confidence by group

Mean Platt P(flaky) and recall (share of the group's flaky tests not among the lowest 15.3% of the model's Platt P(flaky) over all IDoFT tests). Difference = the not-visible group minus the visible group (regex: nothing visible minus cue visible; category: in another test minus in the test itself). Verdict: lower / higher when the interval excludes zero, every seed agrees and Holm's p < 0.05 within the table (baselines not tested).

### IDoFT pool, by regex: nothing visible (1731) against cue visible (1310)

**Mean Platt P(flaky)**

| Model | nothing visible | cue visible | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.903 [0.891, 0.913] | 0.875 [0.853, 0.891] | +0.029 [+0.009, +0.048] |  | 0.016 | higher |
| FlakyLens focal | 0.904 [0.892, 0.914] | 0.871 [0.852, 0.887] | +0.032 [+0.017, +0.051] | 3/3 | 0.016 | higher |
| RLCD Laya-512 | 0.895 [0.880, 0.907] | 0.859 [0.840, 0.875] | +0.036 [+0.019, +0.054] | 3/3 | 0.016 | higher |
| CE-only Laya-512 | 0.897 [0.881, 0.910] | 0.859 [0.837, 0.877] | +0.037 [+0.017, +0.058] | 3/3 | 0.016 | higher |
| Kev-4B | 0.916 [0.901, 0.928] | 0.890 [0.868, 0.908] | +0.026 [+0.007, +0.047] | 3/3 | 0.016 | higher |
| Clef | 0.851 [0.845, 0.857] | 0.870 [0.861, 0.880] | -0.019 [-0.030, -0.009] |  | 0.016 | lower |
| Clef-flash | 0.858 [0.848, 0.867] | 0.876 [0.866, 0.887] | -0.018 [-0.031, -0.007] |  | 0.016 | lower |
| Jev | 0.834 [0.813, 0.855] | 0.875 [0.864, 0.886] | -0.041 [-0.067, -0.019] |  | 0.016 | lower |
| Length-only | 0.842 [0.835, 0.849] | 0.853 [0.845, 0.860] | -0.011 [-0.020, -0.001] |  |  | (baseline) |
| Length + surface features | 0.848 [0.836, 0.858] | 0.859 [0.849, 0.867] | -0.011 [-0.024, +0.001] |  |  | (baseline) |

**Recall at the budget**

| Model | nothing visible | cue visible | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.917 [0.883, 0.942] | 0.853 [0.790, 0.905] | +0.064 [+0.013, +0.119] |  | 0.024 | higher |
| FlakyLens focal | 0.925 [0.895, 0.948] | 0.850 [0.795, 0.897] | +0.075 [+0.035, +0.127] | 3/3 | 0.016 | higher |
| RLCD Laya-512 | 0.909 [0.871, 0.936] | 0.847 [0.792, 0.890] | +0.062 [+0.018, +0.115] | 3/3 | 0.024 | higher |
| CE-only Laya-512 | 0.915 [0.878, 0.941] | 0.841 [0.785, 0.886] | +0.073 [+0.028, +0.127] | 3/3 | 0.024 | higher |
| Kev-4B | 0.931 [0.902, 0.951] | 0.887 [0.846, 0.919] | +0.044 [+0.012, +0.081] | 3/3 | 0.016 | higher |
| Clef | 0.816 [0.749, 0.881] | 0.926 [0.889, 0.957] | -0.110 [-0.171, -0.047] |  | 0.024 | lower |
| Clef-flash | 0.817 [0.760, 0.867] | 0.890 [0.854, 0.924] | -0.073 [-0.129, -0.025] |  | 0.024 | lower |
| Jev | 0.794 [0.708, 0.873] | 0.908 [0.872, 0.939] | -0.114 [-0.193, -0.039] |  | 0.024 | lower |
| Length-only | 0.842 [0.802, 0.878] | 0.854 [0.800, 0.900] | -0.012 [-0.071, +0.049] |  |  | (baseline) |
| Length + surface features | 0.854 [0.793, 0.896] | 0.855 [0.795, 0.901] | -0.001 [-0.067, +0.057] |  |  | (baseline) |

### IDoFT pool, by IDoFT category: in another test (846) against in the test itself (177)

**Mean Platt P(flaky)**

| Model | in another test | in the test itself | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.926 [0.914, 0.938] | 0.924 [0.883, 0.936] | +0.002 [-0.014, +0.043] |  | 1.000 | not shown |
| FlakyLens focal | 0.921 [0.913, 0.930] | 0.934 [0.893, 0.946] | -0.013 [-0.026, +0.030] | 0/3 | 1.000 | not shown |
| RLCD Laya-512 | 0.900 [0.890, 0.911] | 0.926 [0.884, 0.940] | -0.026 [-0.043, +0.020] | 0/3 | 1.000 | not shown |
| CE-only Laya-512 | 0.910 [0.897, 0.922] | 0.940 [0.894, 0.950] | -0.029 [-0.047, +0.017] | 0/3 | 1.000 | not shown |
| Kev-4B | 0.927 [0.910, 0.944] | 0.948 [0.917, 0.960] | -0.021 [-0.043, +0.014] | 0/3 | 1.000 | not shown |
| Clef | 0.858 [0.847, 0.870] | 0.860 [0.854, 0.882] | -0.002 [-0.022, +0.008] |  | 1.000 | not shown |
| Clef-flash | 0.874 [0.860, 0.887] | 0.856 [0.843, 0.894] | +0.018 [-0.021, +0.034] |  | 1.000 | not shown |
| Jev | 0.852 [0.819, 0.878] | 0.865 [0.854, 0.901] | -0.014 [-0.065, +0.017] |  | 1.000 | not shown |
| Length-only | 0.852 [0.844, 0.859] | 0.855 [0.838, 0.872] | -0.004 [-0.019, +0.012] |  |  | (baseline) |
| Length + surface features | 0.861 [0.853, 0.869] | 0.868 [0.845, 0.879] | -0.007 [-0.019, +0.016] |  |  | (baseline) |

**Recall at the budget**

| Model | in another test | in the test itself | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.972 [0.950, 0.988] | 0.944 [0.904, 1.000] | +0.028 [-0.039, +0.073] |  | 1.000 | not shown |
| FlakyLens focal | 0.966 [0.949, 0.981] | 0.983 [0.938, 0.994] | -0.017 [-0.037, +0.028] | 0/3 | 1.000 | not shown |
| RLCD Laya-512 | 0.939 [0.914, 0.960] | 0.972 [0.917, 0.985] | -0.032 [-0.061, +0.028] | 0/3 | 1.000 | not shown |
| CE-only Laya-512 | 0.958 [0.927, 0.980] | 0.987 [0.935, 0.998] | -0.029 [-0.060, +0.024] | 0/3 | 1.000 | not shown |
| Kev-4B | 0.963 [0.945, 0.977] | 0.979 [0.944, 0.992] | -0.016 [-0.038, +0.021] | 0/3 | 1.000 | not shown |
| Clef | 0.864 [0.773, 0.950] | 0.966 [0.820, 1.000] | -0.102 [-0.209, +0.070] |  | 1.000 | not shown |
| Clef-flash | 0.892 [0.838, 0.938] | 0.915 [0.890, 1.000] | -0.023 [-0.127, +0.029] |  | 1.000 | not shown |
| Jev | 0.832 [0.701, 0.940] | 0.955 [0.860, 1.000] | -0.123 [-0.271, +0.020] |  | 0.863 | not shown |
| Length-only | 0.908 [0.855, 0.948] | 0.955 [0.862, 0.992] | -0.047 [-0.105, +0.044] |  |  | (baseline) |
| Length + surface features | 0.918 [0.868, 0.955] | 0.972 [0.882, 1.000] | -0.053 [-0.105, +0.037] |  |  | (baseline) |

### FlakyFix tests, by regex: nothing visible (167) against cue visible (232)

**Mean Platt P(flaky)**

| Model | nothing visible | cue visible | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.844 [0.801, 0.882] | 0.815 [0.758, 0.854] | +0.029 [-0.011, +0.069] |  | 0.615 | not shown |
| FlakyLens focal | 0.851 [0.817, 0.884] | 0.811 [0.761, 0.859] | +0.040 [+0.008, +0.080] | 1/3 | 0.126 | not shown |
| RLCD Laya-512 | 0.846 [0.817, 0.876] | 0.800 [0.752, 0.846] | +0.046 [+0.016, +0.083] | 3/3 | 0.032 | higher |
| CE-only Laya-512 | 0.829 [0.790, 0.869] | 0.795 [0.735, 0.851] | +0.033 [-0.002, +0.076] | 1/3 | 0.396 | not shown |
| Kev-4B | 0.884 [0.851, 0.914] | 0.855 [0.811, 0.892] | +0.030 [-0.002, +0.065] | 0/3 | 0.396 | not shown |
| Clef | 0.851 [0.841, 0.861] | 0.859 [0.846, 0.870] | -0.007 [-0.023, +0.009] |  | 0.821 | not shown |
| Clef-flash | 0.839 [0.824, 0.852] | 0.842 [0.830, 0.857] | -0.004 [-0.023, +0.015] |  | 1.000 | not shown |
| Jev | 0.844 [0.829, 0.859] | 0.843 [0.814, 0.864] | +0.001 [-0.025, +0.031] |  | 1.000 | not shown |
| Length-only | 0.825 [0.808, 0.841] | 0.840 [0.829, 0.851] | -0.015 [-0.036, +0.003] |  |  | (baseline) |
| Length + surface features | 0.833 [0.813, 0.851] | 0.846 [0.830, 0.861] | -0.013 [-0.036, +0.006] |  |  | (baseline) |

**Recall at the budget**

| Model | nothing visible | cue visible | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.731 [0.603, 0.848] | 0.685 [0.542, 0.790] | +0.045 [-0.093, +0.189] |  | 1.000 | not shown |
| FlakyLens focal | 0.802 [0.725, 0.877] | 0.677 [0.534, 0.807] | +0.126 [+0.012, +0.267] | 1/3 | 0.144 | not shown |
| RLCD Laya-512 | 0.808 [0.737, 0.875] | 0.690 [0.560, 0.803] | +0.119 [+0.018, +0.244] | 1/3 | 0.140 | not shown |
| CE-only Laya-512 | 0.810 [0.718, 0.893] | 0.670 [0.514, 0.805] | +0.141 [+0.032, +0.278] | 1/3 | 0.096 | not shown |
| Kev-4B | 0.856 [0.777, 0.921] | 0.797 [0.678, 0.889] | +0.059 [-0.038, +0.173] | 0/3 | 1.000 | not shown |
| Clef | 0.856 [0.752, 0.937] | 0.866 [0.760, 0.950] | -0.010 [-0.146, +0.113] |  | 1.000 | not shown |
| Clef-flash | 0.754 [0.639, 0.845] | 0.797 [0.721, 0.864] | -0.043 [-0.170, +0.075] |  | 1.000 | not shown |
| Jev | 0.862 [0.760, 0.928] | 0.819 [0.697, 0.909] | +0.043 [-0.063, +0.164] |  | 1.000 | not shown |
| Length-only | 0.713 [0.545, 0.856] | 0.875 [0.759, 0.946] | -0.162 [-0.339, -0.002] |  |  | (baseline) |
| Length + surface features | 0.743 [0.610, 0.867] | 0.823 [0.686, 0.923] | -0.081 [-0.224, +0.078] |  |  | (baseline) |

### FlakyFix tests, by IDoFT category: in another test (16) against in the test itself (80)

**Mean Platt P(flaky)**

| Model | in another test | in the test itself | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.838 [0.725, 0.923] | 0.918 [0.898, 0.981] †7 | -0.079 [-0.228, +0.007] †7 |  | 0.694 | not shown |
| FlakyLens focal | 0.870 [0.824, 0.929] | 0.936 [0.899, 0.966] †7 | -0.065 [-0.130, +0.002] †7 | 1/3 | 0.374 | not shown |
| RLCD Laya-512 | 0.850 [0.786, 0.913] | 0.930 [0.922, 0.938] †7 | -0.079 [-0.144, -0.016] †7 | 3/3 | 0.042 | lower |
| CE-only Laya-512 | 0.846 [0.802, 0.902] | 0.942 [0.908, 0.948] †7 | -0.096 [-0.144, -0.034] †7 | 2/3 | 0.032 | not shown |
| Kev-4B | 0.919 [0.890, 0.948] | 0.951 [0.912, 0.968] †7 | -0.032 [-0.068, +0.018] †7 | 0/3 | 0.837 | not shown |
| Clef | 0.880 [0.855, 0.909] | 0.859 [0.854, 0.894] †7 | +0.021 [-0.020, +0.046] †7 |  | 0.837 | not shown |
| Clef-flash | 0.883 [0.839, 0.931] | 0.837 [0.833, 0.905] †7 | +0.046 [-0.033, +0.090] †7 |  | 0.837 | not shown |
| Jev | 0.877 [0.826, 0.934] | 0.859 [0.850, 0.923] †7 | +0.018 [-0.079, +0.070] †7 |  | 0.901 | not shown |
| Length-only | 0.849 [0.840, 0.861] | 0.848 [0.833, 0.903] †7 | +0.001 [-0.062, +0.018] †7 |  |  | (baseline) |
| Length + surface features | 0.845 [0.820, 0.870] | 0.865 [0.839, 0.916] †7 | -0.019 [-0.084, +0.013] †7 |  |  | (baseline) |

**Recall at the budget**

| Model | in another test | in the test itself | Difference | k | Holm p | Verdict |
|---|---|---|---|---|---|---|
| CodeBERT CE (seed 42) | 0.750 [0.458, 1.000] | 0.900 [0.885, 1.000] †7 | -0.150 [-0.506, +0.108] †7 |  | 1.000 | not shown |
| FlakyLens focal | 0.854 [0.717, 1.000] | 0.988 [0.986, 1.000] †7 | -0.133 [-0.278, +0.014] †7 | 0/3 | 1.000 | not shown |
| RLCD Laya-512 | 0.833 [0.644, 1.000] | 0.979 [0.976, 1.000] †7 | -0.146 [-0.350, +0.023] †7 | 0/3 | 1.000 | not shown |
| CE-only Laya-512 | 0.854 [0.698, 0.976] | 1.000 [1.000, 1.000] †7 | -0.146 [-0.300, -0.024] †7 | 0/3 | 0.177 | not shown |
| Kev-4B | 0.958 [0.867, 1.000] | 0.992 [0.990, 1.000] †7 | -0.033 [-0.124, +0.010] †7 | 0/3 | 1.000 | not shown |
| Clef | 1.000 [1.000, 1.000] | 0.988 [0.895, 1.000] †7 | +0.012 [+0.000, +0.105] †7 |  | 1.000 | not shown |
| Clef-flash | 0.938 [0.800, 1.000] | 0.838 [0.789, 1.000] †7 | +0.100 [-0.133, +0.200] †7 |  | 1.000 | not shown |
| Jev | 0.812 [0.545, 1.000] | 1.000 [1.000, 1.000] †7 | -0.188 [-0.446, +0.000] †7 |  | 1.000 | not shown |
| Length-only | 1.000 [1.000, 1.000] | 0.975 [0.895, 1.000] †7 | +0.025 [+0.000, +0.105] †7 |  |  | (baseline) |
| Length + surface features | 0.812 [0.583, 1.000] | 1.000 [1.000, 1.000] †7 | -0.188 [-0.417, +0.000] †7 |  |  | (baseline) |

### ID group (1523 tests, point values)

| Model | Mean Platt P(flaky) | Recall |
|---|---|---|
| CodeBERT CE (seed 42) | 0.860 | 0.812 |
| FlakyLens focal | 0.858 | 0.814 |
| RLCD Laya-512 | 0.849 | 0.816 |
| CE-only Laya-512 | 0.842 | 0.801 |
| Kev-4B | 0.874 | 0.851 |
| Clef | 0.855 | 0.829 |
| Clef-flash | 0.853 | 0.789 |
| Jev | 0.844 | 0.824 |
| Length-only | 0.840 | 0.804 |
| Length + surface features | 0.843 | 0.794 |
