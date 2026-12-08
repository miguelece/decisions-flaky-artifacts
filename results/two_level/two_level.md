# Two-level intervals: seeds, Jev's repeat run and calibration refits

`python scripts/two_level.py {categories,budget_seeds,context,category_transfer}`, then `python scripts/two_level.py report`. 1,000 resamples: the published project draws (seed 20261013), and in each one the fine-tuned seeds drawn with replacement, one of Jev's two runs drawn where the repeat run covered the arm (ReproFlake four-way, IDoFT binary), and every BCTS and Platt fit refitted per fold on its validation tests weighted by the same project draw (draw seed 20261103). Points are the published ones. **Old** = the published interval and verdict (3/3 seeds for fine-tuned models, the single interval otherwise); **new** = the two-level interval, which for fine-tuned models must also agree with all three seeds' own intervals (project decision, 2026-11-03). k/3 is shown beside it. †n: resamples dropped as undefined.

Every recomputed point and published interval matched its source file; full-validation refits match the published fits within 0.0e+00.

## Summary

| Table | Verdicts | Changed | Median new/old interval width |
|---|---|---|---|
| Margins over the floor (`results/statistics/statistics.md`) | 48 | 1 | 1.16 |
| Sensitivity columns (`results/statistics/statistics.md`) | 66 | 3 | 1.11 |
| Budget differences (`results/budget_seeds/budget_seeds.md`) | 72 | 0 | 1.03 |
| Context experiment (`results/context/context.md`) | 126 | 2 | 1.08 |
| Category transfer (`results/category_transfer/transfer.md`) | 132 | 5 | 1.29 |

The statistics' ranks order the published points, which the two-level intervals keep, so the ranks cannot change. The per-category macro-F1 cells carry no verdict of their own (their intervals are below; the margins over the floor carry the verdicts). The paired tests among the top models and the equivalence tests are not rerun (project decision, 2026-11-03); the context experiment's sensitivity subsets are not rerun.

## Verdicts that change

| Quantity | Old | k/3 above / below | New | Old → new | Note |
|---|---|---|---|---|---|
| ReproFlake iDoFT-sourced ID/OD/NIO, Kev-4B minus length, BCTS | +0.080 [+0.025, +0.165] | 3/0 | +0.080 [-0.011, +0.168] | ahead → level |  |
| ReproFlake iDoFT-sourced ID/OD/NIO, Clef minus floor, BCTS | +0.060 [+0.001, +0.172] | — | +0.060 [-0.023, +0.155] | ahead → level | hosted, one run: no run-to-run term |
| ReproFlake iDoFT-sourced ID/OD/NIO, Jev minus floor, BCTS | +0.240 [+0.007, +0.303] | 1/0 | +0.240 [-0.013, +0.281] | ahead → level | Jev run drawn |
| FlakeBench margin minus ReproFlake margin, CE-only Laya-512, raw | +0.125 [+0.046, +0.208] | — | +0.125 [-0.029, +0.286] | ahead → level |  |
| Context idoft, Jev sentence arm minus test only, auprc, Platt | +0.017 [+0.004, +0.033] | 1/0 | +0.017 [-0.014, +0.034] | ahead → level | secondary column; Jev run drawn |
| Context idoft, Jev context minus test only, brier_skill, Platt | +0.054 [+0.015, +0.115] | 1/0 | +0.054 [-0.000, +0.121] | ahead → level | Jev run drawn |
| Transfer flakebench to reproflake (main), Kev-4B transfer minus floor, BCTS | +0.140 [+0.041, +0.241] | 3/0 | +0.140 [-0.002, +0.364] | ahead → level | secondary column |
| Transfer flakebench to reproflake (main), RLCD Laya-512 in dataset minus floor, BCTS | +0.107 [+0.026, +0.218] | 3/0 | +0.107 [-0.008, +0.206] | ahead → level | secondary column |
| Transfer reproflake to flakebench (main), Kev-4B transfer minus in dataset, BCTS | -0.098 [-0.172, -0.033] | 0/3 | -0.098 [-0.356, +0.064] | behind → level | secondary column |
| Transfer flakebench to reproflake (without concurrency), RLCD Laya-512 in dataset minus floor, BCTS | +0.107 [+0.026, +0.218] | 3/0 | +0.107 [-0.008, +0.206] | ahead → level | secondary column |
| Transfer reproflake to flakebench (without concurrency), Kev-4B transfer minus in dataset, BCTS | -0.168 [-0.245, -0.044] | 0/3 | -0.168 [-0.367, +0.059] | behind → level | secondary column |

## Per-category macro-F1 intervals, old and new

