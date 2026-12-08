# Preliminary analysis package

Every file here is written by `python scripts/report_package.py` (CPU, under a minute, 300 MB) from the saved outputs listed below; nothing is retrained and no hosted model is queried. Tables come as Markdown (`tables.md`) and LaTeX (`tex/`, booktabs). Figures are PDF, 3.33 in wide (one ACM sigconf column), with every series told apart by marker or line style so they read in grayscale.

| File | What | Source |
|---|---|---|
| `tex/drops.tex` | Tests removed before training, by reason and label | `results/dedup_drops/drops.json` |
| `tex/categories-flakebench.tex` | FlakeBench per-category AUPRC among flaky tests (fold-averaged) and flaky-only macro-F1 | `results/per_category/per_category.json` |
| `tex/categories-reproflake.tex` | ReproFlake per-category AUPRC (fold-averaged) and macro-F1 | `results/per_category/per_category.json` |
| `tex/usefulness-detection.tex` | Detection: fold-averaged AUPRC and review budgets | `results/usefulness/usefulness.json`; AUPRC computed here |
| `tex/usefulness-idoft-nonflaky.tex` | IDoFT: non-flaky tests among the least suspicious | `results/usefulness/usefulness.json` |
| `tex/usefulness-categorization.tex` | Categorization of flaky tests: top-1 and top-2 accuracy | `results/usefulness/usefulness.json` |
| `tex/context.tex` | Adding context: with context minus test only | `results/context/score_*.json`, `results/jev_repeat/repeat.json` |
| `tex/transfer.tex` | Category transfer between FlakeBench and ReproFlake (mapped classes ID, OD, TD) | `results/category_transfer/transfer.json`; `results/transfer_overlap/transfer_overlap.json` |
| `margins.pdf` | Margin over the floor, FlakeBench flaky-only against ReproFlake ID/OD/TD, raw and BCTS | `results/reproflake_idodtd/reproflake_idodtd.json` (the margins with ReproFlake on ID/OD/TD) |
| `category_auprc_raw.pdf` | Per-category AUPRC against base rate, raw | `results/per_category/per_category.json` |
| `category_auprc_bcts.pdf` | The same, BCTS | `results/per_category/per_category.json` |
| `reliability.pdf` | Reliability, Kev-4B (seed 42) and Jev, raw and calibrated | `results/figures/figures.json` |
| `examples.md` | 8 worked examples | `results/examples/examples.json` |

## Conventions

- Ranking uses fold-averaged AUPRC; budget columns rank the four test folds together.
- BCTS is the fix-absent fit throughout; the earlier default fit is superseded and left out.
- ReproFlake ranks on ID/OD/TD macro-F1, four-way flagged; the category transfer's primary column is raw, BCTS flagged.
- The detection AUPRC column is computed here for every model; on the rows `results/names_in_input/names.json` also has, it matches those values exactly (`tests/test_report_package.py`).


## Shared-text check

- Worked examples: pass (no FlakeBench pair side by side, no cue about formatting, every name replaced, none from the tests whose own name reached the model, all within the line limit).
- Shared prose (code blocks excluded): no avoided word.
