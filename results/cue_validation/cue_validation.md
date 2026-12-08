# C2: the cue list against FlakeBench's category labels

`python scripts/cue_validation.py`. The list is `docs/cues.md`, frozen at tag `cues-v1` (commit `5735451`); this run checked that the list and the tagger are unchanged. FlakeBench's flaky tests in the frozen folds, each tagged on its model input. Precision: the share of tests carrying the cue that carry the mapped label; recall: the share of tests carrying the label that carry the cue; label share: the label's share of the arm's flaky tests, which a tag assigned at random would reach as precision. Intervals: 95%, 1,000 project resamples (seed 20261013) over the arm's tests.

The primary arm leaves out the flaky tests among the 74 examples read while the list was extended; the second arm is every flaky test.

## Not read while the list was extended (primary) (n = 239, 89 projects)

| FlakeBench label | Cue category | Labelled | Tagged | Both | Precision [95% CI] | Recall [95% CI] | Label share | Precision minus label share |
|---|---|---|---|---|---|---|---|---|
| async wait | sleep or wait | 66 | 79 | 49 | 0.62 [0.46, 0.77] | 0.74 [0.63, 0.85] | 0.28 | +0.34 [+0.23, +0.46] |
| time | clock or date | 32 | 28 | 18 | 0.64 [0.38, 0.92] | 0.56 [0.40, 0.74] | 0.13 | +0.51 [+0.27, +0.77] |
| unordered collections | hash-based or unordered iteration | 35 | 40 | 20 | 0.50 [0.28, 0.74] | 0.57 [0.36, 0.76] | 0.15 | +0.35 [+0.16, +0.56] |
| concurrency | threads | 25 | 37 | 13 | 0.35 [0.08, 0.57] | 0.52 [0.15, 0.75] | 0.10 | +0.25 [+0.03, +0.41] |

Share tagged "nothing visible in the test", per FlakeBench category:

| FlakeBench label | Tests | Nothing visible [95% CI] |
|---|---|---|
| async wait | 66 | 0.14 [0.05, 0.23] |
| concurrency | 25 | 0.16 [0.00, 0.45] |
| test order dependency | 81 | 0.58 [0.27, 0.77] |
| time | 32 | 0.31 [0.14, 0.47] |
| unordered collections | 35 | 0.40 [0.21, 0.62] |

Tests per FlakeBench category carrying each cue (a test can carry several):

| FlakeBench label | Tests | sleep or wait | clock or date | hash-based or unordered iteration | shared static state | threads | network or file I/O | nothing visible in the test |
|---|---|---|---|---|---|---|---|---|
| async wait | 66 | 49 | 4 | 9 | 2 | 18 | 10 | 9 |
| concurrency | 25 | 16 | 0 | 5 | 0 | 13 | 3 | 4 |
| test order dependency | 81 | 7 | 6 | 3 | 8 | 3 | 12 | 47 |
| time | 32 | 6 | 18 | 3 | 0 | 3 | 2 | 10 |
| unordered collections | 35 | 1 | 0 | 20 | 0 | 0 | 2 | 14 |

## All flaky tests (n = 276, 97 projects)

| FlakeBench label | Cue category | Labelled | Tagged | Both | Precision [95% CI] | Recall [95% CI] | Label share | Precision minus label share |
|---|---|---|---|---|---|---|---|---|
| async wait | sleep or wait | 76 | 100 | 59 | 0.59 [0.43, 0.74] | 0.78 [0.67, 0.86] | 0.28 | +0.31 [+0.21, +0.41] |
| time | clock or date | 33 | 32 | 19 | 0.59 [0.34, 0.87] | 0.58 [0.40, 0.73] | 0.12 | +0.47 [+0.25, +0.73] |
| unordered collections | hash-based or unordered iteration | 40 | 46 | 23 | 0.50 [0.27, 0.73] | 0.57 [0.39, 0.75] | 0.14 | +0.36 [+0.17, +0.55] |
| concurrency | threads | 37 | 46 | 19 | 0.41 [0.19, 0.60] | 0.51 [0.28, 0.68] | 0.13 | +0.28 [+0.10, +0.43] |

Share tagged "nothing visible in the test", per FlakeBench category:

| FlakeBench label | Tests | Nothing visible [95% CI] |
|---|---|---|
| async wait | 76 | 0.12 [0.05, 0.21] |
| concurrency | 37 | 0.16 [0.04, 0.40] |
| test order dependency | 90 | 0.58 [0.30, 0.76] |
| time | 33 | 0.30 [0.15, 0.45] |
| unordered collections | 40 | 0.38 [0.20, 0.57] |

Tests per FlakeBench category carrying each cue (a test can carry several):

| FlakeBench label | Tests | sleep or wait | clock or date | hash-based or unordered iteration | shared static state | threads | network or file I/O | nothing visible in the test |
|---|---|---|---|---|---|---|---|---|
| async wait | 76 | 59 | 4 | 10 | 2 | 20 | 14 | 9 |
| concurrency | 37 | 24 | 3 | 6 | 0 | 19 | 7 | 6 |
| test order dependency | 90 | 9 | 6 | 4 | 8 | 3 | 13 | 52 |
| time | 33 | 6 | 19 | 3 | 0 | 3 | 2 | 10 |
| unordered collections | 40 | 2 | 0 | 23 | 0 | 1 | 2 | 15 |

## Beside it

- Unmapped cue categories (no FlakeBench counterpart): shared static state, network or file I/O. Unmapped FlakeBench category (no cue counterpart): test order dependency. Their counts are in the tables above.
- Agreement with IDoFT's root-cause split (A28, 1,023 IDoFT tests, "nothing visible" against "cause in another test"): Cohen's kappa -0.009 [-0.096, +0.093].
- Flaky tests among the read examples: 37 of 276.

## Paragraph for the final report's method section

Cues are a fixed, deterministic list of text patterns in six categories (sleep or wait, clock or date, hash-based or unordered iteration, shared static state, threads, and network or file I/O), run over exactly the code each model reads; a test that matches none is tagged "nothing visible in the test". The list (docs/cues.md, frozen at tag cues-v1) was extended after reading some examples, so it is a choice made after seeing data. On the 239 FlakeBench flaky tests not among those examples, it agrees with FlakeBench's own categories as follows: sleep or wait against async wait: precision 0.62, recall 0.74; clock or date against time: precision 0.64, recall 0.56; hash-based or unordered iteration against unordered collections: precision 0.50, recall 0.57; threads against concurrency: precision 0.35, recall 0.52; each precision is above its label's share of flaky tests, by +0.25 to +0.51 (every 95% interval above zero). Against IDoFT's split of root causes (in the test itself or in another test) its agreement is at chance (Cohen's kappa -0.009 [-0.096, +0.093]). We therefore use cues only to describe test code, never as the cause of a test's flakiness or as a model's reason for its score.
