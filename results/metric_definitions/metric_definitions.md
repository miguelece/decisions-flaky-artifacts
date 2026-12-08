# Metric definitions checked in code

`python scripts/metric_definitions.py {brier,mcc,prevalence,report}`. Brier skill's reference follows the rule fixed on 2026-11-01: each test fold's own share, and for categories each category's share in that fold. Training-share skill is shown beside it for ReproFlake, the category transfer and the prevalence experiments (2026-11-03). The second preliminary analysis keeps its published numbers.

## Definitions in the code

| What | Where | Definition |
|---|---|---|
| Brier skill, binary | `src/eval/metrics.py:90` | 1 - Brier / Brier of a constant forecast at the evaluated set's own flaky rate (or a given rate). |
| Brier skill, binary, per-fold runs | `src/pipeline.py:310` | Each fold's run is scored alone, so its reference is that fold's own flaky share: the rule. |
| Brier skill, binary, pooled scorers | `scripts/context_score.py:155` | Scorers that pool the four test folds first (the context experiment's IDoFT rows, the rerun-noise analysis) use the pooled share. |
| Brier skill, ReproFlake four-way (ReproFlake study) | `scripts/reproflake_scores.py:163` | Reference: each test's fold's training shares (multi-class Brier). |
| Brier skill, ReproFlake four-way (context experiment) | `scripts/context_score.py:131` | The same training-share reference for the context experiment's arms and differences. |
| Brier skill, category transfer's mapped classes | `scripts/category_transfer_score.py:225` | The target's training shares over the mapped classes. |
| Brier skill, prevalence draws | `scripts/prevalence.py:113` | Each pooled draw's own share: the rule up to rounding of each fold's share. |
| ECE bins | `src/eval/metrics.py:19` | 15 bins everywhere. |
| ECE binning | `src/eval/metrics.py:27` | Equal-width on [0, 1] (the default) or equal-mass by rank; under equal-mass, tied scores may straddle a bin edge and a stable sort decides. |
| ECE | `src/eval/metrics.py:41` | Sum over bins of the bin's share times |mean score - observed rate|. |
| ECE populations | `src/eval/metrics.py:161` | Top-label ECE (confidence max(p, 1-p) against correctness), flaky-class ECE (P(flaky) against the flaky rate, all evaluated tests), class-wise ECE (mean of per-class ECEs); each equal-width and equal-mass. |
| ECE, flaky tests alone | `src/eval/metrics.py:208` | 'Flaky-only' ECE is computed on the flaky tests alone. |
| Small bins | `src/eval/metrics.py:21` | Bins under 10 predictions are flagged. |
| Macro-F1 | `src/eval/metrics.py:123` | Pooled over the four test folds; the per-fold mean is returned beside it. Every reported macro-F1 is pooled. |
| Macro-F1, ReproFlake four-way | `scripts/reproflake_scores.py:146` | Pooled. |
| Macro-F1, flaky-only (FlakeBench) and ID/OD/TD | `src/pipeline.py:352` | Pooled. |
| MCC threshold | `src/eval/metrics.py:165` | 0.5 on whatever probabilities are passed (raw or calibrated); MCC is computed on those labels. |
| MCC | `src/eval/metrics.py:173` | None with one class only. |
| Prevalence robustness, as published | `scripts/prevalence.py:58` | Flaky-class ECE over all tests decides (project decision, 2026-10-19); flaky-only ECE reported only. |
| Prevalence robustness rule, as published | `scripts/prevalence.py:164` | The mean at every share inside the 85%-share draw interval. |
| Prevalence figure caption | `scripts/figures.py:326` | The figure plots flaky-class ECE. |

## Brier skill under the rule

1,000 project resamples (the published draws). Intervals: published = project-only with the published fits; two-level = projects, seeds and Jev's runs drawn and calibrators refitted (`two_level.py`). The published-reference rows reproduce the ReproFlake scores, the two-level context rows and the category transfer exactly (the part stops otherwise). A fine-tuned verdict needs 3/3 seeds, as published.

### ReproFlake four-way: each model's Brier skill against zero

Published reference: each fold's training shares. Rule: each test fold's own shares. Trained models: seed mean ± SD; Jev: run 1 (the published answers), its repeat run enters the two-level interval.

| Cell | Method | Published reference | Rule (own fold shares) | Rule, 95% interval (published / two-level) | k/3 above / below | Verdict, published → rule |
|---|---|---|---|---|---|---|
| reproflake / CodeBERT CE / level | raw | 0.146 ± 0.059 | -0.121 ± 0.078 | -0.121 [-1.092, 0.103] / -0.121 [-1.123, 0.135] | 0 / 0 | level → level |
| reproflake / CodeBERT CE / level | bcts | 0.110 ± 0.035 | -0.168 ± 0.046 | -0.168 [-1.143, 0.064] / -0.168 [-1.395, 0.061] | 0 / 0 | level → level |
| reproflake / FlakyLens focal / level | raw | -0.014 ± 0.105 | -0.331 ± 0.137 | -0.331 [-1.908, -0.118] / -0.331 [-2.011, -0.090] | 0 / 2 | level → level |
| reproflake / FlakyLens focal / level | bcts | 0.080 ± 0.067 | -0.208 ± 0.089 | -0.208 [-1.221, 0.056] / -0.208 [-1.461, -0.034] | 0 / 0 | level → level |
| reproflake / RLCD Laya-512 / level | raw | -0.059 ± 0.019 | -0.391 ± 0.025 | -0.391 [-1.559, -0.042] / -0.391 [-1.554, -0.031] | 0 / 2 | level → level |
| reproflake / RLCD Laya-512 / level | bcts | 0.072 ± 0.049 | -0.218 ± 0.065 | -0.218 [-1.206, 0.025] / -0.218 [-1.249, -0.059] | 0 / 1 | level → level |
| reproflake / CE-only Laya-512 / level | raw | -0.021 ± 0.084 | -0.341 ± 0.110 | -0.341 [-1.472, 0.027] / -0.341 [-1.467, 0.060] | 0 / 0 | level → level |
| reproflake / CE-only Laya-512 / level | bcts | 0.031 ± 0.068 | -0.272 ± 0.089 | -0.272 [-1.353, 0.049] / -0.272 [-1.350, 0.005] | 0 / 0 | level → level |
| reproflake / Kev-4B / level | raw | 0.023 ± 0.036 | -0.283 ± 0.047 | -0.283 [-1.470, 0.184] / -0.283 [-1.473, 0.201] | 0 / 0 | level → level |
| reproflake / Kev-4B / level | bcts | 0.195 ± 0.019 | -0.057 ± 0.025 | -0.057 [-1.064, 0.290] / -0.057 [-1.247, 0.283] | 0 / 0 | level → level |
| reproflake / Clef / level | raw | 0.005 | -0.306 | -0.306 [-1.769, -0.082] / -0.306 [-1.769, -0.082] | 0 / 1 | level → behind |
| reproflake / Clef / level | bcts | 0.139 | -0.131 | -0.131 [-1.029, 0.108] / -0.131 [-1.412, 0.029] | 0 / 0 | level → level |
| reproflake / Clef-flash / level | raw | -0.035 | -0.359 | -0.359 [-2.085, -0.125] / -0.359 [-2.085, -0.125] | 0 / 1 | level → behind |
| reproflake / Clef-flash / level | bcts | 0.117 | -0.160 | -0.160 [-1.187, 0.053] / -0.160 [-1.760, -0.013] | 0 / 0 | level → level |
| reproflake / Jev / level | raw | 0.004 | -0.308 | -0.308 [-2.019, -0.072] / -0.308 [-2.002, -0.072] | 0 / 1 | level → behind |
| reproflake / Jev / level | bcts | 0.228 | -0.013 | -0.013 [-0.951, 0.209] / -0.013 [-1.329, 0.119] | 0 / 0 | level → level |
| reproflake / Length-only / level | raw | -0.034 | -0.357 | -0.357 [-1.396, -0.204] / -0.357 [-1.396, -0.204] | 0 / 1 | level → behind |

### Context experiment, ReproFlake: arms against zero and context effects

Published reference: each fold's training shares. Differences are context minus test only (Kev-4B, length-only) and Jev's three (context, the sentence, combined).

| Cell | Method | Published reference | Rule (own fold shares) | Rule, 95% interval (published / two-level) | k/3 above / below | Verdict, published → rule |
|---|---|---|---|---|---|---|
| reproflake / Kev-4B / context | bcts | 0.093 ± 0.034 | 0.122 ± 0.045 | 0.122 [-0.074, 0.393] / 0.122 [-0.163, 0.644] | 0 / 0 | level → level |
| reproflake / Jev / context | bcts | 0.099 | 0.130 | 0.130 [-0.282, 0.707] / 0.130 [-0.329, 0.772] | 0 / 0 | level → level |
| reproflake / Jev / sentence | bcts | 0.040 | 0.053 | 0.053 [-0.022, 0.136] / 0.053 [-0.075, 0.169] | 0 / 0 | level → level |
| reproflake / Jev / combined | bcts | 0.139 | 0.183 | 0.183 [-0.239, 0.823] / 0.183 [-0.263, 0.891] | 0 / 0 | level → level |
| reproflake / Kev-4B / context | raw | 0.191 ± 0.061 | 0.251 ± 0.080 | 0.251 [-0.074, 0.798] / 0.251 [-0.083, 0.859] | 0 / 0 | level → level |
| reproflake / Jev / context | raw | 0.168 | 0.220 | 0.220 [-0.158, 0.802] / 0.220 [-0.155, 0.807] | 0 / 0 | level → level |
| reproflake / Jev / sentence | raw | 0.036 | 0.047 | 0.047 [0.017, 0.137] / 0.047 [0.010, 0.127] | 1 / 0 | ahead → ahead |
| reproflake / Jev / combined | raw | 0.203 | 0.267 | 0.267 [-0.085, 0.850] / 0.267 [-0.085, 0.850] | 0 / 0 | level → level |
| reproflake / Length-only / context | raw | 0.081 | 0.107 | 0.107 [-0.017, 0.295] / 0.107 [-0.017, 0.295] | 0 / 0 | level → level |
| reproflake / Kev-4B / test_only | raw | 0.023 ± 0.036 | -0.283 ± 0.047 | -0.283 [-1.470, 0.184] / -0.283 [-1.473, 0.201] | 0 / 0 | level → level |
| reproflake / Kev-4B / test_only | bcts | 0.195 ± 0.019 | -0.057 ± 0.025 | -0.057 [-1.064, 0.290] / -0.057 [-1.247, 0.283] | 0 / 0 | level → level |
| reproflake / Kev-4B / context | raw | 0.215 ± 0.095 | -0.031 ± 0.125 | -0.031 [-1.202, 0.424] / -0.031 [-1.254, 0.494] | 0 / 0 | level → level |
| reproflake / Kev-4B / context | bcts | 0.288 ± 0.021 | 0.065 ± 0.028 | 0.065 [-0.960, 0.397] / 0.065 [-1.021, 0.389] | 0 / 0 | ahead → level |
| reproflake / Jev / test_only | raw | 0.004 | -0.308 | -0.308 [-2.019, -0.072] / -0.308 [-2.002, -0.072] | 0 / 1 | level → behind |
| reproflake / Jev / test_only | bcts | 0.228 | -0.013 | -0.013 [-0.951, 0.209] / -0.013 [-1.329, 0.119] | 0 / 0 | level → level |
| reproflake / Jev / no_sentence | raw | 0.172 | -0.088 | -0.088 [-1.829, 0.258] / -0.088 [-1.819, 0.253] | 0 / 0 | level → level |
| reproflake / Jev / no_sentence | bcts | 0.327 | 0.116 | 0.116 [-0.665, 0.279] / 0.116 [-1.187, 0.300] | 0 / 0 | ahead → level |
| reproflake / Jev / sentence | raw | 0.207 | -0.041 | -0.041 [-1.734, 0.280] / -0.041 [-1.754, 0.278] | 0 / 0 | level → level |
| reproflake / Jev / sentence | bcts | 0.368 | 0.169 | 0.169 [-0.601, 0.337] / 0.169 [-1.134, 0.348] | 0 / 0 | ahead → level |
| reproflake / Length-only / test_only | raw | -0.034 | -0.357 | -0.357 [-1.396, -0.204] / -0.357 [-1.396, -0.204] | 0 / 1 | level → behind |
| reproflake / Length-only / context | raw | 0.048 | -0.251 | -0.251 [-1.181, -0.116] / -0.251 [-1.181, -0.116] | 0 / 1 | level → behind |

### Context experiment, IDoFT (binary): arms against zero and context effects

Published reference: the pooled flaky share. Rule: each test fold's own flaky share.

| Cell | Method | Published reference | Rule (own fold shares) | Rule, 95% interval (published / two-level) | k/3 above / below | Verdict, published → rule |
|---|---|---|---|---|---|---|
| idoft / Kev-4B / context | raw | 0.044 ± 0.037 | 0.044 ± 0.037 | 0.044 [-0.078, 0.194] / 0.044 [-0.083, 0.198] | 0 / 0 | level → level |
| idoft / Jev / context | raw | 0.199 | 0.200 | 0.200 [0.098, 0.362] / 0.200 [0.097, 0.360] | 1 / 0 | ahead → ahead |
| idoft / Jev / sentence | raw | 0.063 | 0.063 | 0.063 [0.032, 0.117] / 0.063 [0.035, 0.119] | 1 / 0 | ahead → ahead |
| idoft / Jev / combined | raw | 0.262 | 0.263 | 0.263 [0.144, 0.467] / 0.263 [0.145, 0.467] | 1 / 0 | ahead → ahead |
| idoft / Kev-4B / context | platt | 0.047 ± 0.057 | 0.047 ± 0.057 | 0.047 [-0.057, 0.145] / 0.047 [-0.063, 0.186] | 0 / 0 | level → level |
| idoft / Jev / context | platt | 0.054 | 0.054 | 0.054 [0.016, 0.117] / 0.054 [-0.000, 0.121] | 1 / 0 | ahead → ahead |
| idoft / Jev / sentence | platt | 0.007 | 0.007 | 0.007 [-0.002, 0.015] / 0.007 [-0.008, 0.021] | 0 / 0 | level → level |
| idoft / Jev / combined | platt | 0.061 | 0.061 | 0.061 [0.026, 0.118] / 0.061 [0.010, 0.127] | 1 / 0 | ahead → ahead |
| idoft / Length-only / context | raw | -0.004 | -0.004 | -0.004 [-0.032, 0.020] / -0.004 [-0.032, 0.020] | 0 / 0 | level → level |
| idoft / Kev-4B / test_only | raw | 0.102 ± 0.015 | 0.101 ± 0.015 | 0.101 [-0.056, 0.221] / 0.101 [-0.062, 0.221] | 0 / 0 | level → level |
| idoft / Kev-4B / test_only | platt | 0.174 ± 0.020 | 0.172 ± 0.020 | 0.172 [0.038, 0.263] / 0.172 [0.008, 0.263] | 3 / 0 | ahead → ahead |
| idoft / Kev-4B / context | raw | 0.146 ± 0.047 | 0.145 ± 0.047 | 0.145 [-0.024, 0.291] / 0.145 [-0.041, 0.295] | 1 / 0 | level → level |
| idoft / Kev-4B / context | platt | 0.221 ± 0.042 | 0.220 ± 0.042 | 0.220 [0.088, 0.306] / 0.220 [0.062, 0.321] | 3 / 0 | ahead → ahead |
| idoft / Jev / test_only | raw | -2.692 | -2.698 | -2.698 [-4.338, -1.870] / -2.698 [-4.338, -1.870] | 0 / 1 | behind → behind |
| idoft / Jev / test_only | platt | -0.054 | -0.056 | -0.056 [-0.158, -0.018] / -0.056 [-0.192, -0.010] | 0 / 1 | behind → behind |
| idoft / Jev / no_sentence | raw | -2.492 | -2.498 | -2.498 [-4.046, -1.717] / -2.498 [-4.046, -1.717] | 0 / 1 | behind → behind |
| idoft / Jev / no_sentence | platt | 0.000 | -0.001 | -0.001 [-0.077, 0.017] / -0.001 [-0.118, 0.012] | 0 / 0 | level → level |
| idoft / Jev / sentence | raw | -2.430 | -2.435 | -2.435 [-3.930, -1.682] / -2.435 [-3.930, -1.682] | 0 / 1 | behind → behind |
| idoft / Jev / sentence | platt | 0.007 | 0.006 | 0.006 [-0.070, 0.025] / 0.006 [-0.111, 0.019] | 0 / 0 | level → level |
| idoft / Length-only / test_only | raw | 0.001 | -0.001 | -0.001 [-0.065, 0.006] / -0.001 [-0.065, 0.006] | 0 / 0 | level → level |
| idoft / Length-only / context | raw | -0.002 | -0.004 | -0.004 [-0.075, 0.008] / -0.004 [-0.075, 0.008] | 0 / 0 | level → level |

### Category transfer: transfer and in-dataset arms against zero

Published reference: the target's training shares over the mapped classes (ID, OD, TD).

| Cell | Method | Published reference | Rule (own fold shares) | Rule, 95% interval (published / two-level) | k/3 above / below | Verdict, published → rule |
|---|---|---|---|---|---|---|
| main / flakebench / reproflake / Kev-4B / transfer | raw | -0.370 ± 0.096 | -0.660 ± 0.116 | -0.660 [-5.181, 0.171] / -0.660 [-5.171, 0.187] | 0 / 0 | level → level |
| main / flakebench / reproflake / Kev-4B / in_dataset | raw | 0.106 ± 0.057 | -0.084 ± 0.069 | -0.084 [-1.134, 0.349] / -0.084 [-1.165, 0.331] | 0 / 0 | level → level |
| main / flakebench / reproflake / Kev-4B / transfer | bcts | -0.631 ± 0.077 | -0.976 ± 0.093 | -0.976 [-4.577, -0.386] / -0.976 [-5.530, -0.048] | 0 / 3 | level → behind |
| main / flakebench / reproflake / Kev-4B / in_dataset | bcts | 0.280 ± 0.060 | 0.128 ± 0.072 | 0.128 [-0.662, 0.380] / 0.128 [-0.920, 0.369] | 0 / 0 | level → level |
| main / flakebench / reproflake / CodeBERT CE / transfer | raw | -1.091 ± 0.359 | -1.533 ± 0.434 | -1.533 [-6.862, -0.773] / -1.533 [-7.155, -0.751] | 0 / 3 | level → behind |
| main / flakebench / reproflake / CodeBERT CE / in_dataset | raw | 0.307 ± 0.051 | 0.161 ± 0.061 | 0.161 [-0.322, 0.220] / 0.161 [-0.345, 0.240] | 0 / 0 | level → level |
| main / flakebench / reproflake / CodeBERT CE / transfer | bcts | -1.260 ± 0.259 | -1.737 ± 0.314 | -1.737 [-6.717, -1.054] / -1.737 [-8.042, -0.994] | 0 / 3 | behind → behind |
| main / flakebench / reproflake / CodeBERT CE / in_dataset | bcts | 0.128 ± 0.074 | -0.056 ± 0.090 | -0.056 [-1.212, 0.124] / -0.056 [-1.509, 0.225] | 0 / 0 | level → level |
| main / flakebench / reproflake / CE-only Laya-512 / transfer | raw | -1.140 ± 0.126 | -1.592 ± 0.153 | -1.592 [-7.076, -0.853] / -1.592 [-7.395, -0.851] | 0 / 3 | behind → behind |
| main / flakebench / reproflake / CE-only Laya-512 / in_dataset | raw | 0.033 ± 0.117 | -0.172 ± 0.142 | -0.172 [-1.078, 0.128] / -0.172 [-1.120, 0.148] | 0 / 0 | level → level |
| main / flakebench / reproflake / CE-only Laya-512 / transfer | bcts | -1.242 ± 0.363 | -1.716 ± 0.440 | -1.716 [-7.752, -0.938] / -1.716 [-8.863, -0.731] | 0 / 3 | level → behind |
| main / flakebench / reproflake / CE-only Laya-512 / in_dataset | bcts | 0.053 ± 0.097 | -0.147 ± 0.118 | -0.147 [-1.086, 0.172] / -0.147 [-1.229, 0.096] | 0 / 0 | level → level |
| main / flakebench / reproflake / RLCD Laya-512 / transfer | raw | -1.324 ± 0.408 | -1.815 ± 0.494 | -1.815 [-8.028, -0.863] / -1.815 [-8.374, -0.780] | 0 / 3 | level → behind |
| main / flakebench / reproflake / RLCD Laya-512 / in_dataset | raw | -0.037 ± 0.038 | -0.256 ± 0.046 | -0.256 [-1.208, 0.005] / -0.256 [-1.208, 0.024] | 0 / 1 | level → level |
| main / flakebench / reproflake / RLCD Laya-512 / transfer | bcts | -1.656 ± 0.406 | -2.217 ± 0.491 | -2.217 [-8.548, -1.394] / -2.217 [-9.646, -1.196] | 0 / 3 | behind → behind |
| main / flakebench / reproflake / RLCD Laya-512 / in_dataset | bcts | 0.063 ± 0.054 | -0.135 ± 0.066 | -0.135 [-1.028, 0.119] / -0.135 [-1.141, 0.057] | 0 / 0 | level → level |
| main / flakebench / reproflake / Clef / in_dataset | raw | 0.076 | -0.119 | -0.119 [-2.047, 0.178] / -0.119 [-2.047, 0.178] | 0 / 0 | level → level |
| main / flakebench / reproflake / Clef / in_dataset | bcts | 0.192 | 0.021 | 0.021 [-0.859, 0.347] / 0.021 [-1.197, 0.275] | 0 / 0 | level → level |
| main / flakebench / reproflake / Clef-flash / in_dataset | raw | -0.037 | -0.256 | -0.256 [-2.702, 0.158] / -0.256 [-2.702, 0.158] | 0 / 0 | level → level |
| main / flakebench / reproflake / Clef-flash / in_dataset | bcts | 0.087 | -0.106 | -0.106 [-1.173, 0.315] / -0.106 [-1.692, 0.237] | 0 / 0 | level → level |
| main / flakebench / reproflake / Jev / in_dataset | raw | -0.296 | -0.571 | -0.571 [-3.401, -0.055] / -0.571 [-3.341, -0.063] | 0 / 1 | level → behind |
| main / flakebench / reproflake / Jev / in_dataset | bcts | 0.129 | -0.055 | -0.055 [-1.045, 0.332] / -0.055 [-1.505, 0.241] | 0 / 0 | level → level |
| main / reproflake / flakebench / Kev-4B / transfer | raw | -0.240 ± 0.141 | -0.600 ± 0.181 | -0.600 [-1.890, 0.012] / -0.600 [-1.981, 0.035] | 0 / 1 | level → level |
| main / reproflake / flakebench / Kev-4B / in_dataset | raw | 0.557 ± 0.037 | 0.429 ± 0.048 | 0.429 [0.152, 0.541] / 0.429 [0.142, 0.544] | 2 / 0 | ahead → level |
| main / reproflake / flakebench / Kev-4B / transfer | bcts | 0.160 ± 0.014 | -0.084 ± 0.018 | -0.084 [-0.754, 0.252] / -0.084 [-1.100, 0.282] | 0 / 0 | level → level |
| main / reproflake / flakebench / Kev-4B / in_dataset | bcts | 0.288 ± 0.021 | 0.082 ± 0.027 | 0.082 [-0.644, 0.570] / 0.082 [-0.694, 0.557] | 0 / 0 | level → level |
| main / reproflake / flakebench / CodeBERT CE / transfer | raw | -0.898 ± 0.043 | -1.447 ± 0.055 | -1.447 [-2.936, -0.955] / -1.447 [-2.924, -0.957] | 0 / 3 | behind → behind |
| main / reproflake / flakebench / CodeBERT CE / in_dataset | raw | 0.127 ± 0.070 | -0.126 ± 0.091 | -0.126 [-0.626, -0.027] / -0.126 [-0.664, -0.005] | 0 / 2 | level → level |
| main / reproflake / flakebench / CodeBERT CE / transfer | bcts | -0.459 ± 0.042 | -0.882 ± 0.055 | -0.882 [-1.907, -0.550] / -0.882 [-2.234, -0.460] | 0 / 3 | behind → behind |
| main / reproflake / flakebench / CodeBERT CE / in_dataset | bcts | 0.066 ± 0.074 | -0.205 ± 0.096 | -0.205 [-1.041, 0.181] / -0.205 [-1.223, 0.154] | 0 / 0 | level → level |
| main / reproflake / flakebench / CE-only Laya-512 / transfer | raw | -0.900 ± 0.155 | -1.450 ± 0.200 | -1.450 [-3.083, -0.940] / -1.450 [-3.020, -0.924] | 0 / 3 | behind → behind |
| main / reproflake / flakebench / CE-only Laya-512 / in_dataset | raw | 0.227 ± 0.103 | 0.003 ± 0.133 | 0.003 [-0.612, 0.165] / 0.003 [-0.666, 0.210] | 0 / 0 | level → level |
| main / reproflake / flakebench / CE-only Laya-512 / transfer | bcts | -0.330 ± 0.104 | -0.715 ± 0.134 | -0.715 [-1.619, -0.408] / -0.715 [-1.970, -0.309] | 0 / 3 | level → behind |
| main / reproflake / flakebench / CE-only Laya-512 / in_dataset | bcts | 0.128 ± 0.045 | -0.125 ± 0.058 | -0.125 [-0.949, 0.225] / -0.125 [-1.041, 0.203] | 0 / 0 | level → level |
| main / reproflake / flakebench / RLCD Laya-512 / transfer | raw | -0.953 ± 0.224 | -1.519 ± 0.288 | -1.519 [-3.085, -0.989] / -1.519 [-3.063, -0.945] | 0 / 3 | behind → behind |
| main / reproflake / flakebench / RLCD Laya-512 / in_dataset | raw | 0.175 ± 0.121 | -0.064 ± 0.156 | -0.064 [-0.752, 0.168] / -0.064 [-0.768, 0.210] | 0 / 0 | level → level |
| main / reproflake / flakebench / RLCD Laya-512 / transfer | bcts | -0.381 ± 0.128 | -0.782 ± 0.165 | -0.782 [-1.730, -0.456] / -0.782 [-2.083, -0.356] | 0 / 3 | behind → behind |
| main / reproflake / flakebench / RLCD Laya-512 / in_dataset | bcts | 0.049 ± 0.077 | -0.226 ± 0.100 | -0.226 [-1.187, 0.248] / -0.226 [-1.331, 0.191] | 0 / 0 | level → level |
| main / reproflake / flakebench / FlakyLens focal / transfer | raw | 0.117 ± 0.055 | -0.139 ± 0.071 | -0.139 [-0.619, -0.043] / -0.139 [-0.612, -0.024] | 0 / 2 | level → level |
| main / reproflake / flakebench / FlakyLens focal / in_dataset | raw | 0.458 ± 0.058 | 0.301 ± 0.075 | 0.301 [-0.066, 0.452] / 0.301 [-0.109, 0.469] | 1 / 0 | ahead → level |
| main / reproflake / flakebench / FlakyLens focal / transfer | bcts | -0.296 ± 0.030 | -0.671 ± 0.038 | -0.671 [-1.536, -0.370] / -0.671 [-1.784, -0.248] | 0 / 3 | level → behind |
| main / reproflake / flakebench / FlakyLens focal / in_dataset | bcts | 0.275 ± 0.103 | 0.066 ± 0.132 | 0.066 [-0.623, 0.472] / 0.066 [-0.786, 0.423] | 0 / 0 | level → level |
| main / reproflake / flakebench / Clef / in_dataset | raw | 0.531 | 0.395 | 0.395 [-0.003, 0.547] / 0.395 [-0.003, 0.547] | 0 / 0 | ahead → level |
| main / reproflake / flakebench / Clef / in_dataset | bcts | 0.375 | 0.194 | 0.194 [-0.425, 0.530] / 0.194 [-0.583, 0.502] | 0 / 0 | ahead → level |
| main / reproflake / flakebench / Clef-flash / in_dataset | raw | 0.503 | 0.359 | 0.359 [-0.119, 0.582] / 0.359 [-0.119, 0.582] | 0 / 0 | ahead → level |
| main / reproflake / flakebench / Clef-flash / in_dataset | bcts | 0.322 | 0.125 | 0.125 [-0.577, 0.550] / 0.125 [-0.762, 0.551] | 0 / 0 | ahead → level |
| main / reproflake / flakebench / Jev / in_dataset | raw | 0.633 | 0.527 | 0.527 [0.255, 0.635] / 0.527 [0.255, 0.635] | 1 / 0 | ahead → ahead |
| main / reproflake / flakebench / Jev / in_dataset | bcts | 0.533 | 0.398 | 0.398 [-0.094, 0.608] / 0.398 [-0.128, 0.578] | 0 / 0 | ahead → level |
| without_concurrency / flakebench / reproflake / Kev-4B / transfer | raw | -0.392 ± 0.100 | -0.687 ± 0.121 | -0.687 [-5.257, 0.161] / -0.687 [-5.250, 0.188] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Kev-4B / in_dataset | raw | 0.106 ± 0.057 | -0.084 ± 0.069 | -0.084 [-1.134, 0.349] / -0.084 [-1.165, 0.331] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Kev-4B / transfer | bcts | -0.530 ± 0.054 | -0.854 ± 0.065 | -0.854 [-4.244, -0.304] / -0.854 [-4.966, 0.038] | 0 / 3 | level → behind |
| without_concurrency / flakebench / reproflake / Kev-4B / in_dataset | bcts | 0.280 ± 0.060 | 0.128 ± 0.072 | 0.128 [-0.662, 0.380] / 0.128 [-0.920, 0.369] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / CodeBERT CE / transfer | raw | -1.007 ± 0.402 | -1.431 ± 0.487 | -1.431 [-6.444, -0.710] / -1.431 [-6.769, -0.673] | 0 / 3 | level → behind |
| without_concurrency / flakebench / reproflake / CodeBERT CE / in_dataset | raw | 0.307 ± 0.051 | 0.161 ± 0.061 | 0.161 [-0.322, 0.220] / 0.161 [-0.345, 0.240] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / CodeBERT CE / transfer | bcts | -1.097 ± 0.209 | -1.540 ± 0.253 | -1.540 [-6.151, -0.921] / -1.540 [-7.579, -0.866] | 0 / 3 | behind → behind |
| without_concurrency / flakebench / reproflake / CodeBERT CE / in_dataset | bcts | 0.128 ± 0.074 | -0.056 ± 0.090 | -0.056 [-1.212, 0.124] / -0.056 [-1.509, 0.225] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / CE-only Laya-512 / transfer | raw | -0.914 ± 0.147 | -1.319 ± 0.179 | -1.319 [-6.261, -0.608] / -1.319 [-6.549, -0.607] | 0 / 3 | level → behind |
| without_concurrency / flakebench / reproflake / CE-only Laya-512 / in_dataset | raw | 0.033 ± 0.117 | -0.172 ± 0.142 | -0.172 [-1.078, 0.128] / -0.172 [-1.120, 0.148] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / CE-only Laya-512 / transfer | bcts | -1.061 ± 0.376 | -1.497 ± 0.456 | -1.497 [-6.895, -0.797] / -1.497 [-8.388, -0.640] | 0 / 3 | level → behind |
| without_concurrency / flakebench / reproflake / CE-only Laya-512 / in_dataset | bcts | 0.053 ± 0.097 | -0.147 ± 0.118 | -0.147 [-1.086, 0.172] / -0.147 [-1.229, 0.096] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / RLCD Laya-512 / transfer | raw | -1.243 ± 0.416 | -1.718 ± 0.504 | -1.718 [-7.738, -0.800] / -1.718 [-8.140, -0.727] | 0 / 3 | level → behind |
| without_concurrency / flakebench / reproflake / RLCD Laya-512 / in_dataset | raw | -0.037 ± 0.038 | -0.256 ± 0.046 | -0.256 [-1.208, 0.005] / -0.256 [-1.208, 0.024] | 0 / 1 | level → level |
| without_concurrency / flakebench / reproflake / RLCD Laya-512 / transfer | bcts | -1.411 ± 0.370 | -1.921 ± 0.448 | -1.921 [-7.756, -1.188] / -1.921 [-8.967, -1.014] | 0 / 3 | behind → behind |
| without_concurrency / flakebench / reproflake / RLCD Laya-512 / in_dataset | bcts | 0.063 ± 0.054 | -0.135 ± 0.066 | -0.135 [-1.028, 0.119] / -0.135 [-1.141, 0.057] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Clef / in_dataset | raw | 0.076 | -0.119 | -0.119 [-2.047, 0.178] / -0.119 [-2.047, 0.178] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Clef / in_dataset | bcts | 0.192 | 0.021 | 0.021 [-0.859, 0.347] / 0.021 [-1.197, 0.275] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Clef-flash / in_dataset | raw | -0.037 | -0.256 | -0.256 [-2.702, 0.158] / -0.256 [-2.702, 0.158] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Clef-flash / in_dataset | bcts | 0.087 | -0.106 | -0.106 [-1.173, 0.315] / -0.106 [-1.692, 0.237] | 0 / 0 | level → level |
| without_concurrency / flakebench / reproflake / Jev / in_dataset | raw | -0.296 | -0.571 | -0.571 [-3.401, -0.055] / -0.571 [-3.341, -0.063] | 0 / 1 | level → behind |
| without_concurrency / flakebench / reproflake / Jev / in_dataset | bcts | 0.129 | -0.055 | -0.055 [-1.045, 0.332] / -0.055 [-1.505, 0.241] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / Kev-4B / transfer | raw | -0.293 ± 0.137 | -0.613 ± 0.171 | -0.613 [-2.261, 0.173] / -0.613 [-2.331, 0.186] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / Kev-4B / in_dataset | raw | 0.537 ± 0.033 | 0.422 ± 0.041 | 0.422 [0.126, 0.516] / 0.422 [0.097, 0.530] | 3 / 0 | ahead → ahead |
| without_concurrency / reproflake / flakebench / Kev-4B / transfer | bcts | 0.141 ± 0.016 | -0.073 ± 0.020 | -0.073 [-0.874, 0.385] / -0.073 [-1.332, 0.390] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / Kev-4B / in_dataset | bcts | 0.251 ± 0.012 | 0.065 ± 0.015 | 0.065 [-0.716, 0.561] / 0.065 [-0.834, 0.555] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / CodeBERT CE / transfer | raw | -0.779 ± 0.041 | -1.220 ± 0.051 | -1.220 [-2.802, -0.754] / -1.220 [-2.827, -0.748] | 0 / 3 | behind → behind |
| without_concurrency / reproflake / flakebench / CodeBERT CE / in_dataset | raw | 0.100 ± 0.077 | -0.123 ± 0.096 | -0.123 [-0.669, -0.047] / -0.123 [-0.669, -0.023] | 0 / 2 | level → level |
| without_concurrency / reproflake / flakebench / CodeBERT CE / transfer | bcts | -0.368 ± 0.037 | -0.708 ± 0.047 | -0.708 [-1.714, -0.412] / -0.708 [-2.259, -0.358] | 0 / 3 | behind → behind |
| without_concurrency / reproflake / flakebench / CodeBERT CE / in_dataset | bcts | -0.027 ± 0.088 | -0.282 ± 0.109 | -0.282 [-1.289, 0.184] / -0.282 [-1.367, 0.176] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / CE-only Laya-512 / transfer | raw | -0.876 ± 0.179 | -1.341 ± 0.224 | -1.341 [-3.164, -0.798] / -1.341 [-3.181, -0.758] | 0 / 3 | behind → behind |
| without_concurrency / reproflake / flakebench / CE-only Laya-512 / in_dataset | raw | 0.212 ± 0.100 | 0.016 ± 0.125 | 0.016 [-0.561, 0.152] / 0.016 [-0.583, 0.180] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / CE-only Laya-512 / transfer | bcts | -0.325 ± 0.120 | -0.654 ± 0.150 | -0.654 [-1.707, -0.286] / -0.654 [-2.086, -0.216] | 0 / 3 | level → behind |
| without_concurrency / reproflake / flakebench / CE-only Laya-512 / in_dataset | bcts | 0.069 ± 0.031 | -0.162 ± 0.039 | -0.162 [-1.128, 0.246] / -0.162 [-1.262, 0.236] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / RLCD Laya-512 / transfer | raw | -0.858 ± 0.215 | -1.319 ± 0.268 | -1.319 [-3.023, -0.761] / -1.319 [-3.025, -0.715] | 0 / 3 | behind → behind |
| without_concurrency / reproflake / flakebench / RLCD Laya-512 / in_dataset | raw | 0.188 ± 0.114 | -0.014 ± 0.142 | -0.014 [-0.643, 0.168] / -0.014 [-0.655, 0.241] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / RLCD Laya-512 / transfer | bcts | -0.343 ± 0.116 | -0.677 ± 0.144 | -0.677 [-1.727, -0.321] / -0.677 [-2.177, -0.258] | 0 / 3 | level → behind |
| without_concurrency / reproflake / flakebench / RLCD Laya-512 / in_dataset | bcts | -0.032 ± 0.075 | -0.288 ± 0.093 | -0.288 [-1.459, 0.257] / -0.288 [-1.597, 0.202] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / FlakyLens focal / transfer | raw | 0.134 ± 0.065 | -0.081 ± 0.082 | -0.081 [-0.591, -0.006] / -0.081 [-0.603, 0.031] | 0 / 1 | level → level |
| without_concurrency / reproflake / flakebench / FlakyLens focal / in_dataset | raw | 0.410 ± 0.084 | 0.264 ± 0.105 | 0.264 [-0.156, 0.435] / 0.264 [-0.209, 0.443] | 1 / 0 | ahead → level |
| without_concurrency / reproflake / flakebench / FlakyLens focal / transfer | bcts | -0.270 ± 0.029 | -0.585 ± 0.036 | -0.585 [-1.547, -0.261] / -0.585 [-1.683, -0.182] | 0 / 3 | level → behind |
| without_concurrency / reproflake / flakebench / FlakyLens focal / in_dataset | bcts | 0.188 ± 0.143 | -0.013 ± 0.178 | -0.013 [-0.844, 0.462] / -0.013 [-1.035, 0.406] | 0 / 0 | level → level |
| without_concurrency / reproflake / flakebench / Clef / in_dataset | raw | 0.556 | 0.446 | 0.446 [0.087, 0.574] / 0.446 [0.087, 0.574] | 1 / 0 | ahead → ahead |
| without_concurrency / reproflake / flakebench / Clef / in_dataset | bcts | 0.386 | 0.234 | 0.234 [-0.378, 0.523] / 0.234 [-0.534, 0.487] | 0 / 0 | ahead → level |
| without_concurrency / reproflake / flakebench / Clef-flash / in_dataset | raw | 0.523 | 0.405 | 0.405 [-0.041, 0.607] / 0.405 [-0.041, 0.607] | 0 / 0 | ahead → level |
| without_concurrency / reproflake / flakebench / Clef-flash / in_dataset | bcts | 0.382 | 0.228 | 0.228 [-0.440, 0.607] / 0.228 [-0.602, 0.559] | 0 / 0 | ahead → level |
| without_concurrency / reproflake / flakebench / Jev / in_dataset | raw | 0.615 | 0.519 | 0.519 [0.239, 0.640] / 0.519 [0.239, 0.640] | 1 / 0 | ahead → ahead |
| without_concurrency / reproflake / flakebench / Jev / in_dataset | bcts | 0.523 | 0.404 | 0.404 [-0.076, 0.618] / 0.404 [-0.197, 0.560] | 0 / 0 | ahead → level |

### Differences: signs and equivalence

Within each resample both sides of a difference share one reference, so switching reference rescales the difference without changing its sign: 0 sign changes over 36,000 resample values. Zero-exclusion verdicts of differences therefore cannot move; claims of skill above zero and comparisons against a fixed size can.

| Difference | Rule point | Rule 90% interval | Against ±0.04 |
|---|---|---|---|
| reproflake / Kev-4B / bcts / context | 0.122 | [-0.045, 0.349] | inconclusive |
| reproflake / Jev / bcts / context | 0.130 | [-0.233, 0.603] | inconclusive |
| reproflake / Jev / bcts / sentence | 0.053 | [-0.012, 0.122] | inconclusive |
| reproflake / Jev / bcts / combined | 0.183 | [-0.197, 0.710] | inconclusive |
| reproflake / Kev-4B / raw / context | 0.251 | [-0.050, 0.714] | inconclusive |
| reproflake / Jev / raw / context | 0.220 | [-0.122, 0.708] | inconclusive |
| reproflake / Jev / raw / sentence | 0.047 | [0.022, 0.118] | different |
| reproflake / Jev / raw / combined | 0.267 | [-0.047, 0.753] | inconclusive |
| reproflake / Length-only / raw / context | 0.107 | [-0.000, 0.270] | inconclusive |
| idoft / Kev-4B / raw / context | 0.044 | [-0.062, 0.168] | inconclusive |
| idoft / Jev / raw / context | 0.200 | [0.116, 0.336] | different |
| idoft / Jev / raw / sentence | 0.063 | [0.036, 0.109] | different |
| idoft / Jev / raw / combined | 0.263 | [0.159, 0.432] | different |
| idoft / Kev-4B / platt / context | 0.047 | [-0.043, 0.125] | inconclusive |
| idoft / Jev / platt / context | 0.054 | [0.020, 0.103] | different |
| idoft / Jev / platt / sentence | 0.007 | [-0.001, 0.014] | equivalent |
| idoft / Jev / platt / combined | 0.061 | [0.029, 0.106] | different |
| idoft / Length-only / raw / context | -0.004 | [-0.027, 0.016] | equivalent |

**Verdicts that move with the reference (published rule):** 38.

- reproflake_scores / reproflake / Clef / raw / level
- reproflake_scores / reproflake / Clef-flash / raw / level
- reproflake_scores / reproflake / Jev / raw / level
- reproflake_scores / reproflake / Length-only / raw / level
- context / reproflake / Kev-4B / bcts / level:context
- context / reproflake / Jev / raw / level:test_only
- context / reproflake / Jev / bcts / level:no_sentence
- context / reproflake / Jev / bcts / level:sentence
- context / reproflake / Length-only / raw / level:test_only
- context / reproflake / Length-only / raw / level:context
- category_transfer / main / flakebench / reproflake / Kev-4B / bcts / transfer
- category_transfer / main / flakebench / reproflake / CodeBERT CE / raw / transfer
- category_transfer / main / flakebench / reproflake / CE-only Laya-512 / bcts / transfer
- category_transfer / main / flakebench / reproflake / RLCD Laya-512 / raw / transfer
- category_transfer / main / flakebench / reproflake / Jev / raw / in_dataset
- category_transfer / main / reproflake / flakebench / Kev-4B / raw / in_dataset
- category_transfer / main / reproflake / flakebench / CE-only Laya-512 / bcts / transfer
- category_transfer / main / reproflake / flakebench / FlakyLens focal / raw / in_dataset
- category_transfer / main / reproflake / flakebench / FlakyLens focal / bcts / transfer
- category_transfer / main / reproflake / flakebench / Clef / raw / in_dataset
- category_transfer / main / reproflake / flakebench / Clef / bcts / in_dataset
- category_transfer / main / reproflake / flakebench / Clef-flash / raw / in_dataset
- category_transfer / main / reproflake / flakebench / Clef-flash / bcts / in_dataset
- category_transfer / main / reproflake / flakebench / Jev / bcts / in_dataset
- category_transfer / without_concurrency / flakebench / reproflake / Kev-4B / bcts / transfer
- category_transfer / without_concurrency / flakebench / reproflake / CodeBERT CE / raw / transfer
- category_transfer / without_concurrency / flakebench / reproflake / CE-only Laya-512 / raw / transfer
- category_transfer / without_concurrency / flakebench / reproflake / CE-only Laya-512 / bcts / transfer
- category_transfer / without_concurrency / flakebench / reproflake / RLCD Laya-512 / raw / transfer
- category_transfer / without_concurrency / flakebench / reproflake / Jev / raw / in_dataset
- category_transfer / without_concurrency / reproflake / flakebench / CE-only Laya-512 / bcts / transfer
- category_transfer / without_concurrency / reproflake / flakebench / RLCD Laya-512 / bcts / transfer
- category_transfer / without_concurrency / reproflake / flakebench / FlakyLens focal / raw / in_dataset
- category_transfer / without_concurrency / reproflake / flakebench / FlakyLens focal / bcts / transfer
- category_transfer / without_concurrency / reproflake / flakebench / Clef / bcts / in_dataset
- category_transfer / without_concurrency / reproflake / flakebench / Clef-flash / raw / in_dataset
- category_transfer / without_concurrency / reproflake / flakebench / Clef-flash / bcts / in_dataset
- category_transfer / without_concurrency / reproflake / flakebench / Jev / bcts / in_dataset

## MCC

Validation-fixed threshold: per fold and seed, the score cut with the highest MCC on that fold's validation tests, applied to its test fold (a monotone calibration leaves it unchanged, so one value per model). Top 5%: the usefulness budget on the pooled ranking (tied group at the cut in proportion), and per fold beside. The published MCC column is at 0.5 on the probabilities (`src/eval/metrics.py:165`).

| Dataset | Model | Threshold, fold mean | Threshold, pooled | Top 5%, pooled | Top 5%, per fold |
|---|---|---|---|---|---|
| flakebench | CodeBERT CE | 0.144 ± 0.009 | 0.147 ± 0.013 | 0.153 ± 0.008 | 0.165 ± 0.003 |
| flakebench | FlakyLens focal | 0.146 ± 0.012 | 0.141 ± 0.013 | 0.140 ± 0.033 | 0.154 ± 0.012 |
| flakebench | RLCD Laya-512 | 0.124 ± 0.010 | 0.118 ± 0.011 | 0.107 ± 0.026 | 0.123 ± 0.016 |
| flakebench | CE-only Laya-512 | 0.136 ± 0.030 | 0.127 ± 0.042 | 0.121 ± 0.010 | 0.141 ± 0.027 |
| flakebench | Kev-4B (binary head) | 0.191 ± 0.015 | 0.191 ± 0.013 | 0.204 ± 0.017 | 0.205 ± 0.020 |
| flakebench | Kev-4B (six-way head) | 0.216 ± 0.013 | 0.211 ± 0.013 | 0.200 ± 0.014 | 0.202 ± 0.027 |
| flakebench | Clef (six-way P(flaky)) | 0.148 | 0.142 | 0.196 | 0.175 |
| flakebench | Clef-flash (six-way P(flaky)) | 0.159 | 0.156 | 0.159 | 0.143 |
| flakebench | Jev (six-way P(flaky)) | 0.182 | 0.185 | 0.189 | 0.189 |
| flakebench | Length-only | 0.121 | 0.124 | 0.069 | 0.082 |
| flakebench | Length + surface features | 0.146 | 0.115 | 0.112 | 0.134 |
| idoft | CodeBERT CE (seed 42) | 0.226 | 0.219 | 0.087 | 0.091 |
| idoft | FlakyLens focal | 0.242 ± 0.013 | 0.229 ± 0.027 | 0.072 ± 0.014 | 0.091 ± 0.003 |
| idoft | RLCD Laya-512 | 0.219 ± 0.002 | 0.211 ± 0.008 | 0.084 ± 0.012 | 0.094 ± 0.000 |
| idoft | CE-only Laya-512 | 0.239 ± 0.056 | 0.220 ± 0.059 | 0.085 ± 0.008 | 0.095 ± 0.004 |
| idoft | Kev-4B | 0.338 ± 0.006 | 0.307 ± 0.016 | 0.094 ± 0.006 | 0.095 ± 0.002 |
| idoft | Clef | 0.087 | 0.079 | 0.015 | 0.008 |
| idoft | Clef-flash | 0.007 | 0.002 | 0.049 | 0.056 |
| idoft | Jev | 0.033 | 0.012 | 0.072 | 0.072 |
| idoft | Length-only | 0.066 | 0.063 | 0.039 | 0.049 |
| idoft | Length + surface features | 0.028 | 0.030 | 0.046 | 0.046 |

## Prevalence: one criterion

Criterion (project decision, 2026-11-03): robust at a share when Brier skill under the rule (each fold's own share in the draw) has its 2.5–97.5% draw interval above zero on every seed; robust to prevalence when so at every share. 200 pooled draws per share. Training-share skill uses each fold's training portion (fold 1 0.0330, fold 2 0.0346, fold 3 0.0355, fold 4 0.0343).

| Model | Method | 1.5%: rule / training | 3%: rule / training | 4.6%: rule / training | 10%: rule / training | 50%: rule / training | 85%: rule / training | Robust at | Robust |
|---|---|---|---|---|---|---|---|---|---|
| CodeBERT CE | raw | 0.006 / 0.031 | -0.004 / -0.003 | -0.018 / -0.015 | -0.078 / -0.028 | -0.937 / -0.037 | -5.451 / -0.038 | none | no |
| CodeBERT CE | TS | 0.002 / 0.027 | 0.031 / 0.031 | 0.029 / 0.032 | -0.012 / 0.034 | -0.802 / 0.035 | -4.996 / 0.035 | 3%, 4.6% | no |
| CodeBERT CE | Platt/BCTS | -0.105 / -0.077 | -0.003 / -0.003 | 0.019 / 0.022 | 0.005 / 0.051 | -0.737 / 0.070 | -4.767 / 0.072 | none | no |
| CodeBERT CE | Platt/BCTS + EM | -0.566 / -0.527 | -0.247 / -0.246 | -0.136 / -0.133 | -0.014 / 0.032 | -0.114 / 0.403 | -0.768 / 0.716 | none | no |
| Kev-4B | raw | -0.455 / -0.419 | -0.157 / -0.156 | -0.066 / -0.062 | -0.007 / 0.039 | -0.666 / 0.108 | -4.497 / 0.116 | none | no |
| Kev-4B | TS | -0.409 / -0.374 | -0.100 / -0.099 | -0.004 / -0.001 | 0.062 / 0.105 | -0.536 / 0.177 | -4.063 / 0.185 | 10% | no |
| Kev-4B | Platt/BCTS | -0.037 / -0.011 | 0.030 / 0.031 | 0.043 / 0.046 | 0.017 / 0.062 | -0.732 / 0.073 | -4.755 / 0.074 | 4.6% | no |
| Kev-4B | Platt/BCTS + EM | -0.102 / -0.075 | -0.065 / -0.064 | -0.047 / -0.044 | -0.041 / 0.007 | -0.255 / 0.328 | -0.623 / 0.739 | none | no |
| CodeBERT CE, balanced | raw | -6.485 / -6.299 | -2.979 / -2.976 | -1.774 / -1.765 | -0.572 / -0.500 | -0.155 / 0.382 | -2.273 / 0.473 | none | no |
| CodeBERT CE, balanced | TS | -6.111 / -5.934 | -2.788 / -2.786 | -1.646 / -1.638 | -0.508 / -0.439 | -0.128 / 0.396 | -2.212 / 0.483 | none | no |
| CodeBERT CE, balanced | Platt/BCTS | -0.061 / -0.035 | 0.007 / 0.008 | 0.020 / 0.023 | -0.007 / 0.039 | -0.774 / 0.050 | -4.896 / 0.051 | none | no |
| CodeBERT CE, balanced | Platt/BCTS + EM | -0.668 / -0.626 | -0.327 / -0.326 | -0.204 / -0.200 | -0.067 / -0.018 | -0.087 / 0.418 | -0.911 / 0.692 | none | no |
| CodeBERT CE, balanced | known prior | -0.142 / -0.113 | -0.114 / -0.114 | -0.095 / -0.091 | -0.050 / -0.002 | -0.155 / 0.382 | -1.063 / 0.668 | none | no |
| Kev-4B, balanced | raw | -11.091 / -10.789 | -5.178 / -5.173 | -3.118 / -3.105 | -1.054 / -0.960 | 0.135 / 0.537 | -0.908 / 0.693 | 50% | no |
| Kev-4B, balanced | TS | -10.468 / -10.182 | -4.865 / -4.861 | -2.911 / -2.899 | -0.956 / -0.867 | 0.164 / 0.552 | -0.862 / 0.700 | 50% | no |
| Kev-4B, balanced | Platt/BCTS | -0.094 / -0.066 | 0.011 / 0.011 | 0.036 / 0.039 | 0.024 / 0.069 | -0.702 / 0.089 | -4.650 / 0.091 | 4.6%, 10% | no |
| Kev-4B, balanced | Platt/BCTS + EM | -0.088 / -0.061 | -0.032 / -0.031 | 0.002 / 0.005 | 0.062 / 0.105 | -0.017 / 0.455 | -1.025 / 0.674 | 10% | no |
| Kev-4B, balanced | known prior | -0.228 / -0.197 | -0.161 / -0.160 | -0.112 / -0.109 | -0.002 / 0.044 | 0.135 / 0.537 | -0.038 / 0.833 | 50% | no |
| Clef | raw | -6.437 / -6.252 | -2.895 / -2.892 | -1.665 / -1.657 | -0.436 / -0.370 | 0.113 / 0.525 | -1.368 / 0.619 | 50% | no |
| Clef | TS | -6.417 / -6.232 | -2.892 / -2.889 | -1.670 / -1.661 | -0.447 / -0.381 | 0.084 / 0.510 | -1.467 / 0.603 | 50% | no |
| Clef | Platt/BCTS | -0.095 / -0.068 | 0.015 / 0.015 | 0.043 / 0.046 | 0.035 / 0.079 | -0.677 / 0.102 | -4.568 / 0.104 | 4.6%, 10% | no |
| Clef | Platt/BCTS + EM | -0.151 / -0.122 | -0.051 / -0.050 | -0.015 / -0.011 | 0.047 / 0.090 | 0.010 / 0.470 | -0.733 / 0.721 | 10% | no |
| Clef-flash | raw | -16.554 / -16.117 | -7.857 / -7.851 | -4.822 / -4.804 | -1.771 / -1.644 | 0.177 / 0.559 | -0.309 / 0.789 | 50% | no |
| Clef-flash | TS | -15.560 / -15.147 | -7.378 / -7.373 | -4.526 / -4.509 | -1.662 / -1.540 | 0.125 / 0.532 | -0.568 / 0.748 | 50% | no |
| Clef-flash | Platt/BCTS | -0.065 / -0.039 | 0.013 / 0.014 | 0.028 / 0.031 | 0.007 / 0.052 | -0.744 / 0.066 | -4.795 / 0.068 | 4.6% | no |
| Clef-flash | Platt/BCTS + EM | -0.219 / -0.188 | -0.094 / -0.094 | -0.052 / -0.049 | 0.009 / 0.055 | -0.008 / 0.460 | -0.611 / 0.741 | none | no |
| Jev | raw | -7.880 / -7.659 | -3.589 / -3.586 | -2.100 / -2.091 | -0.608 / -0.534 | 0.164 / 0.552 | -1.077 / 0.666 | 50% | no |
| Jev | TS | -7.928 / -7.706 | -3.592 / -3.589 | -2.089 / -2.079 | -0.582 / -0.509 | 0.230 / 0.588 | -0.850 / 0.702 | 50% | no |
| Jev | Platt/BCTS | -0.103 / -0.076 | 0.014 / 0.015 | 0.043 / 0.046 | 0.036 / 0.080 | -0.674 / 0.104 | -4.556 / 0.106 | 4.6%, 10% | no |
| Jev | Platt/BCTS + EM | -0.122 / -0.094 | -0.034 / -0.034 | -0.008 / -0.004 | 0.061 / 0.104 | 0.098 / 0.517 | -0.432 / 0.770 | 10%, 50% | no |

**Robust to prevalence under the criterion:** 0 of 30 model-method rows.

Proposed text (the study design and the prevalence figure's caption are edited elsewhere): "A model is robust to prevalence if its Brier skill, against a constant forecast at each test fold's own flaky share, stays above zero (draw interval, every seed) at every flaky share; flaky-class ECE is shown beside it."

