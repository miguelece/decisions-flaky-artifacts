# Jev's repeat run on the context experiment's inputs

`python scripts/jev_repeat.py score`. Run 1 is the context experiment's; run 2 repeats each arm once with the same requests. Every difference is paired on the same 1,000 project resamples, 95% percentile intervals; they hold calibration fits fixed. Arms: test only; context with the test-only question (no sentence); context with the added sentence.

Spend: $0.5995 over 8 directories.

## ReproFlake (four-way)

Served versions: typesafe/jev-1.13-20260917.

| Statistic | repeat test_only | repeat no_sentence | repeat sentence | sentence run 1 | context run 1 | sentence run 2 | context run 2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| four-way macro-F1, raw | +0.003 [-0.007, +0.072] | +0.005 [-0.002, +0.012] | +0.003 [-0.002, +0.013] | +0.009 [-0.003, +0.018] | +0.088 [-0.031, +0.170] | +0.006 [-0.003, +0.017] | +0.091 [-0.064, +0.170] |
| four-way macro-F1, BCTS | -0.003 [-0.013, +0.006] | +0.008 [-0.001, +0.016] | +0.001 [-0.020, +0.019] | +0.039 [-0.013, +0.071] | -0.084 [-0.145, +0.067] | +0.033 [-0.026, +0.074] | -0.074 [-0.131, +0.072] |

| Statistic | test_only run 1 | test_only run 2 | no_sentence run 1 | no_sentence run 2 | sentence run 1 | sentence run 2 |
| --- | --- | --- | --- | --- | --- | --- |
| four-way macro-F1, raw | 0.374 | 0.377 | 0.462 | 0.468 | 0.471 | 0.474 |
| four-way macro-F1, BCTS | 0.540 | 0.538 | 0.456 | 0.464 | 0.496 | 0.497 |

Sentence effect, by the rule (same sign in both runs, both intervals exclude zero, larger than the larger repeat difference of the two arms):

- four-way macro-F1, raw: does not count (same sign True, both exclude zero False, repeat size 0.0055, above it True)
- four-way macro-F1, BCTS: does not count (same sign True, both exclude zero False, repeat size 0.0075, above it True)

## IDoFT (binary)

Served versions: typesafe/jev-1.13-20260917.

| Statistic | repeat test_only | repeat no_sentence | repeat sentence | sentence run 1 | context run 1 | sentence run 2 | context run 2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AUPRC, raw | +0.001 [-0.000, +0.002] | -0.000 [-0.001, +0.001] | +0.001 [-0.001, +0.003] | +0.007 [+0.002, +0.012] | +0.000 [-0.017, +0.015] | +0.008 [+0.002, +0.013] | -0.001 [-0.017, +0.014] |
| Brier skill, Platt | -0.003 [-0.006, -0.001] | +0.001 [-0.001, +0.003] | -0.003 [-0.007, -0.001] | +0.007 [-0.002, +0.015] | +0.054 [+0.015, +0.115] | +0.003 [-0.008, +0.011] | +0.058 [+0.018, +0.121] |
| Brier resolution, Platt | -0.000 [-0.001, +0.001] | -0.000 [-0.001, +0.001] | -0.000 [-0.001, +0.000] | +0.001 [-0.000, +0.002] | -0.000 [-0.002, +0.002] | +0.001 [-0.001, +0.002] | -0.000 [-0.003, +0.003] |

| Statistic | test_only run 1 | test_only run 2 | no_sentence run 1 | no_sentence run 2 | sentence run 1 | sentence run 2 |
| --- | --- | --- | --- | --- | --- | --- |
| AUPRC, raw | 0.890 | 0.891 | 0.891 | 0.890 | 0.898 | 0.898 |
| Brier skill, Platt | -0.054 | -0.057 | 0.000 | 0.001 | 0.007 | 0.004 |
| Brier resolution, Platt | 0.002 | 0.002 | 0.002 | 0.002 | 0.003 | 0.002 |

Sentence effect, by the rule (same sign in both runs, both intervals exclude zero, larger than the larger repeat difference of the two arms):

- AUPRC, raw: counts (same sign True, both exclude zero True, repeat size 0.0005, above it True)
- Brier skill, Platt: does not count (same sign True, both exclude zero False, repeat size 0.0034, above it False)
- Brier resolution, Platt: does not count (same sign True, both exclude zero False, repeat size 0.0004, above it True)
