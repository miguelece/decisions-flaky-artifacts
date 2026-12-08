# A31: table hygiene: captions, funnels, perfect cells, bin counts

`python scripts/table_hygiene.py`. Scope (project decision, 2026-11-11): P2's package and the shared outputs in `results/final/`; W uses `src/eval/metrics.py::bin_counts` for every ECE it cites. Every count below is checked against the output that published it, and every ECE is recomputed from the saved predictions and matches its saved value to 1e-09.

## (a) Captions

Every table caption in `results/report_package/` must name the unit (per test, project or fold; per 100 reviewed), the split (four test folds, pooled or fold-averaged; seed mean), the denominator (n tests), the calibration (raw, Platt or BCTS) and the interval type, or say that there is none. Markdown: the section's prose and block captions. LaTeX: `\caption` and the block rows.

**Before A31 (`570a368`):** 16 of 16 captions miss an element. **Now:** 0 of 16. A31 rewrote the notes in `scripts/report_package.py` and put them into the LaTeX captions (the short form, for a list of tables, is the title); no table cell changed.

| Table | Format | Missing before | Missing now |
|---|---|---|---|
| Tests removed before training, by reason and label | Markdown | split, denominator, calibration, interval | none |
| FlakeBench per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1 | Markdown | unit, split, denominator | none |
| ReproFlake per-category AUPRC (fold-averaged) and macro-F1 | Markdown | unit, split, denominator, calibration, interval | none |
| Detection: fold-averaged AUPRC and review budgets | Markdown | unit, interval | none |
| IDoFT: non-flaky tests among the least suspicious | Markdown | unit, split, denominator, calibration, interval | none |
| Categorization of flaky tests: top-1 and top-2 accuracy | Markdown | unit, split, calibration, interval | none |
| Adding context: with context minus test only | Markdown | split, denominator, calibration, interval | none |
| Category transfer between FlakeBench and ReproFlake (mapped classes ID, OD, TD) | Markdown | unit, split | none |
| FlakeBench per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1 | LaTeX (categories-flakebench.tex) | unit, denominator, calibration, interval | none |
| ReproFlake per-category AUPRC (fold-averaged) and macro-F1 | LaTeX (categories-reproflake.tex) | unit, denominator, calibration, interval | none |
| Adding context: with context minus test only | LaTeX (context.tex) | unit, split, denominator, calibration, interval | none |
| Tests removed before training, by reason and label | LaTeX (drops.tex) | unit, split, denominator, calibration, interval | none |
| Category transfer between FlakeBench and ReproFlake (mapped classes ID, OD, TD) | LaTeX (transfer.tex) | unit, split, calibration, interval | none |
| Categorization of flaky tests: top-1 and top-2 accuracy | LaTeX (usefulness-categorization.tex) | unit, split, calibration, interval | none |
| Detection: fold-averaged AUPRC and review budgets | LaTeX (usefulness-detection.tex) | unit, calibration, interval | none |
| IDoFT: non-flaky tests among the least suspicious | LaTeX (usefulness-idoft-nonflaky.tex) | unit, split, denominator, calibration, interval | none |

Figures' captions are the authors' prose in the report; P2's README names what each figure shows.

## (b) From what each dataset lists to what is scored

