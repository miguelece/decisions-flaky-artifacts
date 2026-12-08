# C1 pre-registration: does a model add anything beyond the surface features?

**Status:** signed on 2026-11-10, as drafted at `0a8dbc6`. No C1 number had been computed at signing, and the script (`scripts/combined_baseline.py`) did not yet exist.

**Question.** On FlakeBench detection, does a model's score improve a logistic regression on length features plus six hand-built surface features of the test code (how the snippet begins and ends)? The comparison is against the same regression without the score, fitted on the same data.

**Why it exists.** A reader asked, in feedback on a preliminary analysis (2026-11-09), whether weak detection is a problem and what else will be tried. the project chose this one check on 2026-11-09 (decision log, "C1").

## 0. What is already known

C1 was chosen after the detection results were known. It is pre-registered only in the sense that its settings are fixed here, before any C1 number exists. A21's table lists it as a choice made after seeing results.

Already published:
- No model ranks above the surface baseline on fold-averaged AUPRC (A7, A9; A23 E1: not shown to be equivalent either).
- RLCD Laya-512 ranks below it.
- Both Kev-4B heads beat length-only, 3/3.
- The binary head's lead over length-only depends on how 126 tests are labelled (A25).

Nothing is known about a model's score combined with the surface features.

## 1. Data

- **Task:** FlakeBench detection (flaky vs non-flaky). These are the 8,210 scored tests in the four frozen test folds (`load_folds("flakebench")`), 276 of them flaky. Labels are `label_binary` from the FlakeBench loader.
- **Fit data:** each test fold's own validation tests (`folds["validation"][k]`), as every calibrator in the study uses. Training rows can't be used: the fine-tuned models saw their labels, so their scores there are in-sample.

| Fold | Test tests (flaky) | Validation tests (flaky) | Validation projects |
| --- | --- | --- | --- |
| 1 | 2,015 (71) | 1,226 (41) | 14 |
| 2 | 2,038 (69) | 1,205 (35) | 14 |
| 3 | 2,091 (68) | 1,167 (32) | 14 |
| 4 | 2,066 (68) | 1,247 (40) | 13 |

  Validation and test tests never overlap within a fold. These counts were read on 2026-11-10 by an input probe that computes no C1 statistic.
- **Inputs:** every feature and score comes from saved files, CPU only. There is no training and no hosted call.

## 2. Models (one row each; Holm over the six rows)

| Row | Model | Score (raw, before calibration) | Seeds or runs |
| --- | --- | --- | --- |
| 1 (primary) | Kev-4B, binary head | `logits[1] − logits[0]` | 42, 43, 44 |
| 2 | Kev-4B, six-way head | `logsumexp(logits[1:]) − logits[0]`, the log-odds of 1 − P(non-flaky) | 42, 43, 44 |
| 3 | CodeBERT CE | `logits[1] − logits[0]` | 42, 43, 44 |
| 4 | Jev | `logit(clip(1 − P(non-flaky), 0.005, 0.995))` from the six-way answer | E13's run (FlakeBench has one Jev run) |
| 5 | Clef | the same, clip 1e-6 | one answer per test |
| 6 | Clef-flash | the same, clip 1e-6 | one answer per test |

- **Scores and clips:**
  - The fine-tuned scores are the binary log-odds Platt scaling already reads. They come from `predictions_val.jsonl` and `predictions_test.jsonl` in `results/runs/{kev4b,kev4b_sixway,codebert_ce}/fold{k}_seed{s}/`.
  - The hosted scores and clips are exactly N2's Platt input (`scripts/hosted_zeroshot_score.py::detection_logits`, `CLIP`).
  - Jev's clip (0.005) is the one every published Jev number uses. A26 tests other clips. C1 is not rerun at them unless A26 moves a published verdict.

## 3. The two fitted models

Both are fitted separately for each test fold k and each seed. Settings are fixed and not tuned. They are the published surface baseline's (`scripts/length_baselines.py`):
- `StandardScaler`, then `LogisticRegression(penalty="l2", C=1.0, solver="lbfgs", max_iter=5000)`;
- class weights off;
- fitted on fold k's validation tests and applied to fold k's test tests.

- **Comparator (refitted surface baseline):** the 4 length features (`src/features/length.py`) and the 6 surface features, computed on `model_input` exactly as for the published baseline. That is 10 features.
- **Combined model:** the same 10 features plus the model's score from §2, 11 features. The only difference between the two is the added score.
- **Reference, not compared:** the surface baseline as published (fitted on each fold's training tests). It sits beside the table so the reader can see what fitting on validation alone costs.

## 4. Metric, interval and verdict

- **Metric:** fold-averaged AUPRC, the study's ranking measure. Each test fold is ranked by its own fit, so scores never mix across folds. Tied scores form one threshold, which is sklearn's weighted average precision (`scripts/per_category.py::Ranking`), as in every published AUPRC. Difference = combined minus refitted baseline.
- **Resamples:** the published project draws (`project_resamples`, 1,000 resamples, seed 20261013, `project_key` groups, one weight per test).
  - Each resample weights the test tests and the validation tests by the same project draw.
  - It refits both models on fold k's validation tests, each counted as often as its project is drawn (A13's refit rule, `scripts/context_score.py::platt_probs`). The weights pass to the scaler and the regression as `sample_weight`.
  - A resample where any fold's weighted validation set holds one class only is dropped for that row and counted.
