# Superseded and pooled numbers

`python scripts/superseded.py`. Every output that uses the default FlakeBench BCTS fit (an absent category's bias left free) or ranks on pooled AUPRC. **Regenerated**: rerun with BCTS fitted with `fix_absent=True` for categorization, and the hosted models' detection score (their six-way P(flaky)) calibrated with Platt (project decision, 2026-11-02). **Superseded**: kept as the record, with a banner naming the replacement (figures and per-run files are listed here only). **Labelled**: the default fit is a continuity column, already labelled.

| Output | What | Reason | Status | Replacement | Command |
|---|---|---|---|---|---|
| `results/decisions/decisions.md` | decision analysis (risk-coverage, cost) | hosted six-way BCTS was the default fit; hosted detection is now calibrated with Platt on the six-way P(flaky) (project decision, 2026-11-02) | regenerated | — | `python scripts/decisions.py` |
| `results/prevalence/prevalence.md` | prevalence experiment (the prevalence figure's source) | hosted six-way BCTS was the default fit; now Platt on the six-way P(flaky) (project decision, 2026-11-02) | regenerated | — | `python scripts/prevalence.py` |
| `results/figures/prevalence.png` | prevalence figure | drawn from the prevalence experiment | regenerated | — | `python scripts/figures.py` |
| `results/figures/risk_coverage.png` | risk-coverage figure | drawn from the decision analysis | regenerated | — | `python scripts/figures.py` |
| `results/decision_shares/decision_shares.md` | decision value across failure shares | hosted BCTS from the decision analysis's sources | regenerated | — | `python scripts/decision_shares.py` |
| `results/clef_score/clef_score.md` | Clef score check | reads the decision analysis's Clef BCTS AURC | regenerated | — | `python scripts/clef_score.py` |
| `results/hosted_zeroshot/zeroshot.md` | zero-shot hosted models | six-way BCTS rows use the default fit; models ranked on pooled AUPRC | superseded | results/per_category/per_category.md (categorization, fix-absent BCTS); results/fold_detection/fold_detection.md (detection, fold-averaged); results/decisions/decisions.md (hosted BCTS for decisions) | `python scripts/hosted_zeroshot_score.py` |
| `results/hosted_score/hosted_score.md` | hosted detection score choice | chose Clef's binary score on pooled AUPRC | superseded | results/clef_score/clef_score.md (one six-way score, project decision 2026-11-01) | `python scripts/hosted_score.py` |
| `results/category_metrics/category_metrics.md` | category metrics | BCTS default fit; pooled category AUPRC | superseded | results/per_category/per_category.md (fix-absent BCTS; pooled and fold-averaged AUPRC) | `python scripts/category_metrics.py` |
| `results/laya_sweeps/laya_sweeps.md` | Laya sweeps | six-way rows use the default BCTS fit; pooled AUPRC | superseded | results/per_category/per_category.md; results/fold_detection/fold_detection.md | `python scripts/laya_sweeps.py` |
| `results/kev/kev_tables.md` | Kev-4B tables | six-way rows use the default BCTS fit; pooled AUPRC | superseded | results/per_category/per_category.md; results/fold_detection/fold_detection.md | `python scripts/kev_tables.py` |
| `results/runs/*_sixway*/fold*_seed*/summary.md` | per-run pipeline summaries of six-way runs | BCTS rows use the pipeline's default fit | superseded | results/per_category/per_category.md | `python scripts/run_model.py configs/<model>.yaml` |
| `results/figures/category_auprc.png` | per-category AUPRC figure | pooled per-category AUPRC | superseded | results/report_package/category_auprc_raw.pdf and _bcts.pdf (fold-averaged) | `python scripts/report_package.py` |
| `results/usefulness/usefulness.md` | usefulness in absolute terms | its ★ best-of-family uses pooled AUPRC (the budgets stand) | superseded for ranking | results/fold_detection/fold_detection.md (fold-averaged with paired k/3); results/report_package/tables.md | `python scripts/fold_detection.py` |
| `results/per_category/per_category.md` | per-category results | `bcts_default` column; summary mean AUPRC pooled | labelled | its own `bcts` (fix-absent) and fold-averaged columns; results/statistics/statistics.md (fold-averaged AUPRC) | `python scripts/per_category.py` |

Checks: all entries hold.
