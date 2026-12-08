| Model | AUPRC [95% CI] | AUPRC, non-flaky positive [95% CI] | vs length-only: difference [95% CI] | MCC raw / Platt | Brier skill raw / Platt [95% CI] | Resolution (Platt) | ECE flaky-class raw / Platt | Signed gap raw / Platt | Platt+EM Brier skill (estimated priors) | Per-fold AUPRC |
|---|---|---|---|---|---|---|---|---|---|---|
| codebert_ce_idoft | 0.915 [0.856, 0.964] | 0.322 [0.225, 0.404] | +0.034 [+0.006, +0.066] | 0.144 / 0.182 | -0.018 / 0.077 [0.001, 0.145] | 0.0126 | 0.1027 / 0.0338 | +0.0800 / +0.0266 | -1.479 (0.000, 0.950, 1.000, 0.974) | 0.944 / 0.940 / 0.948 / 0.916 |
| laya512_rlcd_advnone_idoft | 0.912 [0.841, 0.966] | 0.370 [0.275, 0.481] | +0.031 [-0.011, +0.073] | 0.201 / 0.202 | 0.057 / 0.112 [0.012, 0.206] | 0.0161 | 0.0815 / 0.0289 | +0.0795 / +0.0192 | -0.027 (0.674, 0.878, 0.898, 1.000) | 0.958 / 0.951 / 0.950 / 0.893 |
| laya512_ce_idoft | 0.897 [0.826, 0.952] | 0.278 [0.197, 0.367] | +0.016 [-0.026, +0.059] | 0.076 / 0.132 | -0.013 / 0.049 [-0.050, 0.138] | 0.0091 | 0.0846 / 0.0383 | +0.0785 / +0.0083 | -0.457 (0.595, 0.449, 0.916, 0.991) | 0.944 / 0.932 / 0.947 / 0.873 |

Baselines on the same 3693 tests (3128 flaky): length-only AUPRC 0.881 (non-flaky positive 0.168), length + surface features 0.873 (reported only).

vs length + surface features (reported only), and without the 88 conflicting-label rows:

| Model | vs length + surface features | n without conflicting | vs length-only without conflicting |
|---|---|---|---|
| codebert_ce_idoft | +0.042 [+0.014, +0.075] | 3605 | +0.029 [+0.004, +0.057] |
| laya512_rlcd_advnone_idoft | +0.039 [-0.002, +0.087] | 3605 | +0.027 [-0.013, +0.067] |
| laya512_ce_idoft | +0.024 [-0.019, +0.070] | 3605 | +0.015 [-0.026, +0.058] |

IDoFT release rule (the stage-1 detection rule on IDoFT, length-only, deciding models codebert_ce_idoft, laya512_rlcd_advnone_idoft, laya512_ce_idoft): **met** (Go); without the conflicting rows: Go. The call is made on the three-seed sweeps.
IDoFT's fixed twins are near-copies of flaky tests, so a model can learn the fix rather than flakiness; these results are reported separately from FlakeBench, never pooled.
