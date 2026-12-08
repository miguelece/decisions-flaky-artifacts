# ADR 0002: Calibration protocol — Platt primary on natural folds; Platt + EM for prevalence shift

- Status: accepted (2026-10-03); amended 2026-10-14, see "Amendment" below; amended 2026-10-15 for hosted models, see "Amendment: hosted models" below; amended 2026-10-26 for a class absent from validation and the same day to extend it to FlakeBench six-way; amended 2026-11-01 and 2026-11-02 for the hosted detection score and its calibration, see the last amendment
- Evidence: `results/detection_stage1/flakebench.md`; `results/hosted_zeroshot/zeroshot.json`

## Context

The plan specified temperature scaling (TS) fitted on validation. On the pilot fold, validation was 5.6% flaky and test 2.5%. A single temperature has no bias term, so it cannot absorb a prevalence shift, and TS made every model's ECE worse (CodeBERT 0.018 to 0.030). Flaky tests are rare and their prevalence varies by project, so prevalence shift between fitting data and deployment is the normal case, not an edge case.

## Decision

Primary post-hoc method, following Alexandari et al. (ICML 2020) and Saerens et al. (2002):
1. Platt scaling (binary bias-corrected TS) on the validation logits.
2. Source prior = mean calibrated prediction on validation.
3. EM adaptation of the calibrated test probabilities to the unlabeled test prevalence.

