# Borderline intervals at 10,000 resamples

`python scripts/borderline.py run {categories,budget_seeds,context,category_transfer}`, then `python scripts/borderline.py report`. The two-level resampling (`two_level.py`: projects, the fine-tuned seeds, Jev's two runs where the repeat run covered the arm, every BCTS and Platt fit refitted) at 10,000 resamples, read as ten replicates of 1,000. Replicate 0 is the two-level run's own draws, and it reproduces every published interval, k/3 and verdict exactly. **Published rule**: the project-only interval, and for fine-tuned models all three seeds' own intervals (3/3). **Two-level rule**: the two-level interval, and for fine-tuned models 3/3 as well (project decision, 2026-11-03). **Borderline**: a bound of the published project-only, two-level or per-seed interval within 0.01 of zero (1.0 on the budget differences' per-100 statistics). Monte Carlo (MC) SE of a bound: from the order statistics of its 10,000 values. **Not stable** (✗): the ten replicates do not agree, or 10,000 resamples change the published verdict, or moving a bound within 2 MC SEs of zero across it could change the verdict.

## Summary

| Table | Verdicts | Borderline | Not stable, published rule | Not stable, two-level rule | Not stable, either | Of which not borderline |
|---|---|---|---|---|---|---|
| Margins over the floor | 48 | 8 | 2 | 2 | 2 | 0 |
| Sensitivity columns | 66 | 36 | 6 | 8 | 11 | 0 |
| Budget differences | 72 | 27 | 7 | 7 | 7 | 1 |
| Context experiment | 126 | 41 | 1 | 2 | 2 | 0 |
| Category transfer | 132 | 38 | 9 | 8 | 11 | 3 |

Median MC SE of a borderline cell's bounds at 10,000 resamples: 0.0011 (per-100 rows included on their own scale).

## Examples

| Cell | Project-only, 10,000 (± MC SE) | Two-level, 10,000 (± MC SE) | Per seed, 10,000 | Published rule: 1,000 → 10,000; replicates | Two-level rule: 1,000 → 10,000; replicates | Why not stable |
|---|---|---|---|---|---|---|
| ReproFlake iDoFT-sourced ID/OD/NIO, Clef minus floor, BCTS | +0.060 [-0.001 ±0.000, +0.173 ±0.001] | +0.060 [-0.025 ±0.001, +0.156 ±0.002] | — | ahead → level ✗; level 8, ahead 2 | level → level; level 10 | 10,000 resamples differ from the published 1,000; replicates differ |
| ReproFlake iDoFT-sourced ID/OD/NIO, Jev minus floor, BCTS | +0.240 [+0.009 ±0.002, +0.307 ±0.001] | +0.240 [-0.015 ±0.001, +0.280 ±0.001] | [+0.009, +0.307] | ahead → ahead; ahead 10 | level → level; level 10 |  |
| ReproFlake without IDoFT overlap, Clef-flash minus length, BCTS | +0.150 [+0.001 ±0.001, +0.315 ±0.002] | +0.150 [-0.038 ±0.002, +0.298 ±0.003] | — | level → ahead ✗; level 5, ahead 5 | level → level; level 10 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| FlakeBench detection, Kev-4B (binary head) minus Length + surface features, top5_per_100 | +7.2 [+1.3 ±0.1, +13.7 ±0.1] | +7.2 [+1.0 ±0.1, +14.0 ±0.1] | [+2.5, +15.6] / [+0.5, +13.2] / [-0.3, +13.3] | level → level ✗; level 8, ahead 2 | level → level ✗; level 8, ahead 2 | replicates differ |
| Context reproflake, Jev context minus test only, auprc_NIO, BCTS | -0.273 [-0.366 ±0.002, -0.000 ±0.000] †534 | -0.273 [-0.412 ±0.006, -0.000 ±0.000] †534 | [-0.366, -0.000] | behind → behind ✗; behind 8, level 2 | behind → behind ✗; behind 7, level 3 | replicates differ; within 2 Monte Carlo SEs of zero |

## Verdicts that 10,000 resamples change

- ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, raw: published rule, level → ahead (ahead 9, level 1)
- ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, raw: two-level rule, level → ahead (ahead 9, level 1)
- ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, BCTS: two-level rule, level → ahead (ahead 6, level 4)
- ReproFlake without IDoFT overlap, Clef minus length, BCTS: two-level rule, ahead → level (level 8, ahead 2)
- ReproFlake iDoFT-sourced ID/OD/NIO, Clef minus floor, BCTS: published rule, ahead → level (level 8, ahead 2)
- ReproFlake without IDoFT overlap, Clef-flash minus length, raw: published rule, ahead → level (ahead 6, level 4)
- ReproFlake without IDoFT overlap, Clef-flash minus length, raw: two-level rule, ahead → level (ahead 6, level 4)
- ReproFlake without IDoFT overlap, Clef-flash minus floor, BCTS: two-level rule, ahead → level (level 6, ahead 4)
- ReproFlake without IDoFT overlap, Clef-flash minus length, BCTS: published rule, level → ahead (level 5, ahead 5)
- ReproFlake without IDoFT overlap, Jev minus length, BCTS: two-level rule, ahead → level (level 9, ahead 1)
- FlakeBench detection, CodeBERT CE minus Length-only, top5_per_100: published rule, level → ahead (ahead 7, level 3)
- FlakeBench detection, CodeBERT CE minus Length-only, top5_per_100: two-level rule, level → ahead (ahead 7, level 3)
- FlakeBench detection, Clef-flash (six-way P(flaky)) minus Length-only, top10_per_100: published rule, level → ahead (ahead 7, level 3)
- FlakeBench detection, Clef-flash (six-way P(flaky)) minus Length-only, top10_per_100: two-level rule, level → ahead (ahead 7, level 3)
- Transfer reproflake to flakebench (without concurrency), RLCD Laya-512 in dataset minus floor, raw: published rule, ahead → level (level 9, ahead 1)
- Transfer reproflake to flakebench (without concurrency), RLCD Laya-512 in dataset minus floor, raw: two-level rule, ahead → level (level 9, ahead 1)

## Cells whose verdict is not stable