Per step, what it removes against what it keeps, by label (FlakeBench, IDoFT) or category (ReproFlake, FlakyFix). Two labels: Fisher's exact test. Categories: chi-square, with a Monte Carlo p from 10,000 random removals of the same size (seed 20261013), since several cells are small. FlakyFix rows can carry several categories, so each category gets Fisher's test and Holm runs over the categories (A33's method).

| Dataset | Step | In | Removed | Kept | Removed vs kept, against the label |
|---|---|---|---|---|---|
| FlakeBench | empty after model_input | flaky 280, non-flaky 8,294 | flaky 0, non-flaky 32 | flaky 280, non-flaky 8,262 | Fisher p 0.626 |
| FlakeBench | exact raw duplicate | flaky 280, non-flaky 8,262 | flaky 0, non-flaky 139 | flaky 280, non-flaky 8,123 | Fisher p 0.015 |
| FlakeBench | duplicate only after model_input | flaky 280, non-flaky 8,123 | flaky 4, non-flaky 189 | flaky 276, non-flaky 7,934 | Fisher p 0.419 |
| IDoFT (binary subset) | empty after model_input | flaky 3,226, non-flaky 587 | flaky 0, non-flaky 0 | flaky 3,226, non-flaky 587 | none (nothing removed) |
| IDoFT (binary subset) | exact raw duplicate | flaky 3,226, non-flaky 587 | flaky 58, non-flaky 20 | flaky 3,168, non-flaky 567 | Fisher p 0.017 |
| IDoFT (binary subset) | duplicate only after model_input | flaky 3,168, non-flaky 567 | flaky 40, non-flaky 2 | flaky 3,128, non-flaky 565 | Fisher p 0.079 |
| ReproFlake | rows without a category (Unclassified) | 1,115 | 9 | 1,106 | none (no category to compare) |
| ReproFlake | test class file found | ID 819, OD 126, NIO 125, TD 36 | ID 19, OD 0, NIO 0, TD 0 | ID 800, OD 126, NIO 125, TD 36 | χ² 6.8, df 3, Monte Carlo p 0.069 (asymptotic 0.079) |
| ReproFlake | test method text found | ID 800, OD 126, NIO 125, TD 36 | ID 0, OD 1, NIO 4, TD 0 | ID 800, OD 125, NIO 121, TD 36 | χ² 24.7, df 3, Monte Carlo p 0.002 (asymptotic < 0.001) |
| ReproFlake | model input built | ID 800, OD 125, NIO 121, TD 36 | ID 0, OD 0, NIO 0, TD 0 | ID 800, OD 125, NIO 121, TD 36 | none (nothing removed) |
| ReproFlake | duplicate model input (the same rule as F2) | ID 800, OD 125, NIO 121, TD 36 | ID 123, OD 2, NIO 16, TD 0 | ID 677, OD 123, NIO 105, TD 36 | χ² 23.7, df 3, Monte Carlo p < 0.001 (asymptotic < 0.001) |
| FlakyFix | no IDoFT flaky row with the same class and method | 562 | 102 | 460 | Fisher per category, Holm: smallest p < 0.001; below 0.05: `misc`, `reset_variable` |
| FlakyFix | matches only IDoFT rows outside the scored set | 460 | 23 | 437 (438 scored tests) | Fisher per category, Holm: smallest p < 0.001; below 0.05: `reset_variable` |

FlakeBench and IDoFT: F2's reasons, each removed test under the first reason that removes it; the first column is (flaky, non-flaky). ReproFlake: preliminary T1 and T2 (`results/reproflake/tests/summary.json`, `results/reproflake/checks/dupes.json`). FlakyFix: rows of `IdoFT_dataset_filtered.csv` classed with E9's rule (A33); its per-category shares are in the JSON.

**FlakyFix, no IDoFT flaky row with the same class and method:** rows removed 102, kept 460.

| Category | Removed (n, share) | Kept (n, share) | Fisher p | Holm p |
|---|---|---|---|---|
| `change_assertion` | 43 (42.2%) | 132 (28.7%) | 0.009 | 0.103 |
| `change_condition` | 27 (26.5%) | 82 (17.8%) | 0.053 | 0.527 |
| `reset_variable` | 0 (0.0%) | 98 (21.3%) | < 0.001 | < 0.001 |
| `change_data_structure` | 12 (11.8%) | 65 (14.1%) | 0.634 | 1.000 |
| `handle_exceptions` | 4 (3.9%) | 43 (9.3%) | 0.077 | 0.695 |
| `reorder_data` | 4 (3.9%) | 35 (7.6%) | 0.279 | 1.000 |
| `misc` | 14 (13.7%) | 23 (5.0%) | 0.003 | 0.042 |
| `reorder_parameters` | 7 (6.9%) | 28 (6.1%) | 0.820 | 1.000 |
| `change_data_format` | 12 (11.8%) | 18 (3.9%) | 0.005 | 0.064 |
| `call_static_method` | 0 (0.0%) | 9 (2.0%) | 0.375 | 1.000 |
| `string_matching` | 0 (0.0%) | 5 (1.1%) | 0.591 | 1.000 |
| `change_timezone` | 0 (0.0%) | 3 (0.7%) | 1.000 | 1.000 |
| `sleep` | 0 (0.0%) | 3 (0.7%) | 1.000 | 1.000 |
| `set_timeout` | 0 (0.0%) | 2 (0.4%) | 1.000 | 1.000 |

**FlakyFix, matches only IDoFT rows outside the scored set:** rows removed 23, kept 437.

| Category | Removed (n, share) | Kept (n, share) | Fisher p | Holm p |
|---|---|---|---|---|
| `change_assertion` | 1 (4.3%) | 131 (30.0%) | 0.007 | 0.097 |
| `reset_variable` | 16 (69.6%) | 82 (18.8%) | < 0.001 | < 0.001 |
| `change_condition` | 6 (26.1%) | 76 (17.4%) | 0.271 | 1.000 |
| `change_data_structure` | 1 (4.3%) | 64 (14.6%) | 0.227 | 1.000 |
| `handle_exceptions` | 0 (0.0%) | 43 (9.8%) | 0.152 | 1.000 |
| `reorder_data` | 0 (0.0%) | 35 (8.0%) | 0.242 | 1.000 |
| `reorder_parameters` | 0 (0.0%) | 28 (6.4%) | 0.385 | 1.000 |
| `misc` | 0 (0.0%) | 23 (5.3%) | 0.620 | 1.000 |
| `change_data_format` | 0 (0.0%) | 18 (4.1%) | 1.000 | 1.000 |
| `call_static_method` | 0 (0.0%) | 9 (2.1%) | 1.000 | 1.000 |
| `string_matching` | 0 (0.0%) | 5 (1.1%) | 1.000 | 1.000 |
| `change_timezone` | 0 (0.0%) | 3 (0.7%) | 1.000 | 1.000 |
| `sleep` | 0 (0.0%) | 3 (0.7%) | 1.000 | 1.000 |
| `set_timeout` | 0 (0.0%) | 2 (0.5%) | 1.000 | 1.000 |

## (c) Cells at exactly 0 or 1, and zero-width intervals

Scanned: every Markdown table in the 40 Markdown files under `results/final/`. Flagged: a metric cell (a decimal or a share, not a count, rank, p-value or k/3) that is per class, per category or per fold and reads exactly 0 or 1 (0 or 100 per 100), or has an interval bound there; and any metric cell whose interval has zero width. Signed cells are differences: only a zero-width interval flags them.

**168 cells flagged:** bound at 0 or 1 63, exactly 0 or 1 49, zero-width interval 103. n found for 168; 0 have no n in the table or its source.

| File | Table | Row | Column | Cell | Flag | n (from) |
|---|---|---|---|---|---|---|
| `a/A11/a11.md` | Kev-4B | reset_variable | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 82 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | reset_variable | Fixed twin: share ≥ 0.5 (FPR) | 0.98 [0.83, 1.00] | bound at 0 or 1 | 81 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | handle_exceptions | Flaky: share ≥ 0.5 | 0.99 [0.92, 1.00] | bound at 0 or 1 | 43 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | handle_exceptions | Fixed twin: share ≥ 0.5 (FPR) | 0.83 [0.17, 1.00] | bound at 0 or 1 | 42 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | reorder_data | Flaky: share ≥ 0.5 | 0.99 [0.97, 1.00] | bound at 0 or 1 | 35 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | reorder_parameters | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 28 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | reorder_parameters | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 26 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | misc | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 23 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | misc | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 15 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | change_data_format | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 18 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | change_data_format | Fixed twin: share ≥ 0.5 (FPR) | 0.65 [0.00, 1.00] | bound at 0 or 1 | 17 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | call_static_method | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 9 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | call_static_method | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | call_static_method | Pair gap | -0.03 [-0.03, -0.03] | zero-width interval | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | string_matching | Flaky: share ≥ 0.5 | 0.80 [0.00, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | string_matching | Fixed twin: share ≥ 0.5 (FPR) | 0.13 [0.00, 0.17] | bound at 0 or 1 | 5 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | change_timezone | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | change_timezone | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | change_timezone | Pair gap | +0.01 [+0.01, +0.01] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | sleep | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | sleep | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | set_timeout | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | Kev-4B | set_timeout | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | Kev-4B | set_timeout | Pair gap | -0.00 [-0.00, -0.00] | zero-width interval | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | reset_variable | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 82 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | reset_variable | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [0.97, 1.00] | exactly 0 or 1 | 81 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | handle_exceptions | Flaky: share ≥ 0.5 | 0.98 [0.89, 1.00] | bound at 0 or 1 | 43 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | handle_exceptions | Fixed twin: share ≥ 0.5 (FPR) | 0.93 [0.59, 1.00] | bound at 0 or 1 | 42 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | reorder_data | Flaky: share ≥ 0.5 | 0.95 [0.89, 1.00] | bound at 0 or 1 | 35 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | reorder_data | Fixed twin: share ≥ 0.5 (FPR) | 0.81 [0.74, 1.00] | bound at 0 or 1 | 32 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | reorder_parameters | Flaky: share ≥ 0.5 | 0.95 [0.75, 1.00] | bound at 0 or 1 | 28 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | reorder_parameters | Fixed twin: share ≥ 0.5 (FPR) | 0.95 [0.69, 1.00] | bound at 0 or 1 | 26 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | reorder_parameters | Pair gap | -0.00 [-0.00, +0.00] | zero-width interval | 26 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | misc | Fixed twin: share ≥ 0.5 (FPR) | 0.91 [0.76, 1.00] | bound at 0 or 1 | 15 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | change_data_format | Flaky: share ≥ 0.5 | 0.93 [0.50, 1.00] | bound at 0 or 1 | 18 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | change_data_format | Fixed twin: share ≥ 0.5 (FPR) | 0.84 [0.33, 1.00] | bound at 0 or 1 | 17 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | call_static_method | Flaky: share ≥ 0.5 | 0.85 [0.85, 0.85] | zero-width interval | 9 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | call_static_method | Fixed twin: share ≥ 0.5 (FPR) | 0.85 [0.85, 0.85] | zero-width interval | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | call_static_method | Pair gap | +0.00 [+0.00, +0.00] | zero-width interval | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | string_matching | Flaky: share ≥ 0.5 | 0.93 [0.67, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | string_matching | Fixed twin: share ≥ 0.5 (FPR) | 0.93 [0.67, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | change_timezone | Flaky: share ≥ 0.5 | 0.78 [0.78, 0.78] | zero-width interval | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | change_timezone | Fixed twin: share ≥ 0.5 (FPR) | 0.78 [0.78, 0.78] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | change_timezone | Pair gap | -0.01 [-0.01, -0.01] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | sleep | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | sleep | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | sleep | Pair gap | -0.01 [-0.01, -0.01] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | set_timeout | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | FlakyLens focal | set_timeout | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | FlakyLens focal | set_timeout | Pair gap | -0.00 [-0.00, -0.00] | zero-width interval | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | change_assertion | Flaky: share ≥ 0.5 | 0.99 [0.97, 1.00] | bound at 0 or 1 | 132 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | reset_variable | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 82 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | reset_variable | Fixed twin: share ≥ 0.5 (FPR) | 0.99 [0.93, 1.00] | bound at 0 or 1 | 81 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | change_condition | Flaky: share ≥ 0.5 | 1.00 [0.99, 1.00] | exactly 0 or 1 | 76 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | change_data_structure | Flaky: share ≥ 0.5 | 0.97 [0.91, 1.00] | bound at 0 or 1 | 65 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | handle_exceptions | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 43 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | handle_exceptions | Fixed twin: share ≥ 0.5 (FPR) | 0.96 [0.76, 1.00] | bound at 0 or 1 | 42 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | reorder_data | Flaky: share ≥ 0.5 | 0.99 [0.97, 1.00] | bound at 0 or 1 | 35 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | reorder_data | Fixed twin: share ≥ 0.5 (FPR) | 0.96 [0.90, 1.00] | bound at 0 or 1 | 32 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | reorder_parameters | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 28 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | reorder_parameters | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 26 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | misc | Fixed twin: share ≥ 0.5 (FPR) | 0.91 [0.76, 1.00] | bound at 0 or 1 | 15 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | change_data_format | Flaky: share ≥ 0.5 | 0.85 [0.79, 1.00] | bound at 0 or 1 | 18 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | change_data_format | Fixed twin: share ≥ 0.5 (FPR) | 0.80 [0.74, 1.00] | bound at 0 or 1 | 17 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | call_static_method | Flaky: share ≥ 0.5 | 0.96 [0.96, 0.96] | zero-width interval | 9 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | call_static_method | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | call_static_method | Pair gap | -0.01 [-0.01, -0.01] | zero-width interval | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | string_matching | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 5 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | string_matching | Fixed twin: share ≥ 0.5 (FPR) | 0.87 [0.83, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | change_timezone | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | change_timezone | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | change_timezone | Pair gap | +0.04 [+0.04, +0.04] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | sleep | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | sleep | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | set_timeout | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | CE-only Laya-512 | set_timeout | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | CE-only Laya-512 | set_timeout | Pair gap | -0.00 [-0.00, -0.00] | zero-width interval | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | reset_variable | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 82 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | reset_variable | Fixed twin: share ≥ 0.5 (FPR) | 0.99 [0.90, 1.00] | bound at 0 or 1 | 81 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | change_condition | Flaky: share ≥ 0.5 | 0.99 [0.96, 1.00] | bound at 0 or 1 | 76 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | change_data_structure | Fixed twin: share ≥ 0.5 (FPR) | 0.96 [0.90, 1.00] | bound at 0 or 1 | 39 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | handle_exceptions | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 43 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | handle_exceptions | Fixed twin: share ≥ 0.5 (FPR) | 0.96 [0.79, 1.00] | bound at 0 or 1 | 42 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | reorder_data | Flaky: share ≥ 0.5 | 0.97 [0.95, 1.00] | bound at 0 or 1 | 35 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | reorder_data | Fixed twin: share ≥ 0.5 (FPR) | 0.94 [0.89, 1.00] | bound at 0 or 1 | 32 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | reorder_parameters | Flaky: share ≥ 0.5 | 0.99 [0.93, 1.00] | bound at 0 or 1 | 28 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | reorder_parameters | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 26 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | misc | Flaky: share ≥ 0.5 | 0.97 [0.92, 1.00] | bound at 0 or 1 | 23 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | misc | Fixed twin: share ≥ 0.5 (FPR) | 0.96 [0.88, 1.00] | bound at 0 or 1 | 15 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | change_data_format | Flaky: share ≥ 0.5 | 0.98 [0.97, 1.00] | bound at 0 or 1 | 18 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | change_data_format | Fixed twin: share ≥ 0.5 (FPR) | 0.90 [0.87, 1.00] | bound at 0 or 1 | 17 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | call_static_method | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 9 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | call_static_method | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | call_static_method | Pair gap | -0.01 [-0.01, -0.01] | zero-width interval | 9 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | string_matching | Flaky: share ≥ 0.5 | 0.93 [0.67, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | string_matching | Fixed twin: share ≥ 0.5 (FPR) | 0.87 [0.33, 1.00] | bound at 0 or 1 | 5 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | change_timezone | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | change_timezone | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | change_timezone | Pair gap | +0.01 [+0.01, +0.01] | zero-width interval | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | sleep | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | sleep | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 3 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | set_timeout | Flaky: share ≥ 0.5 | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column) |
| `a/A11/a11.md` | RLCD Laya-512 | set_timeout | Fixed twin: share ≥ 0.5 (FPR) | 1.00 [1.00, 1.00] | zero-width interval, exactly 0 or 1 | 2 (the row's 'n (twins)' column, second number) |
| `a/A11/a11.md` | RLCD Laya-512 | set_timeout | Pair gap | +0.00 [+0.00, +0.00] | zero-width interval | 2 (the row's 'n (twins)' column, second number) |
| `a/A28/step2.md` | Recall at the budget | CodeBERT CE (seed 42) | in the test itself | 0.944 [0.904, 1.000] | bound at 0 or 1 | 177 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef | in the test itself | 0.966 [0.820, 1.000] | bound at 0 or 1 | 177 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef-flash | in the test itself | 0.915 [0.890, 1.000] | bound at 0 or 1 | 177 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Jev | in the test itself | 0.955 [0.860, 1.000] | bound at 0 or 1 | 177 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Length + surface features | in the test itself | 0.972 [0.882, 1.000] | bound at 0 or 1 | 177 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | CodeBERT CE (seed 42) | in another test | 0.750 [0.458, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | CodeBERT CE (seed 42) | in the test itself | 0.900 [0.885, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | FlakyLens focal | in another test | 0.854 [0.717, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | FlakyLens focal | in the test itself | 0.988 [0.986, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | RLCD Laya-512 | in another test | 0.833 [0.644, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | RLCD Laya-512 | in the test itself | 0.979 [0.976, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | CE-only Laya-512 | in the test itself | 1.000 [1.000, 1.000] †7 | zero-width interval, exactly 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Kev-4B | in another test | 0.958 [0.867, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Kev-4B | in the test itself | 0.992 [0.990, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef | in another test | 1.000 [1.000, 1.000] | zero-width interval, exactly 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef | in the test itself | 0.988 [0.895, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef-flash | in another test | 0.938 [0.800, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Clef-flash | in the test itself | 0.838 [0.789, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Jev | in another test | 0.812 [0.545, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Jev | in the test itself | 1.000 [1.000, 1.000] †7 | zero-width interval, exactly 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Length-only | in another test | 1.000 [1.000, 1.000] | zero-width interval, exactly 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Length-only | in the test itself | 0.975 [0.895, 1.000] †7 | bound at 0 or 1 | 80 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Length + surface features | in another test | 0.812 [0.583, 1.000] | bound at 0 or 1 | 16 (the table's heading) |
| `a/A28/step2.md` | Recall at the budget | Length + surface features | in the test itself | 1.000 [1.000, 1.000] †7 | zero-width interval, exactly 0 or 1 | 80 (the table's heading) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | RLCD Laya-512 | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | CE-only Laya-512 | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Kev-4B (binary head) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Clef-flash (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Clef-flash (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Length-only | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Length-only | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 10× (review all = 1,000 × share) | Length-only | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | RLCD Laya-512 | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | RLCD Laya-512 | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | RLCD Laya-512 | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | CE-only Laya-512 | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | CE-only Laya-512 | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | CE-only Laya-512 | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Kev-4B (binary head) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Kev-4B (binary head) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef (six-way P(flaky)) | 50% (review all 500) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef-flash (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef-flash (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Clef-flash (six-way P(flaky)) | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Jev (six-way P(flaky)) | 50% (review all 500) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Length-only | 3.4% (review all 34) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Length-only | 10% (review all 100) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Length-only | 25% (review all 250) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `a/A6/a6.md` | Saving per 1,000 failures at 50× (review all = 1,000 × share) | Length-only | 50% (review all 500) | +0.0 [+0.0, +0.0] | zero-width interval | 1,000 (the table's unit (per 1,000 failures)) |
| `c2/c2.md` | Not read while the list was extended (primary) (n = 239, 89 projects) | concurrency | Nothing visible [95% CI] | 0.16 [0.00, 0.45] | bound at 0 or 1 | 25 (the row's 'Tests' column) |
| `p2/tables.md` | ReproFlake per-category AUPRC (fold-averaged) and macro-F1 | Kev-4B | NIO | 0.491 [0.113, 1.000] †45 | bound at 0 or 1 | 105 (ReproFlake tests labelled NIO) |
| `p2/tables.md` | ReproFlake per-category AUPRC (fold-averaged) and macro-F1 | Kev-4B | NIO | 0.495 [0.101, 1.000] †45 | bound at 0 or 1 | 105 (ReproFlake tests labelled NIO) |
| `p2/tables.md` | IDoFT (binary subset): 3,693 tests, 3,128 flaky (base rate 0.847) | Kev-4B | Top 1%: flaky per 100 | 100.0 [100.0, 100.0] | zero-width interval | 37 (IDoFT tests reviewed at top 1%) |

## (d) ECE with its bins

68 ECE values: G3 in P2's reliability figure, and A26's. 15 bins; an ECE with a non-empty bin under 10 predictions is marked ⚑. Class-wise ECE counts every class's bins. **30 of 68 marked.**

| Source | Task | Run | Method | ECE kind | ECE | Bins | Min n | Median n | Bins under 10 |
|---|---|---|---|---|---|---|---|---|---|
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 42 | raw | equal-width | 0.031 | 15 | 11 | 18 | 0 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 42 | platt | equal-width | 0.009 ⚑ | 10 | 4 | 24.5 | 4 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 43 | raw | equal-width | 0.036 | 15 | 13 | 21 | 0 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 43 | platt | equal-width | 0.011 ⚑ | 12 | 1 | 11 | 6 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 44 | raw | equal-width | 0.034 ⚑ | 15 | 8 | 25 | 1 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Kev-4B 44 | platt | equal-width | 0.009 ⚑ | 11 | 2 | 15 | 4 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Jev zero-shot | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| G3 (P2 figure reliability.pdf) | FlakeBench detection, P(flaky) | Jev zero-shot | platt | equal-width | 0.013 | 7 | 25 | 69 | 0 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 42 | raw | equal-width | 0.244 ⚑ | 9 | 1 | 20 | 3 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 42 | bcts | equal-width | 0.119 ⚑ | 10 | 7 | 51.5 | 1 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 43 | raw | equal-width | 0.258 ⚑ | 9 | 2 | 8 | 5 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 43 | bcts | equal-width | 0.121 ⚑ | 11 | 2 | 46 | 1 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 44 | raw | equal-width | 0.241 ⚑ | 9 | 2 | 9 | 5 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Kev-4B 44 | bcts | equal-width | 0.093 ⚑ | 11 | 3 | 40 | 1 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Jev zero-shot | raw | equal-width | 0.151 ⚑ | 11 | 1 | 80 | 1 |
| G3 (P2 figure reliability.pdf) | ReproFlake four-way, top-label confidence | Jev zero-shot | bcts | equal-width | 0.083 ⚑ | 11 | 2 | 60 | 1 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 1e-06 | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 1e-06 | raw | equal-mass | 0.198 | 15 | 547 | 547 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 1e-06 | platt | equal-width | 0.012 | 7 | 20 | 40 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 1e-06 | platt | equal-mass | 0.009 | 15 | 547 | 547 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 1e-06 | raw | equal-width | 0.580 ⚑ | 14 | 1 | 140.5 | 1 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 1e-06 | raw | equal-mass | 0.580 | 15 | 246 | 246 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 1e-06 | platt | equal-width | 0.059 ⚑ | 11 | 1 | 99 | 2 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 1e-06 | platt | equal-mass | 0.064 | 15 | 246 | 246 | 0 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 1e-06 | raw | class-wise, equal-width (4 classes) | 0.116 ⚑ | 53 | 1 | 34 | 14 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 1e-06 | bcts | class-wise, equal-width (4 classes) | 0.078 ⚑ | 47 | 1 | 31 | 15 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.001 | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.001 | raw | equal-mass | 0.198 | 15 | 547 | 547 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.001 | platt | equal-width | 0.013 | 6 | 48 | 95.5 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.001 | platt | equal-mass | 0.012 | 15 | 547 | 547 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.001 | raw | equal-width | 0.580 ⚑ | 14 | 1 | 140.5 | 1 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.001 | raw | equal-mass | 0.580 | 15 | 246 | 246 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.001 | platt | equal-width | 0.059 ⚑ | 11 | 1 | 99 | 2 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.001 | platt | equal-mass | 0.064 | 15 | 246 | 246 | 0 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.001 | raw | class-wise, equal-width (4 classes) | 0.117 ⚑ | 53 | 1 | 34 | 14 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.001 | bcts | class-wise, equal-width (4 classes) | 0.076 ⚑ | 50 | 1 | 31 | 16 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass | 0.198 | 15 | 547 | 547 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass, as computed | 0.198 | 15 | 547 | 547 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass, tie blocks whole | 0.198 | 13 | 375 | 543 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-width | 0.013 | 7 | 25 | 69 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass | 0.011 | 15 | 547 | 547 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass, as computed | 0.011 | 15 | 547 | 547 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass, tie blocks whole | 0.011 | 15 | 180 | 542 | 0 |
| A26 (c) | flakebench detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-width | 0.013 | 7 | 25 | 69 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-width | 0.580 ⚑ | 14 | 1 | 140.5 | 1 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass | 0.580 | 15 | 246 | 246 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass, as computed | 0.580 | 15 | 246 | 246 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-mass, tie blocks whole | 0.580 | 15 | 198 | 242 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | raw | equal-width | 0.580 ⚑ | 14 | 1 | 140.5 | 1 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-width | 0.059 ⚑ | 11 | 1 | 99 | 2 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass | 0.064 | 15 | 246 | 246 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass, as computed | 0.064 | 15 | 246 | 246 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-mass, tie blocks whole | 0.065 | 15 | 233 | 246 | 0 |
| A26 (c) | idoft detection, Jev P(flaky) | Jev clip 0.005 | platt | equal-width | 0.059 ⚑ | 11 | 1 | 99 | 2 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.005 | raw | class-wise, equal-width (4 classes) | 0.117 ⚑ | 53 | 1 | 34 | 14 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.005 | bcts | class-wise, equal-width (4 classes) | 0.081 ⚑ | 50 | 1 | 32 | 14 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.01 | raw | equal-width | 0.197 | 15 | 100 | 267 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.01 | raw | equal-mass | 0.198 | 15 | 547 | 547 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.01 | platt | equal-width | 0.012 | 7 | 25 | 114 | 0 |
| A26 (b) | flakebench detection, Jev P(flaky) | Jev clip 0.01 | platt | equal-mass | 0.013 | 15 | 547 | 547 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.01 | raw | equal-width | 0.580 ⚑ | 14 | 1 | 140.5 | 1 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.01 | raw | equal-mass | 0.580 | 15 | 246 | 246 | 0 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.01 | platt | equal-width | 0.059 ⚑ | 11 | 1 | 99 | 2 |
| A26 (b) | idoft detection, Jev P(flaky) | Jev clip 0.01 | platt | equal-mass | 0.064 | 15 | 246 | 246 | 0 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.01 | raw | class-wise, equal-width (4 classes) | 0.118 ⚑ | 53 | 1 | 34 | 13 |
| A26 (b) | ReproFlake four-way, Jev | Jev clip 0.01 | bcts | class-wise, equal-width (4 classes) | 0.082 ⚑ | 49 | 2 | 32 | 16 |