Also reported for every model: raw probabilities, TS (the plan's method), and, for models trained with balanced weights, focal loss or logit adjustment, a closed-form prior correction to the training prevalence.

Headline calibration metrics: flaky-class (classwise) ECE with the signed gap, Brier score and Brier skill score against the prevalence forecast, and NLL. Top-label ECE alone is not reported as a headline number, because a model that predicts "non-flaky" everywhere scores an ECE equal to the prevalence.

## Consequences

- On the pilot, CodeBERT's flaky-class ECE went 0.030 (TS) to 0.006 (Platt+EM), and EM estimated the test prevalence at 0.019 (true 0.025).
- EM can fail when the scores carry no signal (e.g. focal binary CodeBERT estimated a prevalence of 0.000). Report the estimated prevalence next to every Platt+EM result.
- Low ECE from degenerate, near-constant predictors must be read together with Brier skill and AUPRC.
- Implemented in `src/calibration/temperature.py` (`fit_temperature`, `fit_platt`, `em_prior_shift`) and `scripts/pilot_report.py`; tested in `tests/test_metrics_calibration.py`.
- `src/calibration/posthoc.py` implements TS, Platt, bias-corrected TS (K classes; equal to Platt for two), known-prior correction and Saerens EM over any base calibrator, with `fit` on validation only and `apply` refusing any test id seen in the fit; tested in `tests/test_calibration.py`. The pilot's functions stay for the pilot scripts.

## Amendment (2026-10-14)

**Change.** Platt scaling alone is the primary method on the natural folds. Platt + EM is the method for experiments with a real prevalence shift between fitting and test data (the prevalence experiment's resampled prevalences, `src/data/resample.py`) and is reported as secondary elsewhere, always with its estimated prior. For the six-way head, BCTS and BCTS + EM take the same two roles. No guard or threshold on EM is added.

**Why.** The original decision rested on the pilot fold's shift (validation 5.6% flaky, test 2.5%). The fresh folds match each validation set's flaky share to its test fold within ±1 percentage point, so on them EM has almost no shift to correct, while on weak scores it drifts. Pooled over the four FlakeBench folds (one seed; Brier skill with 95% project-clustered intervals, flaky-class ECE):

| Model | Raw | Platt | Platt + EM | EM's estimated test prior per fold (truth 0.033–0.035) |
|---|---|---|---|---|
| CodeBERT CE | −0.006, ECE 0.025 | +0.025 [−0.011, 0.046], ECE 0.006 | −0.287 [−0.620, −0.109], ECE 0.050 | 0.141 / 0.070 / 0.011 / 0.082 |
| Laya-512 CE | −0.017, ECE 0.028 | −0.002 [−0.049, 0.026], ECE 0.010 | −0.354 [−0.723, −0.176], ECE 0.061 | 0.118 / 0.000 / 0.170 / 0.054 |
| Laya-512 RLCD (ADR 0005) | −0.026, ECE 0.031 | +0.011 [−0.030, 0.031], ECE 0.009 | −0.343 [−0.702, −0.159], ECE 0.058 | 0.134 / 0.027 / 0.162 / 0.038 |

**Consequences.**
- `src/pipeline.py` computes bootstrap intervals for Platt and BCTS as well as for raw and the EM variants; `scripts/detection_stage1.py` reports Platt next to raw and Platt + EM. The configs keep fitting every method.
- A Platt verdict still needs Brier skill and resolution, not ECE alone: resolution is under 0.001 for all three models above, so a low ECE here means "close to the prevalence forecast", not "informative".
- Whether EM helps where a shift exists is now a question for the prevalence experiment, answered on the resampled prevalences.

## Amendment: hosted models (2026-10-15)

**Change.** The hosted models (Clef, Clef-flash, Jev; `src/api/systemone.py`) are calibrated by the same per-fold protocol as the trained models: fit on each fold's validation ids only, apply to its test ids, pool the four test folds. Three points differ from the trained heads:

1. **Input.** A hosted model returns probabilities, not logits. The calibrators take their log-probabilities, clipped below at 1e-6 for Clef and Clef-flash and at 0.005 for Jev. Jev rounds to 0.01, so its 0.00 means "below 0.005", and its exact 0.00 and 1.00 would make the log infinite. Raw metrics use the probabilities as returned, unclipped.
2. **Six-way question.** BCTS, not Platt, is the primary calibrator for the six-way question, as for the trained six-way heads (amendment of 2026-10-14). Platt is two-class, so it is not the primary calibrator here.
3. **Temperature scaling on IDoFT.** TS is still fitted and reported, but it is not a usable calibration of the hosted models on IDoFT, and no verdict rests on it.

**Why.** The hosted models' zero-shot pass, every canonical test, folds 1–4:

- On IDoFT (85% flaky), the hosted models' raw P(flaky) is far too low (signed gap −0.58 to −0.67): the error is a bias. TS has no bias term, so the validation NLL fit sends the temperature to 4.1×10⁴–1.6×10⁵ on every fold for every model, and every prediction to 0.5 (Brier skill −0.929, resolution 0, identical for all three). Platt brings Brier skill to about zero (−0.054 to −0.005).
- On FlakeBench, raw P(flaky) is too high (signed gap +0.12 to +0.43; Brier skill −1.1 to −6.9). Platt (binary question) and BCTS (six-way question's P(flaky) = 1 − P(non-flaky)) bring Brier skill to 0.006–0.032, with resolution ≤ 0.0017.

**Consequences.**
- Implemented in `scripts/hosted_zeroshot_score.py` (`CLIP`, `HEADS`) over `src/pipeline.py::calibrate`; tested in `tests/test_hosted_zeroshot.py` (Jev-like zeros stay finite after clipping; fits use validation ids only).
- A Platt slope can be negative when the validation ids rank the other way. Clef's IDoFT fold 2 slope is −0.012, which inverts that fold's ranking (fold AUPRC 0.899 raw, 0.798 Platt). Baseline comparisons therefore use raw AUPRC, and per-fold Platt parameters are kept in `results/hosted_zeroshot/zeroshot.json` (`calibration_params_per_fold`).
- Per-fold maps differ, so the pooled calibrated AUPRC differs from the raw one (Clef FlakeBench binary 0.116 → 0.105), although each fold's AUPRC is unchanged by a positive slope.
- Not decided here (left open on 2026-10-15): whether to drop TS for the hosted models on IDoFT, and whether the six-way question's P(flaky) becomes their detection score.

### Resolution of the open hosted-model points (2026-10-15)

Both points left open above were decided (project decision, 2026-10-15) and applied in `scripts/hosted_score.py`:

- **Reporting.** Hosted probabilities are reported only after Platt (binary question) or BCTS (six-way question). Temperature scaling is dropped for the hosted models on IDoFT. Raw numbers appear only in appendix tables.
- **Detection score.** A model uses the six-way question's P(flaky) if its AUPRC beats the binary answer's with a project-clustered paired-bootstrap interval excluding zero. Result: six-way for Clef-flash (+0.026 [+0.011, +0.051]) and Jev (+0.030 [+0.009, +0.053]) on FlakeBench; binary for Clef (+0.011 [−0.020, +0.041]); binary on IDoFT for all three, where the six-way question was never asked.

## Amendment: a class absent from validation (2026-10-26)

**Change.** On ReproFlake's four-way task, BCTS keeps bias 0 for a class with no validation test: the temperature and the biases of the classes present are fitted, and the absent class's logit is only temperature-scaled. `src/calibration/posthoc.py::BiasCorrectedTS(fix_absent=True)`; `params()` lists the fixed classes. The default stays `False`, so FlakeBench and IDoFT calibrations are unchanged.

**Why.** ReproFlake's frozen fold 1 has no NIO test in validation but tests 100 of NIO's 105 tests, because NIO is 96% one project (`results/reproflake/checks/source.json`). The unbounded NLL fit drives that class's bias towards minus infinity, so BCTS gives NIO a probability near 0 on every fold-1 test. Not chosen: plain TS in any fold missing a class, and the unbounded fit flagged.

**Consequences.**
- Implemented for the ReproFlake scores in `scripts/reproflake_scores.py`. Tested in `tests/test_calibration.py`: without the flag the absent class's bias falls below −5; with it the bias is 0; with every class present both fits agree.
- The per-run `metrics.json` files written by `src/pipeline.py` during the ReproFlake runs used the default (unbounded) BCTS. The scores of `scripts/reproflake_scores.py` supersede them.
- Hosted models on ReproFlake follow the hosted-model amendment above: BCTS on log-probabilities clipped at 1e-6 (Clef, Clef-flash) and 0.005 (Jev).

## Amendment: FlakeBench six-way too (2026-10-26)

**Change.** FlakeBench's six-way BCTS also keeps bias 0 for a class with no validation test (`BiasCorrectedTS(fix_absent=True)`), from the second preliminary analysis on. The amendment above had kept FlakeBench and IDoFT on the default.

**Why.** The same artifact occurs on FlakeBench. Its frozen validation splits hold no test order dependency test in folds 2 and 4, whose test folds hold 38 of that category's 90 tests. The default fit drives its bias to −11 to −16 there, so no model predicts it after BCTS and its BCTS recall is capped at 52/90 (found by the blind recompute of the per-category results). With the fix, Kev-4B's BCTS flaky-only macro-F1 is 0.577 instead of 0.500. The fix is not neutral either: Clef-flash then predicts the category on 52 fold-4 tests, 8 correctly.

**Consequences.**
- Later scripts use it explicitly for FlakeBench six-way: `scripts/per_category.py`, `scripts/usefulness.py` and later. They label the earlier default `bcts_default` and report it beside the new primary for continuity.
- `src/pipeline.py::calibrate` and `BiasCorrectedTS`'s default are unchanged, so the earlier committed artifacts (`results/category_metrics`, the per-run `metrics.json` files) reproduce as they are. Their BCTS category numbers are superseded for reporting.
- Binary detection (Platt) and IDoFT are not affected: two-class calibration has no absent-class bias.

## Amendment: hosted detection score and its calibration (2026-11-01 and 2026-11-02)

**Change.**
- **One detection score (2026-11-01).** All three hosted models' FlakeBench detection score is the six-way question's P(flaky) = 1 − P(non-flaky), Clef included. This replaces the binary score chosen earlier for Clef and matches the first preliminary analysis's 0.127.
- **Its calibration (2026-11-02).** That score is calibrated as a binary score: Platt, fitted per fold on the validation ids' binary labels, on the two-column logits (log P(not flaky), log P(flaky)). This is the same as the fine-tuned binary heads. BCTS (with `fix_absent=True`) stays the calibration for categorization only.
- **IDoFT is unchanged.** Every hosted model there answers the binary question only, and it is calibrated with Platt as before.

**Why.**
- The first preliminary analysis already used the six-way score for Clef (0.127). Every hosted model now uses one question format.
- Under the default BCTS fit, test order dependency, which has no validation test in folds 2 and 4, had its probability driven to about 0 there. That happened to keep the hosted detection score calibrated. Under the `fix_absent` fit its weight stays, and hosted detection after calibration got worse (Jev ECE 0.015 → 0.050; Clef no longer beat length-only on AURC; Clef and Jev lost money at a 75% flaky share at 10×).
- Detection is a two-class decision, so the absent-class question does not arise once the score is calibrated as one. Not chosen: the default BCTS for detection only (two BCTS rules in one report), and fix-absent BCTS for detection (worse calibration from an artifact of the validation splits).

**Consequences.**
- `scripts/hosted_zeroshot_score.py::detection_logits`, `pooled_detection` (Platt). `scripts/decisions.py` (`HOSTED` primary `platt`) and `scripts/prevalence.py` (hosted folds as binary scores; its six-way BCTS uses `fix_absent=True`). Rerun: the decision analysis, the prevalence experiment, the figures (the reliability figure's Jev panel is now Platt, ECE 0.013), the report tables (`scripts/report_package.py`), `scripts/clef_score.py` and `scripts/decision_shares.py`.
- The zero-shot report (`results/hosted_zeroshot/zeroshot.md`) keeps its first fits and carries a superseded banner (`scripts/superseded.py`).