| Cell | Project-only, 10,000 (± MC SE) | Two-level, 10,000 (± MC SE) | Per seed, 10,000 | Published rule: 1,000 → 10,000; replicates | Two-level rule: 1,000 → 10,000; replicates | Why not stable |
|---|---|---|---|---|---|---|
| ReproFlake margin over the floor, RLCD Laya-512, raw | +0.057 [+0.015 ±0.001, +0.110 ±0.001] | +0.057 [+0.006 ±0.000, +0.127 ±0.001] | [+0.016, +0.171] / [+0.001, +0.125] / [-0.000, +0.073] | level → level ✗; level 9, ahead 1 | level → level ✗; level 9, ahead 1 | replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake margin over the floor, CE-only Laya-512, BCTS | +0.111 [+0.048 ±0.001, +0.180 ±0.001] | +0.111 [+0.012 ±0.001, +0.181 ±0.001] | [+0.002, +0.171] / [+0.025, +0.189] / [+0.062, +0.246] | ahead → ahead ✗; ahead 9, level 1 | ahead → ahead ✗; ahead 9, level 1 | replicates differ |
| ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, raw | +0.079 [+0.014 ±0.001, +0.193 ±0.001] | +0.079 [+0.010 ±0.001, +0.232 ±0.010] | [+0.019, +0.427] / [+0.005, +0.143] / [+0.004, +0.141] | level → ahead ✗; ahead 9, level 1 | level → ahead ✗; ahead 9, level 1 | 10,000 resamples differ from the published 1,000; replicates differ |
| ReproFlake without IDoFT overlap, Kev-4B minus length, BCTS | +0.180 [+0.019 ±0.002, +0.331 ±0.002] | +0.180 [+0.002 ±0.002, +0.301 ±0.002] | [+0.020, +0.365] / [+0.012, +0.326] / [+0.017, +0.311] | ahead → ahead; ahead 10 | ahead → ahead ✗; ahead 7, level 3 | replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, BCTS | +0.080 [+0.031 ±0.001, +0.169 ±0.002] | +0.080 [+0.001 ±0.001, +0.175 ±0.002] | [+0.013, +0.124] / [+0.023, +0.156] / [+0.039, +0.320] | ahead → ahead; ahead 10 | level → ahead ✗; ahead 6, level 4 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake without IDoFT overlap, Clef minus length, raw | +0.148 [+0.007 ±0.002, +0.292 ±0.002] | +0.148 [+0.007 ±0.002, +0.292 ±0.002] | — | ahead → ahead ✗; ahead 9, level 1 | ahead → ahead ✗; ahead 9, level 1 | replicates differ |
| ReproFlake without IDoFT overlap, Clef minus length, BCTS | +0.203 [+0.043 ±0.002, +0.341 ±0.003] | +0.203 [-0.005 ±0.002, +0.306 ±0.002] | — | ahead → ahead; ahead 10 | ahead → level ✗; level 8, ahead 2 | 10,000 resamples differ from the published 1,000; replicates differ |
| ReproFlake iDoFT-sourced ID/OD/NIO, Clef minus floor, BCTS | +0.060 [-0.001 ±0.000, +0.173 ±0.001] | +0.060 [-0.025 ±0.001, +0.156 ±0.002] | — | ahead → level ✗; level 8, ahead 2 | level → level; level 10 | 10,000 resamples differ from the published 1,000; replicates differ |
| ReproFlake without IDoFT overlap, Clef-flash minus length, raw | +0.171 [-0.001 ±0.002, +0.339 ±0.003] | +0.171 [-0.001 ±0.002, +0.339 ±0.003] | — | ahead → level ✗; ahead 6, level 4 | ahead → level ✗; ahead 6, level 4 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake without IDoFT overlap, Clef-flash minus floor, BCTS | +0.183 [+0.042 ±0.002, +0.346 ±0.002] | +0.183 [-0.000 ±0.002, +0.329 ±0.002] | — | ahead → ahead; ahead 10 | ahead → level ✗; level 6, ahead 4 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake without IDoFT overlap, Clef-flash minus length, BCTS | +0.150 [+0.001 ±0.001, +0.315 ±0.002] | +0.150 [-0.038 ±0.002, +0.298 ±0.003] | — | level → ahead ✗; level 5, ahead 5 | level → level; level 10 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| ReproFlake without IDoFT overlap, Jev minus length, BCTS | +0.181 [+0.038 ±0.002, +0.323 ±0.002] | +0.181 [-0.010 ±0.002, +0.315 ±0.003] | [+0.038, +0.323] | ahead → ahead; ahead 10 | ahead → level ✗; level 9, ahead 1 | 10,000 resamples differ from the published 1,000; replicates differ |
| ReproFlake iDoFT-sourced ID/OD/NIO, Jev minus length, BCTS | +0.229 [-0.000 ±0.002, +0.293 ±0.001] | +0.229 [-0.029 ±0.001, +0.272 ±0.001] | [-0.000, +0.293] | level → level ✗; ahead 6, level 4 | level → level; level 10 | replicates differ; within 2 Monte Carlo SEs of zero |
| FlakeBench detection, CodeBERT CE minus Length-only, top5_per_100 | +6.6 [+1.8 ±0.1, +11.0 ±0.1] | +6.6 [+1.3 ±0.1, +11.5 ±0.1] | [+1.0, +10.6] / [+0.2, +12.0] / [+0.8, +13.4] | level → ahead ✗; ahead 7, level 3 | level → ahead ✗; ahead 7, level 3 | 10,000 resamples differ from the published 1,000; replicates differ; within 2 Monte Carlo SEs of zero |
| FlakeBench detection, Kev-4B (binary head) minus Length + surface features, top5_per_100 | +7.2 [+1.3 ±0.1, +13.7 ±0.1] | +7.2 [+1.0 ±0.1, +14.0 ±0.1] | [+2.5, +15.6] / [+0.5, +13.2] / [-0.3, +13.3] | level → level ✗; level 8, ahead 2 | level → level ✗; level 8, ahead 2 | replicates differ |
| FlakeBench detection, Kev-4B (six-way head) minus Length + surface features, top5_per_100 | +6.9 [+2.0 ±0.1, +12.7 ±0.1] | +6.9 [+1.7 ±0.1, +12.9 ±0.1] | [+1.7, +12.8] / [+0.3, +12.3] / [+2.3, +14.6] | ahead → ahead ✗; ahead 7, level 3 | ahead → ahead ✗; ahead 7, level 3 | replicates differ |
| FlakeBench detection, Clef (six-way P(flaky)) minus Length-only, top1_per_100 | +12.2 [+1.1 ±0.4, +25.6 ±0.2] | +12.2 [+1.1 ±0.4, +25.6 ±0.2] | — | ahead → ahead ✗; ahead 8, level 2 | ahead → ahead ✗; ahead 8, level 2 | replicates differ (not borderline) |
| FlakeBench detection, Clef (six-way P(flaky)) minus Length + surface features, top10_per_100 | +2.9 [+0.0 ±0.1, +6.5 ±0.1] | +2.9 [+0.0 ±0.1, +6.5 ±0.1] | — | level → level ✗; level 8, ahead 2 | level → level ✗; level 8, ahead 2 | replicates differ; within 2 Monte Carlo SEs of zero |
| FlakeBench detection, Clef-flash (six-way P(flaky)) minus Length-only, top10_per_100 | +2.7 [+0.1 ±0.1, +5.9 ±0.0] | +2.7 [+0.1 ±0.1, +5.9 ±0.0] | — | level → ahead ✗; ahead 7, level 3 | level → ahead ✗; ahead 7, level 3 | 10,000 resamples differ from the published 1,000; replicates differ |
| FlakeBench detection, Clef-flash (six-way P(flaky)) minus Length-only, auprc_fold | +0.034 [+0.002 ±0.001, +0.098 ±0.001] | +0.034 [+0.002 ±0.001, +0.098 ±0.001] | — | ahead → ahead ✗; ahead 9, level 1 | ahead → ahead ✗; ahead 9, level 1 | replicates differ |
| Context reproflake, Jev context minus test only, auprc_NIO, BCTS | -0.273 [-0.366 ±0.002, -0.000 ±0.000] †534 | -0.273 [-0.412 ±0.006, -0.000 ±0.000] †534 | [-0.366, -0.000] | behind → behind ✗; behind 8, level 2 | behind → behind ✗; behind 7, level 3 | replicates differ; within 2 Monte Carlo SEs of zero |
| Context idoft, Jev context minus test only, brier_skill, Platt | +0.054 [+0.016 ±0.000, +0.116 ±0.001] | +0.054 [-0.002 ±0.001, +0.126 ±0.002] | [+0.016, +0.116] | ahead → ahead; ahead 10 | level → level ✗; level 9, ahead 1 | replicates differ |
| Transfer flakebench to reproflake (main), Kev-4B transfer minus floor, BCTS | +0.140 [+0.042 ±0.001, +0.245 ±0.002] | +0.140 [-0.007 ±0.002, +0.376 ±0.003] | [+0.019, +0.232] / [+0.043, +0.274] / [+0.030, +0.282] | ahead → ahead; ahead 10 | level → level ✗; level 8, ahead 2 | replicates differ (secondary column) |
| Transfer flakebench to reproflake (main), CE-only Laya-512 transfer minus floor, raw | -0.094 [-0.153 ±0.001, -0.025 ±0.001] | -0.094 [-0.159 ±0.001, -0.021 ±0.001] | [-0.163, -0.021] / [-0.133, -0.002] / [-0.183, -0.028] | behind → behind ✗; behind 8, level 2 | behind → behind ✗; behind 8, level 2 | replicates differ |
| Transfer flakebench to reproflake (main), RLCD Laya-512 in dataset minus floor, BCTS | +0.107 [+0.025 ±0.001, +0.220 ±0.002] | +0.107 [-0.008 ±0.001, +0.212 ±0.001] | [+0.005, +0.185] / [+0.008, +0.257] / [+0.023, +0.259] | ahead → ahead ✗; ahead 9, level 1 | level → level; level 10 | replicates differ (secondary column) |
| Transfer reproflake to flakebench (main), CodeBERT CE transfer minus floor, BCTS | -0.103 [-0.162 ±0.001, -0.039 ±0.001] | -0.103 [-0.191 ±0.001, +0.050 ±0.002] | [-0.199, -0.058] / [-0.137, +0.001] / [-0.184, -0.010] | level → level ✗; level 6, behind 4 | level → level; level 10 | replicates differ; within 2 Monte Carlo SEs of zero (secondary column) |
| Transfer flakebench to reproflake (without concurrency), RLCD Laya-512 in dataset minus floor, BCTS | +0.107 [+0.025 ±0.001, +0.220 ±0.002] | +0.107 [-0.008 ±0.001, +0.212 ±0.001] | [+0.005, +0.185] / [+0.008, +0.257] / [+0.023, +0.259] | ahead → ahead ✗; ahead 9, level 1 | level → level; level 10 | replicates differ (secondary column) |
| Transfer reproflake to flakebench (without concurrency), Kev-4B transfer minus in dataset, raw | -0.307 [-0.421 ±0.001, -0.069 ±0.003] | -0.307 [-0.431 ±0.001, -0.063 ±0.003] | [-0.381, +0.003] / [-0.468, -0.141] / [-0.425, -0.055] | level → level ✗; level 6, behind 4 | level → level ✗; level 6, behind 4 | replicates differ; within 2 Monte Carlo SEs of zero (not borderline) |
| Transfer reproflake to flakebench (without concurrency), CodeBERT CE transfer minus floor, raw | -0.169 [-0.214 ±0.000, -0.045 ±0.002] | -0.169 [-0.214 ±0.000, -0.041 ±0.002] | [-0.212, -0.054] / [-0.218, -0.047] / [-0.216, -0.011] | behind → behind ✗; behind 9, level 1 | behind → behind ✗; behind 9, level 1 | replicates differ (not borderline) |
| Transfer reproflake to flakebench (without concurrency), CodeBERT CE transfer minus in dataset, BCTS | -0.168 [-0.342 ±0.003, -0.046 ±0.002] | -0.168 [-0.406 ±0.003, +0.006 ±0.003] †2 | [-0.271, -0.065] / [-0.362, +0.002] / [-0.440, -0.022] | level → level ✗; level 6, behind 4 | level → level ✗; level 9, behind 1 | replicates differ; within 2 Monte Carlo SEs of zero (secondary column) |
| Transfer reproflake to flakebench (without concurrency), CE-only Laya-512 in dataset minus floor, BCTS | +0.178 [+0.077 ±0.001, +0.321 ±0.001] | +0.178 [+0.005 ±0.002, +0.343 ±0.002] †2 | [+0.046, +0.435] / [+0.084, +0.328] / [-0.001, +0.324] | level → level ✗; level 5, ahead 5 | level → level ✗; level 7, ahead 3 | replicates differ; within 2 Monte Carlo SEs of zero (secondary column) |
| Transfer reproflake to flakebench (without concurrency), RLCD Laya-512 in dataset minus floor, raw | +0.247 [+0.149 ±0.001, +0.350 ±0.001] | +0.247 [+0.103 ±0.002, +0.417 ±0.002] | [+0.160, +0.496] / [+0.109, +0.395] / [-0.007, +0.296] | ahead → level ✗; level 9, ahead 1 | ahead → level ✗; level 9, ahead 1 | 10,000 resamples differ from the published 1,000; replicates differ |
| Transfer reproflake to flakebench (without concurrency), FlakyLens focal transfer minus in dataset, BCTS | -0.304 [-0.383 ±0.001, -0.219 ±0.001] | -0.304 [-0.474 ±0.002, -0.017 ±0.005] †2 | [-0.417, -0.085] / [-0.405, -0.180] / [-0.460, -0.249] | behind → behind; behind 10 | behind → behind ✗; behind 9, level 1 | replicates differ (secondary column; not borderline) |

Intervals are 95% percentile intervals over 10,000 resamples; ±: the MC SE of that bound. †n: resamples dropped as undefined. Replicates: how many of the ten 1,000-resample replicates give each verdict. Points are the published ones.