- **Interval:**
  - **Fine-tuned rows:** A13's two-level interval of the seed mean. It covers projects, seeds 42–44 drawn with replacement by A13's shared seed draw, and the refits. Each seed's own project-and-refit interval gives k/3.
  - **Hosted rows:** projects and refits. Jev has no run-to-run term on FlakeBench, and the table flags this, as A13 does.
- **Holm:** two-sided bootstrap p-values (A3's `p_two_sided`) from the same draws, Holm-adjusted over the six rows (A3's `holm`), α = 0.05.
- **Meaningful gain** (the study's rule) needs all of these:
  - the 95% interval is above zero;
  - for fine-tuned rows, 3/3 seeds' own intervals are above zero (A13's `new_verdict`);
  - the Holm-adjusted p is below 0.05;
  - the point difference exceeds A14's signed-off FlakeBench AUPRC threshold, 0.03 (`scripts/equivalence.py::SESOI["fb_auprc"]`, read as A3's `above_threshold`).
- **Meaningful loss** is the mirror image: the interval is below zero, plus the same remaining conditions.
- **Level:** anything else. Every level row gets a TOST (A23): **equivalent** when the 90% interval from the same draws lies inside ±0.03, **inconclusive** otherwise.
- **Stability:** every row is rerun at 10,000 resamples with A15's machinery. A row whose verdict is not stable by A15's rule is reported as "not stable" and is not stated as holding. The 1,000-resample interval is the published one, so every C1 interval stays paired with the rest of the study until W decides the final resampling.

## 5. What each outcome means (fixed now)

The headline rests on row 1. Rows 2–6 are reported in the same table and the same Holm family.

| Row 1's verdict | Sentence for the final report (numbers filled in from the run) |
| --- | --- |
| Meaningful gain | "Adding Kev-4B's score to the surface-feature regression raises fold-averaged AUPRC by X [lo, hi] (3/3 seeds): the model carries signal the surface features lack." |
| Level, equivalent | "Adding Kev-4B's score to the surface-feature regression changes fold-averaged AUPRC by X [lo, hi]; gains larger than 0.03 are ruled out, so the model adds no ranking signal beyond the surface features." |
| Level, inconclusive | "Adding Kev-4B's score changes fold-averaged AUPRC by X [lo, hi]: no gain is shown, but the data cannot rule out one of up to Y." |
| Meaningful loss | "Adding Kev-4B's score lowers fold-averaged AUPRC by X [lo, hi]: with a few dozen flaky validation tests per fold, the extra input costs more in fitting than it adds." |

- **If row 1 is level and another row shows a meaningful gain,** the sentence names that model. The headline still doesn't say "models add signal" in general.
- **Every number comes from `results/combined_baseline/`.** Each gets a ledger line.

## 6. Sensitivity (reported, never decides the primary verdict)

- **A25 relabelling:** the 126 FlakeBench tests that IDoFT labels flaky (`scripts/label_noise.py::noise_sets()["idoft_flaky"]`) are counted as flaky, in the validation fits and in the test evaluation alike, with the same models and draws. This gives one extra column per row: difference, interval, k/3, verdict under the same rule.

## 7. Checks the script must pass before reporting anything

The script stops if any of these fails:
1. Each model's raw fold-averaged AUPRC reproduces A9's published value to 1e-9. The surface baseline as published reproduces its published fold-averaged AUPRC to 1e-9.
2. The 10 features, refitted on each fold's training tests with the settings above, reproduce the published surface baseline's predictions to 1e-9.
3. A refit with every validation test counted once equals the point fit exactly. Integer weights equal fitting on duplicated tests.
4. The project draws equal the published ones, and the seed draws equal A13's.

## 8. Tests and outputs

- **Tests:** `tests/test_combined_baseline.py`:
  - the verdict rule on hand-built cells (gain, loss, level/equivalent, level/inconclusive, 2/3 seeds);
  - the weighted refit (check 3);
  - that the combined and refitted models differ only by the score column;
  - the saved report;
  - the confidentiality word scan.

  Mutants are planted from `.scratch/c1/mutate.py`, and the log records k of k caught.
- **Outputs:** `results/combined_baseline/combined_baseline.json` and `combined_baseline.md`, holding one table:
  - columns: model; refitted baseline AUPRC; combined AUPRC; difference [95%]; k/3; Holm p; verdict; TOST 90% interval and result where level; dropped resamples; stable at 10,000; the A25 column;
  - the published surface baseline as a reference row;
  - the one-sentence verdict.

  The work is logged in the working notes as "C1".
- **Resources:** CPU only, saved predictions.
  - About 52 small regression fits per resample: 4 folds × (9 fine-tuned seed columns + 3 hosted + the baseline).
  - Estimated at about 10 to 20 minutes for 1,000 resamples and under 2 hours for 10,000 on 8 single-threaded processes. Peak RAM is well under 4 GB, against the 23 GB budget. That is an estimate; the first run measures it.
  - Nothing runs over 2 hours without approval.

## 9. Limits stated in advance

- Each fit sees 32–41 flaky tests from 13–14 projects. Both models are weaker than a baseline fitted on the training tests, and an 11-feature fit can lose to a 10-feature one by overfitting alone. The published baseline goes beside the table for that reason.
- The score enters linearly, as a log-odds, the scale Platt scaling uses. Another transform, such as the raw probability, could combine differently. It is not tried, because trying several would be a search.
- C1 tests one way to combine the score with the surface features, not every way.

## Sign-off

Signed on 2026-11-10, with no changes. the project's choices on the defaults:
- signed as drafted;
- L2 with C = 1 for both regressions;
- for the hosted rows, an interval over projects and refits.