| Dataset | Model | Method | Macro-F1 | Old interval | New interval |
|---|---|---|---|---|---|
| FlakeBench | CodeBERT CE | raw | 0.221 | [0.153, 0.284] | [0.140, 0.286] |
| FlakeBench | CodeBERT CE | BCTS | 0.155 | [0.105, 0.207] | [0.103, 0.260] |
| FlakeBench | FlakyLens focal | raw | 0.509 | [0.419, 0.580] | [0.409, 0.586] |
| FlakeBench | FlakyLens focal | BCTS | 0.449 | [0.358, 0.553] | [0.323, 0.575] |
| FlakeBench | RLCD Laya-512 | raw | 0.411 | [0.337, 0.483] | [0.298, 0.543] |
| FlakeBench | RLCD Laya-512 | BCTS | 0.327 | [0.245, 0.438] | [0.223, 0.453] |
| FlakeBench | CE-only Laya-512 | raw | 0.398 | [0.341, 0.450] | [0.249, 0.529] |
| FlakeBench | CE-only Laya-512 | BCTS | 0.277 | [0.211, 0.358] | [0.159, 0.406] |
| FlakeBench | Kev-4B | raw | 0.640 | [0.550, 0.716] | [0.546, 0.719] |
| FlakeBench | Kev-4B | BCTS | 0.577 | [0.485, 0.698] | [0.450, 0.708] |
| FlakeBench | Clef ‡ | raw | 0.688 | [0.597, 0.759] | [0.597, 0.759] |
| FlakeBench | Clef ‡ | BCTS | 0.553 | [0.434, 0.666] | [0.401, 0.648] |
| FlakeBench | Clef-flash ‡ | raw | 0.589 | [0.509, 0.666] | [0.509, 0.666] |
| FlakeBench | Clef-flash ‡ | BCTS | 0.413 | [0.308, 0.530] | [0.292, 0.533] |
| FlakeBench | Jev ‡ | raw | 0.659 | [0.570, 0.727] | [0.570, 0.727] |
| FlakeBench | Jev ‡ | BCTS | 0.576 | [0.497, 0.661] | [0.399, 0.662] |
| ReproFlake | CodeBERT CE | raw | 0.251 | [0.205, 0.274] | [0.197, 0.293] |
| ReproFlake ID/OD/TD | CodeBERT CE | raw | 0.384 | [0.318, 0.399] | [0.317, 0.416] |
| ReproFlake | CodeBERT CE | BCTS | 0.246 | [0.196, 0.360] | [0.194, 0.383] |
| ReproFlake ID/OD/TD | CodeBERT CE | BCTS | 0.349 | [0.295, 0.497] | [0.288, 0.546] |
| ReproFlake | FlakyLens focal | raw | 0.323 | [0.235, 0.398] | [0.226, 0.411] |
| ReproFlake ID/OD/TD | FlakyLens focal | raw | 0.454 | [0.331, 0.557] | [0.311, 0.576] |
| ReproFlake | FlakyLens focal | BCTS | 0.300 | [0.209, 0.387] | [0.196, 0.388] |
| ReproFlake ID/OD/TD | FlakyLens focal | BCTS | 0.419 | [0.302, 0.541] | [0.279, 0.541] |
| ReproFlake | RLCD Laya-512 | raw | 0.266 | [0.210, 0.331] | [0.198, 0.350] |
| ReproFlake ID/OD/TD | RLCD Laya-512 | raw | 0.370 | [0.300, 0.465] | [0.295, 0.481] |
| ReproFlake | RLCD Laya-512 | BCTS | 0.292 | [0.222, 0.386] | [0.210, 0.383] |
| ReproFlake ID/OD/TD | RLCD Laya-512 | BCTS | 0.412 | [0.322, 0.533] | [0.298, 0.527] |
| ReproFlake | CE-only Laya-512 | raw | 0.302 | [0.226, 0.380] | [0.220, 0.394] |
| ReproFlake ID/OD/TD | CE-only Laya-512 | raw | 0.426 | [0.328, 0.541] | [0.318, 0.561] |
| ReproFlake | CE-only Laya-512 | BCTS | 0.320 | [0.239, 0.405] | [0.215, 0.396] |
| ReproFlake ID/OD/TD | CE-only Laya-512 | BCTS | 0.454 | [0.348, 0.570] | [0.309, 0.559] |
| ReproFlake | Kev-4B | raw | 0.394 | [0.293, 0.512] | [0.290, 0.541] |
| ReproFlake ID/OD/TD | Kev-4B | raw | 0.547 | [0.414, 0.656] | [0.414, 0.664] |
| ReproFlake | Kev-4B | BCTS | 0.418 | [0.309, 0.540] | [0.286, 0.507] |
| ReproFlake ID/OD/TD | Kev-4B | BCTS | 0.579 | [0.442, 0.716] | [0.411, 0.694] |
| ReproFlake | Clef ‡ | raw | 0.394 | [0.297, 0.475] | [0.297, 0.475] |
| ReproFlake ID/OD/TD | Clef ‡ | raw | 0.576 | [0.440, 0.676] | [0.440, 0.676] |
| ReproFlake | Clef ‡ | BCTS | 0.403 | [0.289, 0.507] | [0.266, 0.488] |
| ReproFlake ID/OD/TD | Clef ‡ | BCTS | 0.549 | [0.401, 0.683] | [0.392, 0.673] |
| ReproFlake | Clef-flash ‡ | raw | 0.404 | [0.300, 0.489] | [0.300, 0.489] |
| ReproFlake ID/OD/TD | Clef-flash ‡ | raw | 0.537 | [0.400, 0.646] | [0.400, 0.646] |
| ReproFlake | Clef-flash ‡ | BCTS | 0.452 | [0.302, 0.549] | [0.251, 0.492] |
| ReproFlake ID/OD/TD | Clef-flash ‡ | BCTS | 0.531 | [0.385, 0.681] | [0.350, 0.648] |
| ReproFlake | Jev | raw | 0.374 | [0.276, 0.460] | [0.279, 0.491] |
| ReproFlake ID/OD/TD | Jev | raw | 0.526 | [0.392, 0.642] | [0.389, 0.636] |
| ReproFlake | Jev | BCTS | 0.540 | [0.360, 0.603] | [0.279, 0.567] |
| ReproFlake ID/OD/TD | Jev | BCTS | 0.578 | [0.444, 0.681] | [0.390, 0.663] |

‡ Hosted model with one run (Clef and Clef-flash everywhere, Jev on FlakeBench): no run-to-run term, so the new interval adds only the calibration refits (BCTS rows). Jev's repeat run exists on ReproFlake and IDoFT only.
