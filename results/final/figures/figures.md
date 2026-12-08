# W step 4: the final figure set

`python scripts/final_figures.py` (project decision, 2026-11-11: G1 from the RQ2 table in three panels; G4a as Brier skill under the rule on a symmetric-log axis; A18's risk-coverage figure in place of G4b). PDF, ACM sigconf widths (G1, G4a and risk-coverage two columns wide), grayscale-safe. Every plotted value is in `figures.json` under the figure's name.

Checks passed: G3's 16 ECE values equal A31's to 1e-9; G4a's robust shares equal A17's for all 30 model-method rows.

## `g1_margins.pdf`

Macro-F1 minus the drawn floor per model, raw (filled) and BCTS (open; fix-absent), pooled over the four test folds; one prediction per test. FlakeBench flaky-only (276 flaky tests, floor 0.181), ReproFlake ID/OD/TD (836 tests, floor 0.315) and four-way (941 tests, floor 0.209). Each point with its 95% two-level interval (projects, seeds and Jev's two runs resampled), as in the RQ2 table: A15's 10,000 resamples for the FlakeBench and four-way margins of the models (they are not stable there where marked †), 1,000 for ID/OD/TD and length-only.

Source: `results/final/w/rq2/rq2.json`.

## `g2_category_auprc_raw.pdf`

Per-category AUPRC among flaky tests (each category against the others), raw, averaged over the four test folds where the category has positives and negatives; one prediction per test; FlakeBench 276 flaky tests, ReproFlake 941 tests. Dashed: the category's base rate (chance AUPRC). Each point with its 95% project-cluster bootstrap interval (1,000 resamples).

Source: `results/per_category/per_category.json`.

## `g2_category_auprc_bcts.pdf`

As the raw figure, after BCTS (fix-absent) fitted on validation tests only: per-category AUPRC among flaky tests averaged over the four test folds, one prediction per test; FlakeBench 276 flaky tests, ReproFlake 941 tests. Dashed: the base rate. Each point with its 95% project-cluster bootstrap interval (1,000 resamples).

Source: `results/per_category/per_category.json`.

## `g3_reliability.pdf`

Reliability diagrams, raw against calibrated, one prediction per test: FlakeBench detection P(flaky) (8,210 tests, four test folds pooled; Platt fitted on validation tests) and ReproFlake four-way top-label confidence (941 tests; BCTS, fix-absent). Kev-4B seed 42; Jev answers once. 15 equal-width bins, a bin under 10 predictions merged into its neighbour for drawing; the legend gives each ECE (15 bins, unmerged) and its smallest bin. No interval is drawn.

Source: `results/figures/figures.json`, `results/table_hygiene/table_hygiene.json`.

## `g4a_prevalence.pdf`

Prevalence (RQ3a). Brier skill against each test fold's own flaky share in the draw, by flaky share: FlakeBench's four test folds resampled to each share, 200 pooled draws of 8,210 tests per share, one prediction per test; per model and method (raw, TS, Platt or BCTS fitted on validation tests, with EM, and the known prior for the balanced runs). Line: mean over seeds of the per-draw mean; band: the lowest 2.5% and highest 97.5% draw percentile over seeds (a 95% draw interval, no project resampling). Filled marker: the band is above zero, robust at that share; robust to prevalence needs every share. Symmetric-log y axis, linear within ±0.1.

Source: `results/metric_definitions/prevalence.json`, `results/metric_definitions/metric_definitions.json`.

## `g4b_risk_coverage.pdf`

Risk against coverage when labelling automatically: FlakeBench (8,210 tests, 276 flaky) and IDoFT (3,693 tests), four test folds pooled, one prediction per test, raw and Platt (fitted per fold on validation tests); mean over seeds, no interval. Risk = share of the automatically labelled tests whose label is wrong (labelled flaky when P(flaky) >= 0.5, most confident max(p, 1 - p) first). Grey: Kev-4B's labels in random order (flat) and with every correct label first (oracle). Dotted: labelling every test with the majority class. Y scales differ.

Source: `results/risk_coverage/risk_coverage.json`.
