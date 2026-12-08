# Mutation score of the analysis library (mutmut 2.5.1)

A mutant is a small deliberate change to the code, such as `>=` turned into `>` or a constant changed. The tests kill it if at least one of them then fails. Score = mutants detected (killed, or timed out) over mutants tested. Each mutant ran only the test files that call the function it changes (`scripts/mutation.py`). The first run is the test suite before any test was added for it; the final run adds the tests written for the first run's survivors. The earlier hand-made mutation checks are kept as tests in `tests/mutants/` (35 mutants, all killed).

Left out of every selection (over a minute each, end-to-end runs on stand-in models): `test_laya_sweeps.py`, `test_codebert_seeds.py`, `test_laya_context_length.py`, `test_pipeline.py`, `test_detection_stage1.py`, `test_kev_metrics.py`, `test_inputs.py`, `test_kev_run.py`.

A survivor is *equivalent* when no input changes the result (beyond the case named), and *unimportant* when the result moves only below a tolerance the code already accepts, or not at all on the data the study uses.

| Module | Mutants | First run: detected | Score | Final: detected | Score | Survivors left | Explained |
|---|---:|---:|---:|---:|---:|---:|---:|
| `src/eval/metrics.py` | 371 | 305 of 371 | 82.2% | 364 of 371 | 98.1% | 7 | 7 |
| `src/eval/bootstrap.py` | 52 | 41 of 52 | 78.8% | 52 of 52 | 100.0% | 0 | 0 |
| `src/calibration/posthoc.py` | 194 | 151 of 194 | 77.8% | 184 of 194 | 94.8% | 10 | 10 |
| `src/calibration/temperature.py` | 89 | 68 of 89 | 76.4% | 75 of 89 | 84.3% | 14 | 14 |
| `src/data/folds.py` | 435 | 196 of 435 | 45.1% | 391 of 435 | 89.9% | 44 | 44 |
| **All five** | 1,141 | 761 of 1,141 | 66.7% | 1,066 of 1,141 | 93.4% | 75 | 75 |

## Survivors of the first run

- `src/eval/metrics.py:19:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -N_BINS = 15
  +N_BINS = 16
  ```

- `src/eval/metrics.py:20:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -EPS = 1e-6                      # NLL clipping; pass a larger `eps` for rounded outputs (Jev's 0.00 / 1.00)
  +EPS = 2e-06                      # NLL clipping; pass a larger `eps` for rounded outputs (Jev's 0.00 / 1.00)
  ```

- `src/eval/metrics.py:21:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -MIN_BIN = 10                    # bins under 10 predictions are flagged on diagrams
  +MIN_BIN = 11                    # project plan Statistics: bins under 10 predictions are flagged on diagrams
  ```

- `src/eval/metrics.py:22:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -ERROR_LEVELS = (0.01, 0.05, 0.10)
  +ERROR_LEVELS = (1.01, 0.05, 0.10)
  ```

- `src/eval/metrics.py:22:1` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -ERROR_LEVELS = (0.01, 0.05, 0.10)
  +ERROR_LEVELS = (0.01, 1.05, 0.10)
  ```

- `src/eval/metrics.py:22:2` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_constants_the_doc_fixes`, `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -ERROR_LEVELS = (0.01, 0.05, 0.10)
  +ERROR_LEVELS = (0.01, 0.05, 1.1)
  ```

- `src/eval/metrics.py:27:0` (bad_survived): killed in the final run (tests added for `bin_ids`: `tests/test_metrics.py::test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused`)

  ```diff
  -def bin_ids(score, n_bins=N_BINS, scheme="width"):
  +def bin_ids(score, n_bins=N_BINS, scheme="XXwidthXX"):
  ```

- `src/eval/metrics.py:32:1` (bad_survived): killed in the final run (tests added for `bin_ids`: `tests/test_metrics.py::test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused`)

  ```diff
  -        return np.minimum((score * n_bins).astype(int), n_bins - 1)
  +        return np.minimum((score * n_bins).astype(int), n_bins + 1)
  ```

- `src/eval/metrics.py:32:2` (bad_survived): killed in the final run (tests added for `bin_ids`: `tests/test_metrics.py::test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused`)

  ```diff
  -        return np.minimum((score * n_bins).astype(int), n_bins - 1)
  +        return np.minimum((score * n_bins).astype(int), n_bins - 2)
  ```

- `src/eval/metrics.py:36:1` (bad_survived): equivalent: `/` for `//`: the integer array truncates the non-negative quotient on assignment, which is floor division

  ```diff
  -        ids[order] = np.arange(len(score)) * n_bins // max(len(score), 1)
  +        ids[order] = np.arange(len(score)) * n_bins / max(len(score), 1)
  ```

- `src/eval/metrics.py:36:2` (bad_survived): equivalent: `max(len, 2)` for `max(len, 1)`: differs only for one prediction, which lands in bin 0 either way

  ```diff
  -        ids[order] = np.arange(len(score)) * n_bins // max(len(score), 1)
  +        ids[order] = np.arange(len(score)) * n_bins // max(len(score), 2)
  ```

- `src/eval/metrics.py:38:0` (bad_survived): killed in the final run (tests added for `bin_ids`: `tests/test_metrics.py::test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused`)

  ```diff
  -    raise ValueError(f"unknown binning scheme {scheme!r}")
  +    raise ValueError(f"XXunknown binning scheme {scheme!r}XX")
  ```

- `src/eval/metrics.py:44:1` (bad_survived): killed in the final run (tests added for `ece`: `tests/test_metrics.py::test_ece_of_no_prediction_is_none_and_of_one_is_its_gap`)

  ```diff
  -    if len(score) == 0:
  +    if len(score) == 1:
  ```

- `src/eval/metrics.py:61:0` (bad_survived): killed in the final run (tests added for `reliability_table`: `tests/test_metrics.py::test_reliability_rows_and_the_small_bin_boundary`)

  ```diff
  -        rows.append({"bin": int(k), "n": int(m.sum()), "mean_score": float(score[m].mean()),
  +        rows.append({"XXbinXX": int(k), "n": int(m.sum()), "mean_score": float(score[m].mean()),
  ```

- `src/eval/metrics.py:61:2` (bad_survived): killed in the final run (tests added for `reliability_table`: `tests/test_metrics.py::test_reliability_rows_and_the_small_bin_boundary`)

  ```diff
  -        rows.append({"bin": int(k), "n": int(m.sum()), "mean_score": float(score[m].mean()),
  +        rows.append({"bin": int(k), "n": int(m.sum()), "XXmean_scoreXX": float(score[m].mean()),
  ```

- `src/eval/metrics.py:62:0` (bad_survived): killed in the final run (tests added for `reliability_table`: `tests/test_metrics.py::test_reliability_rows_and_the_small_bin_boundary`)

  ```diff
  -                     "observed": float(target[m].mean()), "small": bool(m.sum() < MIN_BIN)})
  +                     "XXobservedXX": float(target[m].mean()), "small": bool(m.sum() < MIN_BIN)})
  ```

- `src/eval/metrics.py:62:2` (bad_survived): killed in the final run (tests added for `reliability_table`: `tests/test_metrics.py::test_reliability_rows_and_the_small_bin_boundary`)

  ```diff
  -                     "observed": float(target[m].mean()), "small": bool(m.sum() < MIN_BIN)})
  +                     "observed": float(target[m].mean()), "small": bool(m.sum() <= MIN_BIN)})
  ```

- `src/eval/metrics.py:107:0` (bad_survived): killed in the final run (tests added for `brier_decomposition`: `tests/test_metrics.py::test_brier_decomposition_by_hand_with_three_bins`)

  ```diff
  -        m = b == k
  +        m = b != k
  ```

- `src/eval/metrics.py:109:0` (bad_survived): killed in the final run (tests added for `brier_decomposition`: `tests/test_metrics.py::test_brier_decomposition_by_hand_with_three_bins`)

  ```diff
  -        rel += w * (p[m].mean() - y[m].mean()) ** 2
  +        rel = w * (p[m].mean() - y[m].mean()) ** 2
  ```

- `src/eval/metrics.py:123:2` (bad_survived): killed in the final run (tests added for `macro_f1`: `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    out = {"pooled": float(f1_score(y, pred, labels=labels, average="macro", zero_division=0))}
  +    out = {"pooled": float(f1_score(y, pred, labels=labels, average="macro", zero_division=1))}
  ```

- `src/eval/metrics.py:127:1` (bad_survived): killed in the final run (tests added for `macro_f1`: `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -                                                    average="macro", zero_division=0))
  +                                                    average="macro", zero_division=1))
  ```

- `src/eval/metrics.py:135:2` (bad_survived): killed in the final run (tests added for `nll`: `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
  +    return float(-np.mean(y * np.log(p) - (1 - y) * np.log(1 - p)))
  ```

- `src/eval/metrics.py:135:5` (bad_survived): killed in the final run (tests added for `nll`: `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
  +    return float(-np.mean(y * np.log(p) + (1 - y) / np.log(1 - p)))
  ```

- `src/eval/metrics.py:135:6` (bad_survived): killed in the final run (tests added for `nll`: `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
  +    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(2 - p)))
  ```

- `src/eval/metrics.py:135:7` (bad_survived): killed in the final run (tests added for `nll`: `tests/test_metrics.py::test_nll_by_hand_on_both_classes_and_the_default_clip`)

  ```diff
  -    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
  +    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 + p)))
  ```

- `src/eval/metrics.py:155:0` (bad_survived): equivalent: `<` for `<=` against `max_risk + 1e-12`: differs only when a risk equals that sum exactly

  ```diff
  -    ok = np.nonzero(risk <= max_risk + 1e-12)[0]
  +    ok = np.nonzero(risk < max_risk + 1e-12)[0]
  ```

- `src/eval/metrics.py:155:2` (bad_survived): unimportant: the rounding guard 1e-12 becomes 2e-12; risks are ratios of small integers

  ```diff
  -    ok = np.nonzero(risk <= max_risk + 1e-12)[0]
  +    ok = np.nonzero(risk <= max_risk + 2e-12)[0]
  ```

- `src/eval/metrics.py:164:1` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    p, y = np.clip(np.asarray(p_flaky, float), 0.0, 1.0), np.asarray(y, int)
  +    p, y = np.clip(np.asarray(p_flaky, float), 0.0, 2.0), np.asarray(y, int)
  ```

- `src/eval/metrics.py:165:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    pred = (p >= threshold).astype(int)
  +    pred = (p > threshold).astype(int)
  ```

- `src/eval/metrics.py:172:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "flaky_rate": float(y.mean()),
  +        "XXflaky_rateXX": float(y.mean()),
  ```

- `src/eval/metrics.py:174:2` (bad_survived): equivalent: the flaky F1's `zero_division` applies only with no flaky test and no flaky prediction, which the `flaky.any()` guard excludes

  ```diff
  -        "f1_flaky": float(f1_score(y, pred, pos_label=1, zero_division=0)) if flaky.any() else None,
  +        "f1_flaky": float(f1_score(y, pred, pos_label=1, zero_division=1)) if flaky.any() else None,
  ```

- `src/eval/metrics.py:175:4` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "macro_f1": float(f1_score(y, pred, labels=[0, 1], average="macro", zero_division=0)),
  +        "macro_f1": float(f1_score(y, pred, labels=[0, 1], average="macro", zero_division=1)),
  ```

- `src/eval/metrics.py:177:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "accuracy": float(correct.mean()),
  +        "XXaccuracyXX": float(correct.mean()),
  ```

- `src/eval/metrics.py:180:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "nll": nll(p, y, eps),
  +        "XXnllXX": nll(p, y, eps),
  ```

- `src/eval/metrics.py:182:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "mean_p_on_nonflaky": float(p[~flaky].mean()) if (~flaky).any() else None,
  +        "XXmean_p_on_nonflakyXX": float(p[~flaky].mean()) if (~flaky).any() else None,
  ```

- `src/eval/metrics.py:182:1` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "mean_p_on_nonflaky": float(p[~flaky].mean()) if (~flaky).any() else None,
  +        "mean_p_on_nonflaky": float(p[flaky].mean()) if (~flaky).any() else None,
  ```

- `src/eval/metrics.py:182:2` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "mean_p_on_nonflaky": float(p[~flaky].mean()) if (~flaky).any() else None,
  +        "mean_p_on_nonflaky": float(p[~flaky].mean()) if (flaky).any() else None,
  ```

- `src/eval/metrics.py:185:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        "aurc": aurc(conf, correct),
  +        "XXaurcXX": aurc(conf, correct),
  ```

- `src/eval/metrics.py:186:1` (bad_survived): equivalent: `int(101 * e)` gives the same key names (1, 5, 10) for the error levels 0.01, 0.05 and 0.10

  ```diff
  -        **{f"coverage_at_{int(100 * e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  +        **{f"coverage_at_{int(101 * e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  ```

- `src/eval/metrics.py:186:2` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        **{f"coverage_at_{int(100 * e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  +        **{f"coverage_at_{int(100 / e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  ```

- `src/eval/metrics.py:186:3` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        **{f"coverage_at_{int(100 * e)}pct_error": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  +        **{f"XXcoverage_at_{int(100 * e)}pct_errorXX": coverage_at_risk(conf, correct, e) for e in ERROR_LEVELS},
  ```

- `src/eval/metrics.py:189:1` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        sfx = "" if scheme == "width" else "_mass"
  +        sfx = "" if scheme != "width" else "_mass"
  ```

- `src/eval/metrics.py:195:0` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    out["small_bins_flaky_class"] = sum(r["small"] for r in reliability_table(p, y, n_bins))
  +    out["XXsmall_bins_flaky_classXX"] = sum(r["small"] for r in reliability_table(p, y, n_bins))
  ```

- `src/eval/metrics.py:195:2` (bad_survived): killed in the final run (tests added for `binary_metrics`: `tests/test_metrics.py::test_binary_metrics_threshold_clip_and_nonflaky_mean`, `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    out["small_bins_flaky_class"] = sum(r["small"] for r in reliability_table(p, y, n_bins))
  +    out["small_bins_flaky_class"] = None
  ```

- `src/eval/metrics.py:199:0` (bad_survived): equivalent: the default of `report`'s `nonflaky` argument: `report` never reads it

  ```diff
  -def report(p_flaky, y, category=None, nonflaky="non-flaky", **kw):
  +def report(p_flaky, y, category=None, nonflaky="XXnon-flakyXX", **kw):
  ```

- `src/eval/metrics.py:208:0` (bad_survived): killed in the final run (tests added for `report`: `tests/test_metrics.py::test_binary_metrics_keys_and_width_and_mass_values`)

  ```diff
  -    out = {"overall": binary_metrics(p, y, **kw), "flaky_only": binary_metrics(p[y == 1], y[y == 1], **kw)}
  +    out = {"XXoverallXX": binary_metrics(p, y, **kw), "flaky_only": binary_metrics(p[y == 1], y[y == 1], **kw)}
  ```

- `src/eval/metrics.py:227:2` (bad_survived): killed in the final run (tests added for `per_category_auprc`: `tests/test_metrics.py::test_per_category_auprc_is_none_for_a_category_with_no_test_or_every_test`)

  ```diff
  -        out[c] = {"auprc": float(average_precision_score(pos, probs[:, i])) if 0 < pos.sum() < len(pos) else None,
  +        out[c] = {"auprc": float(average_precision_score(pos, probs[:, i])) if 0 <= pos.sum() < len(pos) else None,
  ```

- `src/eval/metrics.py:227:3` (bad_survived): killed in the final run (tests added for `per_category_auprc`: `tests/test_metrics.py::test_per_category_auprc_is_none_for_a_category_with_no_test_or_every_test`)

  ```diff
  -        out[c] = {"auprc": float(average_precision_score(pos, probs[:, i])) if 0 < pos.sum() < len(pos) else None,
  +        out[c] = {"auprc": float(average_precision_score(pos, probs[:, i])) if 0 < pos.sum() <= len(pos) else None,
  ```

- `src/eval/metrics.py:245:1` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -def category_prior_baselines(y, train_y, labels, nonflaky="non-flaky", folds=None, n_draws=1000, seed=20261015):
  +def category_prior_baselines(y, train_y, labels, nonflaky="non-flaky", folds=None, n_draws=1001, seed=20261015):
  ```

- `src/eval/metrics.py:245:2` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -def category_prior_baselines(y, train_y, labels, nonflaky="non-flaky", folds=None, n_draws=1000, seed=20261015):
  +def category_prior_baselines(y, train_y, labels, nonflaky="non-flaky", folds=None, n_draws=1000, seed=20261016):
  ```

- `src/eval/metrics.py:257:0` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -    k = list(range(len(cats)))
  +    k = None
  ```

- `src/eval/metrics.py:266:0` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -    per_fold = {f.item() if hasattr(f, "item") else f: {
  +    per_fold = {f.item() if hasattr(f, "XXitemXX") else f: {
  ```

- `src/eval/metrics.py:269:2` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -    out = {"majority": majority, "prior_shares": float(np.mean(draws)), "prior_shares_sd": float(np.std(draws, ddof=1))}
  +    out = {"majority": majority, "prior_shares": float(np.mean(draws)), "XXprior_shares_sdXX": float(np.std(draws, ddof=1))}
  ```

- `src/eval/metrics.py:269:3` (bad_survived): killed in the final run (tests added for `category_prior_baselines`: `tests/test_metrics.py::test_category_prior_baselines_defaults_labels_and_plain_fold_keys`)

  ```diff
  -    out = {"majority": majority, "prior_shares": float(np.mean(draws)), "prior_shares_sd": float(np.std(draws, ddof=1))}
  +    out = {"majority": majority, "prior_shares": float(np.mean(draws)), "prior_shares_sd": float(np.std(draws, ddof=2))}
  ```

- `src/eval/metrics.py:282:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -    per_cat = f1_score(yi, pred, labels=range(len(labels)), average=None, zero_division=0)
  +    per_cat = f1_score(yi, pred, labels=range(len(labels)), average=None, zero_division=1)
  ```

- `src/eval/metrics.py:287:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -           "signed_gap_top_label": float(conf.mean() - correct.mean())}
  +           "XXsigned_gap_top_labelXX": float(conf.mean() - correct.mean())}
  ```

- `src/eval/metrics.py:287:1` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -           "signed_gap_top_label": float(conf.mean() - correct.mean())}
  +           "signed_gap_top_label": float(conf.mean() + correct.mean())}
  ```

- `src/eval/metrics.py:289:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        sfx = "" if scheme == "width" else "_mass"
  +        sfx = "XXXX" if scheme == "width" else "_mass"
  ```

- `src/eval/metrics.py:289:1` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        sfx = "" if scheme == "width" else "_mass"
  +        sfx = "" if scheme != "width" else "_mass"
  ```

- `src/eval/metrics.py:289:2` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        sfx = "" if scheme == "width" else "_mass"
  +        sfx = "" if scheme == "XXwidthXX" else "_mass"
  ```

- `src/eval/metrics.py:289:3` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        sfx = "" if scheme == "width" else "_mass"
  +        sfx = "" if scheme == "width" else "XX_massXX"
  ```

- `src/eval/metrics.py:290:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        out["ece_top_label" + sfx] = ece(conf, correct, n_bins, scheme)
  +        out["XXece_top_labelXX" + sfx] = ece(conf, correct, n_bins, scheme)
  ```

- `src/eval/metrics.py:290:2` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        out["ece_top_label" + sfx] = ece(conf, correct, n_bins, scheme)
  +        out["ece_top_label" + sfx] = None
  ```

- `src/eval/metrics.py:291:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        out["ece_classwise" + sfx] = classwise_ece(probs, yi, n_bins, scheme)
  +        out["XXece_classwiseXX" + sfx] = classwise_ece(probs, yi, n_bins, scheme)
  ```

- `src/eval/metrics.py:291:2` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        out["ece_classwise" + sfx] = classwise_ece(probs, yi, n_bins, scheme)
  +        out["ece_classwise" + sfx] = None
  ```

- `src/eval/metrics.py:294:0` (bad_survived): killed in the final run (tests added for `multiclass_metrics`: `tests/test_metrics.py::test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests`, `tests/test_metrics.py::test_a_label_neither_seen_nor_predicted_scores_zero`)

  ```diff
  -        if any(v != nonflaky for v in y):
  +        if any(v == nonflaky for v in y):
  ```

- `src/eval/bootstrap.py:13:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_defaults_are_the_docs_1000_resamples_and_the_project_seed`)

  ```diff
  -N_RESAMPLES = 1000
  +N_RESAMPLES = 1001
  ```

- `src/eval/bootstrap.py:14:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_defaults_are_the_docs_1000_resamples_and_the_project_seed`)

  ```diff
  -SEED = 20261013
  +SEED = 20261014
  ```

- `src/eval/bootstrap.py:14:1` (bad_survived): killed in the final run (tests added for module level: `tests/test_metrics.py::test_defaults_are_the_docs_1000_resamples_and_the_project_seed`)

  ```diff
  -SEED = 20261013
  +SEED = None
  ```

- `src/eval/bootstrap.py:21:2` (bad_survived): killed in the final run (tests added for `project_resamples`: `tests/test_metrics.py::test_every_resample_draws_as_many_whole_projects_as_there_are`)

  ```diff
  -    members = [np.nonzero(inv == g)[0] for g in range(inv.max() + 1)]
  +    members = [np.nonzero(inv == g)[0] for g in range(inv.max() - 1)]
  ```

- `src/eval/bootstrap.py:21:3` (bad_survived): killed in the final run (tests added for `project_resamples`: `tests/test_metrics.py::test_every_resample_draws_as_many_whole_projects_as_there_are`)

  ```diff
  -    members = [np.nonzero(inv == g)[0] for g in range(inv.max() + 1)]
  +    members = [np.nonzero(inv == g)[0] for g in range(inv.max() + 2)]
  ```

- `src/eval/bootstrap.py:34:0` (bad_survived): killed in the final run (tests added for `_summary`: `tests/test_metrics.py::test_summary_is_the_central_interval_with_the_drop_count`)

  ```diff
  -    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  +    lo, hi = (np.quantile(kept, [alpha * 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  ```

- `src/eval/bootstrap.py:34:1` (bad_survived): killed in the final run (tests added for `_summary`: `tests/test_metrics.py::test_summary_is_the_central_interval_with_the_drop_count`)

  ```diff
  -    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  +    lo, hi = (np.quantile(kept, [alpha / 3, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  ```

- `src/eval/bootstrap.py:34:4` (bad_survived): killed in the final run (tests added for `_summary`: `tests/test_metrics.py::test_summary_is_the_central_interval_with_the_drop_count`)

  ```diff
  -    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  +    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha * 2]) if len(kept) else (np.nan, np.nan))
  ```

- `src/eval/bootstrap.py:34:5` (bad_survived): killed in the final run (tests added for `_summary`: `tests/test_metrics.py::test_summary_is_the_central_interval_with_the_drop_count`)

  ```diff
  -    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 2]) if len(kept) else (np.nan, np.nan))
  +    lo, hi = (np.quantile(kept, [alpha / 2, 1 - alpha / 3]) if len(kept) else (np.nan, np.nan))
  ```

- `src/eval/bootstrap.py:35:3` (bad_survived): killed in the final run (tests added for `_summary`: `tests/test_metrics.py::test_summary_is_the_central_interval_with_the_drop_count`)

  ```diff
  -    return {"point": point, "lo": float(lo), "hi": float(hi), "n_resamples": int(len(values)),
  +    return {"point": point, "lo": float(lo), "hi": float(hi), "XXn_resamplesXX": int(len(values)),
  ```

- `src/eval/bootstrap.py:47:0` (bad_survived): killed in the final run (tests added for `paired_bootstrap`: `tests/test_metrics.py::test_paired_bootstrap_default_is_a_95_percent_interval`)

  ```diff
  -def paired_bootstrap(statistic_a, statistic_b, groups, n_resamples=N_RESAMPLES, seed=SEED, alpha=0.05):
  +def paired_bootstrap(statistic_a, statistic_b, groups, n_resamples=N_RESAMPLES, seed=SEED, alpha=1.05):
  ```

- `src/calibration/posthoc.py:21:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_calibration.py::test_params_name_every_fitted_value`, `tests/test_calibration.py::test_make_names`)

  ```diff
  -EM_TOL = 1e-8
  +EM_TOL = 2e-08
  ```

- `src/calibration/posthoc.py:22:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_calibration.py::test_params_name_every_fitted_value`, `tests/test_calibration.py::test_make_names`)

  ```diff
  -EM_MAX_ITER = 1000
  +EM_MAX_ITER = 1001
  ```

- `src/calibration/posthoc.py:29:0` (bad_survived): killed in the final run (tests added for `check_disjoint`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -        raise ValueError(f"calibration fit and apply sets share {len(shared)} test ids, e.g. {sorted(shared)[:3]}")
  +        raise ValueError(f"calibration fit and apply sets share {len(shared)} test ids, e.g. {sorted(shared)[:4]}")
  ```

- `src/calibration/posthoc.py:29:1` (bad_survived): killed in the final run (tests added for `check_disjoint`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -        raise ValueError(f"calibration fit and apply sets share {len(shared)} test ids, e.g. {sorted(shared)[:3]}")
  +        raise ValueError(f"XXcalibration fit and apply sets share {len(shared)} test ids, e.g. {sorted(shared)[:3]}XX")
  ```

- `src/calibration/posthoc.py:34:5` (bad_survived): killed in the final run (tests added for `_logits`: `tests/test_calibration.py::test_logits_must_be_two_dimensional_with_two_columns`)

  ```diff
  -    if z.ndim != 2 or z.shape[1] < 2:
  +    if z.ndim != 2 and z.shape[1] < 2:
  ```

- `src/calibration/posthoc.py:35:0` (bad_survived): killed in the final run (tests added for `_logits`: `tests/test_calibration.py::test_logits_must_be_two_dimensional_with_two_columns`)

  ```diff
  -        raise ValueError(f"logits must be (n, K >= 2), got shape {z.shape}")
  +        raise ValueError(f"XXlogits must be (n, K >= 2), got shape {z.shape}XX")
  ```

- `src/calibration/posthoc.py:47:0` (bad_survived): killed in the final run (tests added for `_nll_fit`: `tests/test_calibration.py::test_a_fit_warns_only_when_the_optimizer_fails`)

  ```diff
  -    if not res.success:
  +    if  res.success:
  ```

- `src/calibration/posthoc.py:48:0` (bad_survived): killed in the final run (tests added for `_nll_fit`: `tests/test_calibration.py::test_a_fit_warns_only_when_the_optimizer_fails`)

  ```diff
  -        warnings.warn(f"calibration fit did not converge: {res.message}")
  +        warnings.warn(f"XXcalibration fit did not converge: {res.message}XX")
  ```

- `src/calibration/posthoc.py:55:0` (bad_survived): equivalent: the base class's `name`: every calibrator sets its own and the base class is never used directly

  ```diff
  -    name = "base"
  +    name = "XXbaseXX"
  ```

- `src/calibration/posthoc.py:55:1` (bad_survived): equivalent: the base class's `name`: every calibrator sets its own and the base class is never used directly

  ```diff
  -    name = "base"
  +    name = None
  ```

- `src/calibration/posthoc.py:64:0` (bad_survived): killed in the final run (tests added for `Calibrator.fit`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -            raise ValueError("logits, y and ids differ in length")
  +            raise ValueError("XXlogits, y and ids differ in lengthXX")
  ```

- `src/calibration/posthoc.py:66:0` (bad_survived): killed in the final run (tests added for `Calibrator.fit`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -            raise ValueError("duplicate test ids in the fit set")
  +            raise ValueError("XXduplicate test ids in the fit setXX")
  ```

- `src/calibration/posthoc.py:73:0` (bad_survived): killed in the final run (tests added for `Calibrator.apply`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -            raise RuntimeError(f"{self.name}: apply before fit")
  +            raise RuntimeError(f"XX{self.name}: apply before fitXX")
  ```

- `src/calibration/posthoc.py:77:0` (bad_survived): killed in the final run (tests added for `Calibrator.apply`: `tests/test_calibration.py::test_apply_before_fit_and_mismatched_lengths_raise`)

  ```diff
  -            raise ValueError("logits and ids differ in length")
  +            raise ValueError("XXlogits and ids differ in lengthXX")
  ```

- `src/calibration/posthoc.py:106:3` (bad_survived): unimportant: moves the optimizer's starting point; L-BFGS-B reaches the same optimum

  ```diff
  -        (log_t,) = _nll_fit(lambda p, z: z / np.exp(p[0]), z, y, [0.0])
  +        (log_t,) = _nll_fit(lambda p, z: z / np.exp(p[0]), z, y, [1.0])
  ```

- `src/calibration/posthoc.py:113:0` (bad_survived): killed in the final run (tests added for `TemperatureScaling.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        return {"temperature": self.temperature}
  +        return {"XXtemperatureXX": self.temperature}
  ```

- `src/calibration/posthoc.py:131:1` (bad_survived): killed in the final run (tests added for `BiasCorrectedTS._fit`: `tests/test_calibration.py::test_bcts_fix_absent_frees_a_class_seen_once_and_fixes_class_one`)

  ```diff
  -        present = np.bincount(y, minlength=k) > 0
  +        present = np.bincount(y, minlength=k) > 1
  ```

- `src/calibration/posthoc.py:145:0` (bad_survived): killed in the final run (tests added for `BiasCorrectedTS._fit`: `tests/test_calibration.py::test_bcts_fix_absent_frees_a_class_seen_once_and_fixes_class_one`)

  ```diff
  -        self.fixed_classes = [j for j in range(1, k) if j not in free]
  +        self.fixed_classes = [j for j in range(2, k) if j not in free]
  ```

- `src/calibration/posthoc.py:149:0` (bad_survived): killed in the final run (tests added for `BiasCorrectedTS._apply`: `tests/test_calibration.py::test_class_count_and_platt_are_checked`)

  ```diff
  -            raise ValueError("class count differs between fit and apply")
  +            raise ValueError("XXclass count differs between fit and applyXX")
  ```

- `src/calibration/posthoc.py:153:0` (bad_survived): killed in the final run (tests added for `BiasCorrectedTS.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        out = {"temperature": self.temperature, "bias": self.bias.tolist()}
  +        out = {"XXtemperatureXX": self.temperature, "bias": self.bias.tolist()}
  ```

- `src/calibration/posthoc.py:166:0` (bad_survived): killed in the final run (tests added for `PlattScaling._fit`: `tests/test_calibration.py::test_class_count_and_platt_are_checked`)

  ```diff
  -            raise ValueError("Platt scaling is binary; use BiasCorrectedTS for K > 2")
  +            raise ValueError("XXPlatt scaling is binary; use BiasCorrectedTS for K > 2XX")
  ```

- `src/calibration/posthoc.py:167:0` (bad_survived): unimportant: moves the optimizer's starting point; L-BFGS-B reaches the same optimum

  ```diff
  -        self.a, self.b = (float(v) for v in _nll_fit(self._transform, z, y, [1.0, 0.0]))
  +        self.a, self.b = (float(v) for v in _nll_fit(self._transform, z, y, [2.0, 0.0]))
  ```

- `src/calibration/posthoc.py:167:1` (bad_survived): unimportant: moves the optimizer's starting point; L-BFGS-B reaches the same optimum

  ```diff
  -        self.a, self.b = (float(v) for v in _nll_fit(self._transform, z, y, [1.0, 0.0]))
  +        self.a, self.b = (float(v) for v in _nll_fit(self._transform, z, y, [1.0, 1.0]))
  ```

- `src/calibration/posthoc.py:178:0` (bad_survived): killed in the final run (tests added for `PlattScaling.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        return {"a": self.a, "b": self.b}
  +        return {"XXaXX": self.a, "b": self.b}
  ```

- `src/calibration/posthoc.py:178:1` (bad_survived): killed in the final run (tests added for `PlattScaling.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        return {"a": self.a, "b": self.b}
  +        return {"a": self.a, "XXbXX": self.b}
  ```

- `src/calibration/posthoc.py:196:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_calibration.py::test_params_name_every_fitted_value`, `tests/test_calibration.py::test_make_names`)

  ```diff
  -    name = "known_prior"
  +    name = "XXknown_priorXX"
  ```

- `src/calibration/posthoc.py:196:1` (bad_survived): killed in the final run (tests added for module level: `tests/test_calibration.py::test_params_name_every_fitted_value`, `tests/test_calibration.py::test_make_names`)

  ```diff
  -    name = "known_prior"
  +    name = None
  ```

- `src/calibration/posthoc.py:211:0` (bad_survived): killed in the final run (tests added for `KnownPrior.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        return {"base": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
  +        return {"XXbaseXX": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
  ```

- `src/calibration/posthoc.py:212:0` (bad_survived): killed in the final run (tests added for `KnownPrior.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -                "target_prior": self.target_prior.tolist()}
  +                "XXtarget_priorXX": self.target_prior.tolist()}
  ```

- `src/calibration/posthoc.py:222:0` (bad_survived): unimportant: moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities farther than that from 0 and 1

  ```diff
  -    p = np.clip(np.asarray(probs, float), 1e-12, None)
  +    p = np.clip(np.asarray(probs, float), 2e-12, None)
  ```

- `src/calibration/posthoc.py:223:0` (bad_survived): equivalent: multiplies instead of divides by the row sums before EM; `reweight` renormalizes every row, so a row's scale never matters

  ```diff
  -    p = p / p.sum(axis=1, keepdims=True)
  +    p = p * p.sum(axis=1, keepdims=True)
  ```

- `src/calibration/posthoc.py:225:1` (bad_survived): equivalent: `it` starts at 1: read only if the loop never runs (max_iter < 1), where both versions fail on the unset `step`

  ```diff
  -    prior, converged, it = source.copy(), False, 0
  +    prior, converged, it = source.copy(), False, 1
  ```

- `src/calibration/posthoc.py:226:0` (bad_survived): killed in the final run (tests added for `saerens_em`: `tests/test_calibration.py::test_em_stops_at_the_first_step_under_tolerance`, `tests/test_calibration.py::test_em_reports_non_convergence`)

  ```diff
  -    for it in range(1, max_iter + 1):
  +    for it in range(2, max_iter + 1):
  ```

- `src/calibration/posthoc.py:230:0` (bad_survived): equivalent: `<=` for `<` on a floating-point step: differs only when the step equals the tolerance

  ```diff
  -        if step < tol:
  +        if step <= tol:
  ```

- `src/calibration/posthoc.py:232:0` (bad_survived): killed in the final run (tests added for `saerens_em`: `tests/test_calibration.py::test_em_stops_at_the_first_step_under_tolerance`, `tests/test_calibration.py::test_em_reports_non_convergence`)

  ```diff
  -            break
  +            continue
  ```

- `src/calibration/posthoc.py:234:0` (bad_survived): killed in the final run (tests added for `saerens_em`: `tests/test_calibration.py::test_em_stops_at_the_first_step_under_tolerance`, `tests/test_calibration.py::test_em_reports_non_convergence`)

  ```diff
  -        warnings.warn(f"Saerens EM did not converge in {max_iter} iterations (last step {step:.2e})")
  +        warnings.warn(f"XXSaerens EM did not converge in {max_iter} iterations (last step {step:.2e})XX")
  ```

- `src/calibration/posthoc.py:254:0` (bad_survived): unimportant: `diagnostics` before the first `apply` is "" instead of None: both are falsy and nothing reads it before `apply`

  ```diff
  -        self.diagnostics = None
  +        self.diagnostics = ""
  ```

- `src/calibration/posthoc.py:265:0` (bad_survived): killed in the final run (tests added for `EMPriorAdaptation.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -        return {"base": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
  +        return {"XXbaseXX": self.base.name, **self.base.params(), "source_prior": self.source_prior.tolist(),
  ```

- `src/calibration/posthoc.py:266:0` (bad_survived): killed in the final run (tests added for `EMPriorAdaptation.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -                "tol": self.tol, "max_iter": self.max_iter}
  +                "XXtolXX": self.tol, "max_iter": self.max_iter}
  ```

- `src/calibration/posthoc.py:266:1` (bad_survived): killed in the final run (tests added for `EMPriorAdaptation.params`: `tests/test_calibration.py::test_params_name_every_fitted_value`)

  ```diff
  -                "tol": self.tol, "max_iter": self.max_iter}
  +                "tol": self.tol, "XXmax_iterXX": self.max_iter}
  ```

- `src/calibration/posthoc.py:274:4` (bad_survived): killed in the final run (tests added for `make`: `tests/test_calibration.py::test_make_names`)

  ```diff
  -    if method.endswith("_em") and method[:-3] in simple:
  +    if method.endswith("_em") or method[:-3] in simple:
  ```

- `src/calibration/posthoc.py:276:1` (bad_survived): killed in the final run (tests added for `make`: `tests/test_calibration.py::test_make_names`)

  ```diff
  -    if method == "known_prior":
  +    if method == "XXknown_priorXX":
  ```

- `src/calibration/posthoc.py:278:0` (bad_survived): killed in the final run (tests added for `make`: `tests/test_calibration.py::test_make_names`)

  ```diff
  -    raise ValueError(f"unknown calibration method {method!r}")
  -
  +    raise ValueError(f"XXunknown calibration method {method!r}XX")
  +
  ```

- `src/calibration/temperature.py:6:0` (bad_survived): killed in the final run (tests added for `fit_temperature`: `tests/test_metrics_calibration.py::test_fit_temperature_recovers_a_temperature_below_one_and_clips_at_twenty`)

  ```diff
  -def fit_temperature(logits, y, t_min=0.05, t_max=20.0):
  +def fit_temperature(logits, y, t_min=1.05, t_max=20.0):
  ```

- `src/calibration/temperature.py:6:1` (bad_survived): killed in the final run (tests added for `fit_temperature`: `tests/test_metrics_calibration.py::test_fit_temperature_recovers_a_temperature_below_one_and_clips_at_twenty`)

  ```diff
  -def fit_temperature(logits, y, t_min=0.05, t_max=20.0):
  +def fit_temperature(logits, y, t_min=0.05, t_max=21.0):
  ```

- `src/calibration/temperature.py:11:0` (bad_survived): unimportant: L-BFGS step size 0.1 becomes 1.1; the strong-Wolfe line search reaches the same optimum

  ```diff
  -    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200, line_search_fn="strong_wolfe")
  +    opt = torch.optim.LBFGS([log_t], lr=1.1, max_iter=200, line_search_fn="strong_wolfe")
  ```

- `src/calibration/temperature.py:11:1` (bad_survived): unimportant: L-BFGS iteration cap 200 becomes 201; the fit converges first

  ```diff
  -    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200, line_search_fn="strong_wolfe")
  +    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=201, line_search_fn="strong_wolfe")
  ```

- `src/calibration/temperature.py:24:0` (bad_survived): killed in the final run (tests added for `p_flaky`: `tests/test_metrics_calibration.py::test_p_flaky_divides_by_the_temperature_and_survives_large_logits`)

  ```diff
  -    z = np.asarray(logits, float) / temperature
  +    z = np.asarray(logits, float) * temperature
  ```

- `src/calibration/temperature.py:25:0` (bad_survived): killed in the final run (tests added for `p_flaky`: `tests/test_metrics_calibration.py::test_p_flaky_divides_by_the_temperature_and_survives_large_logits`)

  ```diff
  -    z = z - z.max(axis=1, keepdims=True)
  +    z = z + z.max(axis=1, keepdims=True)
  ```

- `src/calibration/temperature.py:34:1` (bad_survived): killed in the final run (tests added for `fit_platt`: `tests/test_metrics_calibration.py::test_platt_uses_the_logit_difference_and_the_bias_sign`)

  ```diff
  -    d = (np.asarray(logits)[:, 1] - np.asarray(logits)[:, 0]).reshape(-1, 1)
  +    d = (np.asarray(logits)[:, 1] + np.asarray(logits)[:, 0]).reshape(-1, 1)
  ```

- `src/calibration/temperature.py:34:4` (bad_survived): equivalent: `reshape(-2, 1)`: NumPy reads a negative size as "infer", like -1

  ```diff
  -    d = (np.asarray(logits)[:, 1] - np.asarray(logits)[:, 0]).reshape(-1, 1)
  +    d = (np.asarray(logits)[:, 1] - np.asarray(logits)[:, 0]).reshape(-2, 1)
  ```

- `src/calibration/temperature.py:35:0` (bad_survived): unimportant: C 1e6 becomes 2e6; both leave the logistic fit effectively unregularized

  ```diff
  -    lr = LogisticRegression(C=1e6, max_iter=1000).fit(d, np.asarray(y))
  +    lr = LogisticRegression(C=2000000.0, max_iter=1000).fit(d, np.asarray(y))
  ```

- `src/calibration/temperature.py:35:1` (bad_survived): unimportant: iteration cap 1000 becomes 1001; the solver converges first

  ```diff
  -    lr = LogisticRegression(C=1e6, max_iter=1000).fit(d, np.asarray(y))
  +    lr = LogisticRegression(C=1e6, max_iter=1001).fit(d, np.asarray(y))
  ```

- `src/calibration/temperature.py:40:1` (bad_survived): killed in the final run (tests added for `platt_p`: `tests/test_metrics_calibration.py::test_platt_uses_the_logit_difference_and_the_bias_sign`)

  ```diff
  -    d = np.asarray(logits, float)[:, 1] - np.asarray(logits, float)[:, 0]
  +    d = np.asarray(logits, float)[:, 1] + np.asarray(logits, float)[:, 0]
  ```

- `src/calibration/temperature.py:41:6` (bad_survived): killed in the final run (tests added for `platt_p`: `tests/test_metrics_calibration.py::test_platt_uses_the_logit_difference_and_the_bias_sign`)

  ```diff
  -    return 1.0 / (1.0 + np.exp(-(a * d + b)))
  +    return 1.0 / (1.0 + np.exp(-(a * d - b)))
  ```

- `src/calibration/temperature.py:44:0` (bad_survived): unimportant: EM iteration cap 200 becomes 201; EM stops at its tolerance first

  ```diff
  -def em_prior_shift(p, source_prior, iters=200, tol=1e-8):
  +def em_prior_shift(p, source_prior, iters=201, tol=1e-8):
  ```

- `src/calibration/temperature.py:44:1` (bad_survived): unimportant: EM tolerance 1e-8 becomes 2e-8; the estimate moves by less than the tolerance

  ```diff
  -def em_prior_shift(p, source_prior, iters=200, tol=1e-8):
  +def em_prior_shift(p, source_prior, iters=200, tol=2e-08):
  ```

- `src/calibration/temperature.py:47:0` (bad_survived): unimportant: moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities farther than that from 0 and 1

  ```diff
  -    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
  +    p = np.clip(np.asarray(p, float), 2e-12, 1 - 1e-12)
  ```

- `src/calibration/temperature.py:47:1` (bad_survived): unimportant: moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities farther than that from 0 and 1

  ```diff
  -    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
  +    p = np.clip(np.asarray(p, float), 1e-12, 2 - 1e-12)
  ```

- `src/calibration/temperature.py:47:2` (bad_survived): unimportant: moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities farther than that from 0 and 1

  ```diff
  -    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
  +    p = np.clip(np.asarray(p, float), 1e-12, 1 + 1e-12)
  ```

- `src/calibration/temperature.py:47:3` (bad_survived): unimportant: moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities farther than that from 0 and 1

  ```diff
  -    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
  +    p = np.clip(np.asarray(p, float), 1e-12, 1 - 2e-12)
  ```

- `src/calibration/temperature.py:53:0` (bad_survived): unimportant: `abs(new + pi_t) < tol` never holds, so EM runs all 200 iterations from its fixed point; the estimate is unchanged

  ```diff
  -        if abs(new - pi_t) < tol:
  +        if abs(new + pi_t) < tol:
  ```

- `src/calibration/temperature.py:53:1` (bad_survived): equivalent: `<=` for `<` on a floating-point step: differs only when the step equals the tolerance

  ```diff
  -        if abs(new - pi_t) < tol:
  +        if abs(new - pi_t) <= tol:
  ```

- `src/calibration/temperature.py:55:0` (bad_survived): unimportant: `continue` for `break` after convergence: the remaining iterations stay at the fixed point

  ```diff
  -            break
  +            continue
  ```

- `src/data/folds.py:30:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -N_FOLDS = 4
  +N_FOLDS = 5
  ```

- `src/data/folds.py:32:1` (bad_survived): killed in the final run (tests added for module level: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -TOLERANCE = {"flakebench": 0.01, "idoft": 0.03}   # validation flaky share vs test fold's
  +TOLERANCE = {"flakebench": 1.01, "idoft": 0.03}   # validation flaky share vs test fold's
  ```

- `src/data/folds.py:32:3` (bad_survived): killed in the final run (tests added for module level: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -TOLERANCE = {"flakebench": 0.01, "idoft": 0.03}   # validation flaky share vs test fold's
  +TOLERANCE = {"flakebench": 0.01, "idoft": 1.03}   # validation flaky share vs test fold's
  ```

- `src/data/folds.py:33:0` (bad_survived): killed in the final run (tests added for module level: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -SEED = 20261013
  +SEED = 20261014
  ```

- `src/data/folds.py:55:1` (bad_survived): killed in the final run (tests added for `split_groups`: `tests/test_folds.py::test_split_groups_reports_a_group_across_two_folds`)

  ```diff
  -    return [g for g in groups if len({fold_of[t] for t in g}) > 1]
  +    return [g for g in groups if len({fold_of[t] for t in g}) > 2]
  ```

- `src/data/folds.py:109:1` (bad_survived): unimportant: replaces (x - 1)^2 in the fold cost by (x + 1)^2 or (x - 2)^2; the two differ by a term linear in the fold shares, whose sum is the same for every candidate move, so moves rank the same except where rounding splits an exact tie (as for the killed sibling `n / n_target - 2`); rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  +    return float(np.sum((n / n_target + 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  ```

- `src/data/folds.py:109:2` (bad_survived): killed in the final run (tests added for `_cost`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  +    return float(np.sum((n / n_target - 2) ** 2) + np.sum((f / f_target - 1) ** 2))
  ```

- `src/data/folds.py:109:6` (bad_survived): killed in the final run (tests added for `_cost`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  +    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f * f_target - 1) ** 2))
  ```

- `src/data/folds.py:109:7` (bad_survived): unimportant: replaces (x - 1)^2 in the fold cost by (x + 1)^2 or (x - 2)^2; the two differ by a term linear in the fold shares, whose sum is the same for every candidate move, so moves rank the same except where rounding splits an exact tie (as for the killed sibling `n / n_target - 2`); rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  +    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target + 1) ** 2))
  ```

- `src/data/folds.py:109:8` (bad_survived): unimportant: replaces (x - 1)^2 in the fold cost by (x + 1)^2 or (x - 2)^2; the two differ by a term linear in the fold shares, whose sum is the same for every candidate move, so moves rank the same except where rounding splits an exact tie (as for the killed sibling `n / n_target - 2`); rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 1) ** 2))
  +    return float(np.sum((n / n_target - 1) ** 2) + np.sum((f / f_target - 2) ** 2))
  ```

- `src/data/folds.py:112:0` (bad_survived): unimportant: one more seeded local move or search trial; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -def assign_test_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20000):
  +def assign_test_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20001):
  ```

- `src/data/folds.py:115:1` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    n_t = sum(s[0] for s in sizes.values()) / n_folds
  +    n_t = sum(s[0] for s in sizes.values()) * n_folds
  ```

- `src/data/folds.py:116:2` (bad_survived): equivalent: the floor on the flaky target only matters with no flaky test, where every flaky share is 0 either way

  ```diff
  -    f_t = max(sum(s[1] for s in sizes.values()) / n_folds, 1e-9)
  +    f_t = max(sum(s[1] for s in sizes.values()) / n_folds, 2e-09)
  ```

- `src/data/folds.py:120:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        best = min(range(n_folds), key=lambda k: (_cost(n + np.eye(n_folds)[k] * sizes[c][0],
  +        best = min(range(n_folds), key=lambda k: (_cost(n - np.eye(n_folds)[k] * sizes[c][0],
  ```

- `src/data/folds.py:120:1` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        best = min(range(n_folds), key=lambda k: (_cost(n + np.eye(n_folds)[k] * sizes[c][0],
  +        best = min(range(n_folds), key=lambda k: (_cost(n + np.eye(n_folds)[k] / sizes[c][0],
  ```

- `src/data/folds.py:121:4` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        best = min(range(n_folds), key=lambda k: (_cost(n + np.eye(n_folds)[k] * sizes[c][0],
  -                                                        f + np.eye(n_folds)[k] * sizes[c][1], n_t, f_t), k))
  +        best = None
  ```

- `src/data/folds.py:129:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        k = int(rng.integers(n_folds))
  +        k = None
  ```

- `src/data/folds.py:130:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        if k == fold[c]:
  +        if k != fold[c]:
  ```

- `src/data/folds.py:131:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            continue
  +            break
  ```

- `src/data/folds.py:133:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  +        n2[fold[c]] = sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  ```

- `src/data/folds.py:133:1` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  +        n2[fold[c]] += sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  ```

- `src/data/folds.py:133:2` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  +        n2[fold[c]] -= sizes[c][1]; f2[fold[c]] -= sizes[c][1]
  ```

- `src/data/folds.py:133:3` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  +        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] = sizes[c][1]
  ```

- `src/data/folds.py:133:4` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] -= sizes[c][1]
  +        n2[fold[c]] -= sizes[c][0]; f2[fold[c]] += sizes[c][1]
  ```

- `src/data/folds.py:134:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
  +        n2[k] = sizes[c][0]; f2[k] += sizes[c][1]
  ```

- `src/data/folds.py:134:1` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
  +        n2[k] -= sizes[c][0]; f2[k] += sizes[c][1]
  ```

- `src/data/folds.py:134:2` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
  +        n2[k] += sizes[c][1]; f2[k] += sizes[c][1]
  ```

- `src/data/folds.py:134:3` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
  +        n2[k] += sizes[c][0]; f2[k] = sizes[c][1]
  ```

- `src/data/folds.py:134:4` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        n2[k] += sizes[c][0]; f2[k] += sizes[c][1]
  +        n2[k] += sizes[c][0]; f2[k] -= sizes[c][1]
  ```

- `src/data/folds.py:136:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        if c2 < cost:
  +        if c2 <= cost:
  ```

- `src/data/folds.py:137:0` (bad_survived): killed in the final run (tests added for `assign_test_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            fold[c], n, f, cost = k, n2, f2, c2
  +            fold[c], n, f, cost = None
  ```

- `src/data/folds.py:141:0` (bad_survived): unimportant: one more seeded local move or search trial; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -def choose_validation(sizes, candidates, target_share, tolerance, seed=SEED, trials=20000, val_share=VAL_SHARE):
  +def choose_validation(sizes, candidates, target_share, tolerance, seed=SEED, trials=20001, val_share=VAL_SHARE):
  ```

- `src/data/folds.py:144:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    cands = sorted(candidates)
  +    cands = None
  ```

- `src/data/folds.py:145:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    total = sum(sizes[c][0] for c in cands)
  +    total = sum(sizes[c][1] for c in cands)
  ```

- `src/data/folds.py:145:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    total = sum(sizes[c][0] for c in cands)
  +    total = None
  ```

- `src/data/folds.py:146:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    goal = val_share * total
  +    goal = val_share / total
  ```

- `src/data/folds.py:146:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    goal = val_share * total
  +    goal = None
  ```

- `src/data/folds.py:147:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    rng = np.random.default_rng(seed)
  +    rng = None
  ```

- `src/data/folds.py:148:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    best, best_key = None, None
  +    best, best_key = None
  ```

- `src/data/folds.py:150:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        order = rng.permutation(len(cands))
  +        order = None
  ```

- `src/data/folds.py:151:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        chosen, n, f = [], 0, 0
  +        chosen, n, f = [], 1, 0
  ```

- `src/data/folds.py:151:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        chosen, n, f = [], 0, 0
  +        chosen, n, f = [], 0, 1
  ```

- `src/data/folds.py:151:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        chosen, n, f = [], 0, 0
  +        chosen, n, f = None
  ```

- `src/data/folds.py:153:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            c = cands[i]
  +            c = None
  ```

- `src/data/folds.py:154:0` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n + sizes[c][0] > 1.15 * goal:
  +            if n - sizes[c][0] > 1.15 * goal:
  ```

- `src/data/folds.py:154:1` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n + sizes[c][0] > 1.15 * goal:
  +            if n + sizes[c][1] > 1.15 * goal:
  ```

- `src/data/folds.py:154:2` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n + sizes[c][0] > 1.15 * goal:
  +            if n + sizes[c][0] >= 1.15 * goal:
  ```

- `src/data/folds.py:154:3` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n + sizes[c][0] > 1.15 * goal:
  +            if n + sizes[c][0] > 2.15 * goal:
  ```

- `src/data/folds.py:154:4` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if n + sizes[c][0] > 1.15 * goal:
  +            if n + sizes[c][0] > 1.15 / goal:
  ```

- `src/data/folds.py:155:0` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -                continue
  +                break
  ```

- `src/data/folds.py:156:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n = sizes[c][0]; f += sizes[c][1]
  ```

- `src/data/folds.py:156:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n -= sizes[c][0]; f += sizes[c][1]
  ```

- `src/data/folds.py:156:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n += sizes[c][1]; f += sizes[c][1]
  ```

- `src/data/folds.py:156:3` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n += sizes[c][0]; f = sizes[c][1]
  ```

- `src/data/folds.py:156:4` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n += sizes[c][0]; f -= sizes[c][1]
  ```

- `src/data/folds.py:156:5` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            chosen.append(c); n += sizes[c][0]; f += sizes[c][1]
  +            chosen.append(c); n += sizes[c][0]; f += sizes[c][2]
  ```

- `src/data/folds.py:157:0` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n >= 0.95 * goal:
  +            if n > 0.95 * goal:
  ```

- `src/data/folds.py:157:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if n >= 0.95 * goal:
  +            if n >= 1.95 * goal:
  ```

- `src/data/folds.py:157:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if n >= 0.95 * goal:
  +            if n >= 0.95 / goal:
  ```

- `src/data/folds.py:158:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                break
  +                continue
  ```

- `src/data/folds.py:159:0` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if n < 0.85 * goal:
  +        if n <= 0.85 * goal:
  ```

- `src/data/folds.py:159:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        if n < 0.85 * goal:
  +        if n < 1.85 * goal:
  ```

- `src/data/folds.py:159:2` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if n < 0.85 * goal:
  +        if n < 0.85 / goal:
  ```

- `src/data/folds.py:160:0` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            continue
  +            break
  ```

- `src/data/folds.py:161:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        share = f / n
  +        share = f * n
  ```

- `src/data/folds.py:161:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        share = f / n
  +        share = None
  ```

- `src/data/folds.py:162:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = (abs(share + target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  ```

- `src/data/folds.py:162:1` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = (abs(share - target_share) >= tolerance, abs(n / total - val_share), abs(share - target_share))
  ```

- `src/data/folds.py:162:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = (abs(share - target_share) > tolerance, abs(n * total - val_share), abs(share - target_share))
  ```

- `src/data/folds.py:162:3` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = (abs(share - target_share) > tolerance, abs(n / total + val_share), abs(share - target_share))
  ```

- `src/data/folds.py:162:4` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share + target_share))
  ```

- `src/data/folds.py:162:5` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        key = (abs(share - target_share) > tolerance, abs(n / total - val_share), abs(share - target_share))
  +        key = None
  ```

- `src/data/folds.py:163:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        if best_key is None or key < best_key:
  +        if best_key is not None or key < best_key:
  ```

- `src/data/folds.py:163:1` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if best_key is None or key < best_key:
  +        if best_key is None or key <= best_key:
  ```

- `src/data/folds.py:163:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        if best_key is None or key < best_key:
  +        if best_key is None and key < best_key:
  ```

- `src/data/folds.py:164:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            best, best_key = (sorted(chosen), share, n / total), key
  +            best, best_key = (sorted(chosen), share, n * total), key
  ```

- `src/data/folds.py:164:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            best, best_key = (sorted(chosen), share, n / total), key
  +            best, best_key = None
  ```

- `src/data/folds.py:165:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if  key[0] and key[1] < 0.01:
  ```

- `src/data/folds.py:165:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if not key[1] and key[1] < 0.01:
  ```

- `src/data/folds.py:165:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if not key[0] and key[2] < 0.01:
  ```

- `src/data/folds.py:165:3` (bad_survived): unimportant: changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if not key[0] and key[1] <= 0.01:
  ```

- `src/data/folds.py:165:4` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if not key[0] and key[1] < 1.01:
  ```

- `src/data/folds.py:165:5` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            if not key[0] and key[1] < 0.01:
  +            if not key[0] or key[1] < 0.01:
  ```

- `src/data/folds.py:166:0` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                break
  +                continue
  ```

- `src/data/folds.py:167:1` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    return (*best, not best_key[0])
  +    return (*best,  best_key[0])
  ```

- `src/data/folds.py:167:2` (bad_survived): killed in the final run (tests added for `choose_validation`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    return (*best, not best_key[0])
  +    return (*best, not best_key[1])
  ```

- `src/data/folds.py:172:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    nonempty = [r for r in records if texts[r["test_id"]]]
  +    nonempty = [r for r in records if texts[r["XXtest_idXX"]]]
  ```

- `src/data/folds.py:172:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    nonempty = [r for r in records if texts[r["test_id"]]]
  +    nonempty = None
  ```

- `src/data/folds.py:173:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["test_id"]])
  +    excluded_empty = sorted(r["XXtest_idXX"] for r in records if not texts[r["test_id"]])
  ```

- `src/data/folds.py:173:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["test_id"]])
  +    excluded_empty = sorted(r["test_id"] for r in records if  texts[r["test_id"]])
  ```

- `src/data/folds.py:173:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["test_id"]])
  +    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["XXtest_idXX"]])
  ```

- `src/data/folds.py:173:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    excluded_empty = sorted(r["test_id"] for r in records if not texts[r["test_id"]])
  +    excluded_empty = None
  ```

- `src/data/folds.py:174:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    kept, dropped, conflicting = deduplicate(nonempty, texts)
  +    kept, dropped, conflicting = None
  ```

- `src/data/folds.py:175:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    cluster_of = project_clusters(kept, texts)
  +    cluster_of = None
  ```

- `src/data/folds.py:176:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    sizes = defaultdict(lambda: [0, 0])
  +    sizes = defaultdict(lambda: [1, 0])
  ```

- `src/data/folds.py:176:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    sizes = defaultdict(lambda: [0, 0])
  +    sizes = defaultdict(lambda: [0, 1])
  ```

- `src/data/folds.py:176:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    sizes = defaultdict(lambda: [0, 0])
  +    sizes = defaultdict(lambda: None)
  ```

- `src/data/folds.py:176:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    sizes = defaultdict(lambda: [0, 0])
  +    sizes = None
  ```

- `src/data/folds.py:178:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s = sizes[cluster_of[project_key(r["project"])]]
  +        s = sizes[cluster_of[project_key(r["XXprojectXX"])]]
  ```

- `src/data/folds.py:178:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s = sizes[cluster_of[project_key(r["project"])]]
  +        s = None
  ```

- `src/data/folds.py:179:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[0] += 1
  +        s[1] += 1
  ```

- `src/data/folds.py:179:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[0] += 1
  +        s[0] = 1
  ```

- `src/data/folds.py:179:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[0] += 1
  +        s[0] -= 1
  ```

- `src/data/folds.py:179:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[0] += 1
  +        s[0] += 2
  ```

- `src/data/folds.py:180:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[1] += r["label_binary"]
  +        s[2] += r["label_binary"]
  ```

- `src/data/folds.py:180:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[1] += r["label_binary"]
  +        s[1] = r["label_binary"]
  ```

- `src/data/folds.py:180:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[1] += r["label_binary"]
  +        s[1] -= r["label_binary"]
  ```

- `src/data/folds.py:180:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        s[1] += r["label_binary"]
  +        s[1] += r["XXlabel_binaryXX"]
  ```

- `src/data/folds.py:181:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    sizes = {c: tuple(v) for c, v in sizes.items()}
  +    sizes = None
  ```

- `src/data/folds.py:182:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    test_fold = assign_test_folds(sizes, seed)
  +    test_fold = None
  ```

- `src/data/folds.py:183:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}
  +    fold_of = {r["XXtest_idXX"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}
  ```

- `src/data/folds.py:183:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}
  +    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["XXprojectXX"])]] for r in kept}
  ```

- `src/data/folds.py:183:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    fold_of = {r["test_id"]: test_fold[cluster_of[project_key(r["project"])]] for r in kept}
  +    fold_of = None
  ```

- `src/data/folds.py:185:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    label = {r["test_id"]: r["label_binary"] for r in kept}
  +    label = {r["XXtest_idXX"]: r["label_binary"] for r in kept}
  ```

- `src/data/folds.py:185:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    label = {r["test_id"]: r["label_binary"] for r in kept}
  +    label = {r["test_id"]: r["XXlabel_binaryXX"] for r in kept}
  ```

- `src/data/folds.py:185:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    label = {r["test_id"]: r["label_binary"] for r in kept}
  +    label = None
  ```

- `src/data/folds.py:186:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    project_of = {r["test_id"]: project_key(r["project"]) for r in kept}
  +    project_of = {r["XXtest_idXX"]: project_key(r["project"]) for r in kept}
  ```

- `src/data/folds.py:186:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    project_of = {r["test_id"]: project_key(r["project"]) for r in kept}
  +    project_of = {r["test_id"]: project_key(r["XXprojectXX"]) for r in kept}
  ```

- `src/data/folds.py:186:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    project_of = {r["test_id"]: project_key(r["project"]) for r in kept}
  +    project_of = None
  ```

- `src/data/folds.py:187:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    validation, splits = {}, []
  +    validation, splits = None
  ```

- `src/data/folds.py:188:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    for k in range(1, N_FOLDS + 1):
  +    for k in range(2, N_FOLDS + 1):
  ```

- `src/data/folds.py:188:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    for k in range(1, N_FOLDS + 1):
  +    for k in range(1, N_FOLDS - 1):
  ```

- `src/data/folds.py:188:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -    for k in range(1, N_FOLDS + 1):
  +    for k in range(1, N_FOLDS + 2):
  ```

- `src/data/folds.py:189:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        test_ids = [t for t, f in fold_of.items() if f == k]
  +        test_ids = [t for t, f in fold_of.items() if f != k]
  ```

- `src/data/folds.py:189:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        test_ids = [t for t, f in fold_of.items() if f == k]
  +        test_ids = None
  ```

- `src/data/folds.py:190:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        share_test = float(np.mean([label[t] for t in test_ids]))
  +        share_test = None
  ```

- `src/data/folds.py:191:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_clusters = [c for c, f in test_fold.items() if f != k]
  +        train_clusters = [c for c, f in test_fold.items() if f == k]
  ```

- `src/data/folds.py:191:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_clusters = [c for c, f in test_fold.items() if f != k]
  +        train_clusters = None
  ```

- `src/data/folds.py:193:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                                                        seed + k)
  +                                                        seed - k)
  ```

- `src/data/folds.py:193:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        chosen, share_val, frac, ok = choose_validation(sizes, train_clusters, share_test, TOLERANCE[dataset],
  -                                                        seed + k)
  +        chosen, share_val, frac, ok = None
  ```

- `src/data/folds.py:194:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        chosen = set(chosen)
  +        chosen = None
  ```

- `src/data/folds.py:195:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
  +        val_ids = sorted(t for t in fold_of if fold_of[t] == k and cluster_of[project_of[t]] in chosen)
  ```

- `src/data/folds.py:195:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
  +        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] not in chosen)
  ```

- `src/data/folds.py:195:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
  +        val_ids = sorted(t for t in fold_of if fold_of[t] != k or cluster_of[project_of[t]] in chosen)
  ```

- `src/data/folds.py:195:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of[project_of[t]] in chosen)
  +        val_ids = None
  ```

- `src/data/folds.py:196:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        val_set = set(val_ids)
  +        val_set = None
  ```

- `src/data/folds.py:197:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_ids = [t for t in fold_of if fold_of[t] != k and t not in val_set]
  +        train_ids = [t for t in fold_of if fold_of[t] == k and t not in val_set]
  ```

- `src/data/folds.py:197:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_ids = [t for t in fold_of if fold_of[t] != k and t not in val_set]
  +        train_ids = [t for t in fold_of if fold_of[t] != k and t  in val_set]
  ```

- `src/data/folds.py:197:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_ids = [t for t in fold_of if fold_of[t] != k and t not in val_set]
  +        train_ids = [t for t in fold_of if fold_of[t] != k or t not in val_set]
  ```

- `src/data/folds.py:197:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        train_ids = [t for t in fold_of if fold_of[t] != k and t not in val_set]
  +        train_ids = None
  ```

- `src/data/folds.py:198:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        validation[str(k)] = val_ids
  +        validation[str(k)] = None
  ```

- `src/data/folds.py:200:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  +            "XXfoldXX": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  ```

- `src/data/folds.py:200:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  +            "fold": k, "XXtestXX": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  ```

- `src/data/folds.py:200:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  +            "fold": k, "test": len(test_ids), "XXvalXX": len(val_ids), "train": len(train_ids),
  ```

- `src/data/folds.py:200:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "fold": k, "test": len(test_ids), "val": len(val_ids), "train": len(train_ids),
  +            "fold": k, "test": len(test_ids), "val": len(val_ids), "XXtrainXX": len(train_ids),
  ```

- `src/data/folds.py:201:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "test_flaky": sum(label[t] for t in test_ids), "val_flaky": sum(label[t] for t in val_ids),
  +            "XXtest_flakyXX": sum(label[t] for t in test_ids), "val_flaky": sum(label[t] for t in val_ids),
  ```

- `src/data/folds.py:201:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "test_flaky": sum(label[t] for t in test_ids), "val_flaky": sum(label[t] for t in val_ids),
  +            "test_flaky": sum(label[t] for t in test_ids), "XXval_flakyXX": sum(label[t] for t in val_ids),
  ```

- `src/data/folds.py:202:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "train_flaky": sum(label[t] for t in train_ids),
  +            "XXtrain_flakyXX": sum(label[t] for t in train_ids),
  ```

- `src/data/folds.py:203:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "test_share": share_test, "val_share": float(np.mean([label[t] for t in val_ids])),
  +            "XXtest_shareXX": share_test, "val_share": float(np.mean([label[t] for t in val_ids])),
  ```

- `src/data/folds.py:203:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "test_share": share_test, "val_share": float(np.mean([label[t] for t in val_ids])),
  +            "test_share": share_test, "XXval_shareXX": float(np.mean([label[t] for t in val_ids])),
  ```

- `src/data/folds.py:204:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "train_share": float(np.mean([label[t] for t in train_ids])),
  +            "XXtrain_shareXX": float(np.mean([label[t] for t in train_ids])),
  ```

- `src/data/folds.py:205:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "val_fraction_of_training": frac, "val_within_tolerance": bool(ok),
  +            "XXval_fraction_of_trainingXX": frac, "val_within_tolerance": bool(ok),
  ```

- `src/data/folds.py:205:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "val_fraction_of_training": frac, "val_within_tolerance": bool(ok),
  +            "val_fraction_of_training": frac, "XXval_within_toleranceXX": bool(ok),
  ```

- `src/data/folds.py:206:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "test_projects": sorted({project_of[t] for t in test_ids}),
  +            "XXtest_projectsXX": sorted({project_of[t] for t in test_ids}),
  ```

- `src/data/folds.py:207:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -            "pilot_test_projects": sorted({project_key(p) for p in pilot_test_projects}
  +            "XXpilot_test_projectsXX": sorted({project_key(p) for p in pilot_test_projects}
  ```

- `src/data/folds.py:208:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                                          & {project_of[t] for t in test_ids}),
  +                                          | {project_of[t] for t in test_ids}),
  ```

- `src/data/folds.py:211:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  +        "XXdatasetXX": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  ```

- `src/data/folds.py:211:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  +        "dataset": dataset, "XXseedXX": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  ```

- `src/data/folds.py:211:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  +        "dataset": dataset, "seed": seed, "XXn_foldsXX": N_FOLDS, "val_share": VAL_SHARE,
  ```

- `src/data/folds.py:211:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "val_share": VAL_SHARE,
  +        "dataset": dataset, "seed": seed, "n_folds": N_FOLDS, "XXval_shareXX": VAL_SHARE,
  ```

- `src/data/folds.py:212:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "tolerance": TOLERANCE[dataset],
  +        "XXtoleranceXX": TOLERANCE[dataset],
  ```

- `src/data/folds.py:213:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "rules": ["model input = src/data/inputs.py::model_input (ADR 0001, 0004)",
  +        "XXrulesXX": ["model input = src/data/inputs.py::model_input (ADR 0001, 0004)",
  ```

- `src/data/folds.py:213:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "rules": ["model input = src/data/inputs.py::model_input (ADR 0001, 0004)",
  +        "rules": ["XXmodel input = src/data/inputs.py::model_input (ADR 0001, 0004)XX",
  ```

- `src/data/folds.py:214:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                  "empty model input excluded",
  +                  "XXempty model input excludedXX",
  ```

- `src/data/folds.py:215:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                  "ADR 0003 on model input text (amended 2026-10-13): same-label groups keep the smallest test_id; "
  +                  "XXADR 0003 on model input text (amended 2026-10-13): same-label groups keep the smallest test_id; XX"
  ```

- `src/data/folds.py:216:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                  "conflicting-label groups keep every row, in one fold",
  +                  "XXconflicting-label groups keep every row, in one foldXX",
  ```

- `src/data/folds.py:217:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                  "projects keyed by project_key and linked when they share an identical model input",
  +                  "XXprojects keyed by project_key and linked when they share an identical model inputXX",
  ```

- `src/data/folds.py:218:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                  "test folds balance test count and flaky count; validation is project-disjoint from train and test"],
  +                  "XXtest folds balance test count and flaky count; validation is project-disjoint from train and testXX"],
  ```

- `src/data/folds.py:219:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "development_note": "The pilot fold is development-only. Its test projects stay in "
  +        "XXdevelopment_noteXX": "The pilot fold is development-only. Its test projects stay in "
  ```

- `src/data/folds.py:219:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "development_note": "The pilot fold is development-only. Its test projects stay in "
  +        "development_note": "XXThe pilot fold is development-only. Its test projects stay in XX"
  ```

- `src/data/folds.py:220:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                            "headline folds; `pilot_test_projects` lists where they landed.",
  +                            "XXheadline folds; `pilot_test_projects` lists where they landed.XX",
  ```

- `src/data/folds.py:221:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  +        "XXcountsXX": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  ```

- `src/data/folds.py:221:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  +        "counts": {"XXrecordsXX": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  ```

- `src/data/folds.py:221:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  +        "counts": {"records": len(records), "XXexcluded_emptyXX": len(excluded_empty), "dropped_duplicates": len(dropped),
  ```

- `src/data/folds.py:221:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "dropped_duplicates": len(dropped),
  +        "counts": {"records": len(records), "excluded_empty": len(excluded_empty), "XXdropped_duplicatesXX": len(dropped),
  ```

- `src/data/folds.py:222:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "kept": len(kept), "kept_flaky": sum(label.values()), "conflicting_groups": len(conflicting),
  +                   "XXkeptXX": len(kept), "kept_flaky": sum(label.values()), "conflicting_groups": len(conflicting),
  ```

- `src/data/folds.py:222:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "kept": len(kept), "kept_flaky": sum(label.values()), "conflicting_groups": len(conflicting),
  +                   "kept": len(kept), "XXkept_flakyXX": sum(label.values()), "conflicting_groups": len(conflicting),
  ```

- `src/data/folds.py:222:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "kept": len(kept), "kept_flaky": sum(label.values()), "conflicting_groups": len(conflicting),
  +                   "kept": len(kept), "kept_flaky": sum(label.values()), "XXconflicting_groupsXX": len(conflicting),
  ```

- `src/data/folds.py:223:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "conflicting_rows": sum(map(len, conflicting)), "projects": len(cluster_of),
  +                   "XXconflicting_rowsXX": sum(map(len, conflicting)), "projects": len(cluster_of),
  ```

- `src/data/folds.py:223:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "conflicting_rows": sum(map(len, conflicting)), "projects": len(cluster_of),
  +                   "conflicting_rows": sum(map(len, conflicting)), "XXprojectsXX": len(cluster_of),
  ```

- `src/data/folds.py:224:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -                   "clusters": len(sizes)},
  +                   "XXclustersXX": len(sizes)},
  ```

- `src/data/folds.py:225:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "excluded_empty": excluded_empty,
  +        "XXexcluded_emptyXX": excluded_empty,
  ```

- `src/data/folds.py:226:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "dropped_duplicates": dict(sorted(dropped.items())),
  +        "XXdropped_duplicatesXX": dict(sorted(dropped.items())),
  ```

- `src/data/folds.py:227:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "conflicting_groups": conflicting,
  +        "XXconflicting_groupsXX": conflicting,
  ```

- `src/data/folds.py:228:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
  +        "XXclustersXX": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
  ```

- `src/data/folds.py:228:1` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
  +        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc != c) for c in sorted(sizes) if "+" in c},
  ```

- `src/data/folds.py:228:2` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
  +        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "XX+XX" in c},
  ```

- `src/data/folds.py:228:3` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" in c},
  +        "clusters": {c: sorted(p for p, cc in cluster_of.items() if cc == c) for c in sorted(sizes) if "+" not in c},
  ```

- `src/data/folds.py:229:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "splits": splits,
  +        "XXsplitsXX": splits,
  ```

- `src/data/folds.py:230:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "fold_of": dict(sorted(fold_of.items())),
  +        "XXfold_ofXX": dict(sorted(fold_of.items())),
  ```

- `src/data/folds.py:231:0` (bad_survived): killed in the final run (tests added for `build_folds`: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`)

  ```diff
  -        "validation": validation,
  +        "XXvalidationXX": validation,
  ```

- `src/data/folds.py:240:0` (bad_survived): equivalent: changes only columns of categories with no test, which the cost then masks out

  ```diff
  -    t = np.where(targets > 0, targets, 1.0)
  +    t = np.where(targets >= 0, targets, 1.0)
  ```

- `src/data/folds.py:240:1` (bad_survived): unimportant: treats a category with at most one test per fold as empty; ReproFlake has none, and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    t = np.where(targets > 0, targets, 1.0)
  +    t = np.where(targets > 1, targets, 1.0)
  ```

- `src/data/folds.py:240:2` (bad_survived): equivalent: changes only columns of categories with no test, which the cost then masks out

  ```diff
  -    t = np.where(targets > 0, targets, 1.0)
  +    t = np.where(targets > 0, targets, 2.0)
  ```

- `src/data/folds.py:241:6` (bad_survived): unimportant: treats a category with at most one test per fold as empty; ReproFlake has none, and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    return float(np.sum(((counts / t - 1) ** 2)[:, targets > 0]))
  +    return float(np.sum(((counts / t - 1) ** 2)[:, targets > 1]))
  ```

- `src/data/folds.py:244:0` (bad_survived): unimportant: one more seeded local move or search trial; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -def assign_category_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20000):
  +def assign_category_folds(sizes, seed=SEED, n_folds=N_FOLDS, iterations=20001):
  ```

- `src/data/folds.py:248:0` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -    names = sorted(sizes, key=lambda c: (-sizes[c][0], c))
  +    names = sorted(sizes, key=lambda c: (+sizes[c][0], c))
  ```

- `src/data/folds.py:248:1` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -    names = sorted(sizes, key=lambda c: (-sizes[c][0], c))
  +    names = sorted(sizes, key=lambda c: (-sizes[c][1], c))
  ```

- `src/data/folds.py:250:0` (bad_survived): unimportant: scales every category target by the same factor (16), which ranks moves the same except where rounding splits an exact tie; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    targets = sum(vec.values()) / n_folds
  +    targets = sum(vec.values()) * n_folds
  ```

- `src/data/folds.py:254:0` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        best = min(range(n_folds), key=lambda k: (_category_cost(counts + np.outer(np.eye(n_folds)[k], vec[c]),
  +        best = min(range(n_folds), key=lambda k: (_category_cost(counts - np.outer(np.eye(n_folds)[k], vec[c]),
  ```

- `src/data/folds.py:255:1` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        best = min(range(n_folds), key=lambda k: (_category_cost(counts + np.outer(np.eye(n_folds)[k], vec[c]),
  -                                                                 targets), k))
  +        best = None
  ```

- `src/data/folds.py:262:0` (bad_survived): unimportant: changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test no move ever improves on the greedy assignment, so the loop never changes a fold; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        k = int(rng.integers(n_folds))
  +        k = None
  ```

- `src/data/folds.py:263:0` (bad_survived): unimportant: changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test no move ever improves on the greedy assignment, so the loop never changes a fold; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if k == fold[c]:
  +        if k != fold[c]:
  ```

- `src/data/folds.py:264:0` (bad_survived): unimportant: changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test no move ever improves on the greedy assignment, so the loop never changes a fold; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            continue
  +            break
  ```

- `src/data/folds.py:266:0` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        c2[fold[c]] -= vec[c]
  +        c2[fold[c]] = vec[c]
  ```

- `src/data/folds.py:266:1` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        c2[fold[c]] -= vec[c]
  +        c2[fold[c]] += vec[c]
  ```

- `src/data/folds.py:267:0` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        c2[k] += vec[c]
  +        c2[k] = vec[c]
  ```

- `src/data/folds.py:267:1` (bad_survived): killed in the final run (tests added for `assign_category_folds`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        c2[k] += vec[c]
  +        c2[k] -= vec[c]
  ```

- `src/data/folds.py:269:0` (bad_survived): unimportant: changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test no move ever improves on the greedy assignment, so the loop never changes a fold; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if new < cost:
  +        if new <= cost:
  ```

- `src/data/folds.py:270:0` (bad_survived): unimportant: changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test no move ever improves on the greedy assignment, so the loop never changes a fold; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            fold[c], counts, cost = k, c2, new
  +            fold[c], counts, cost = None
  ```

- `src/data/folds.py:274:0` (bad_survived): unimportant: one more seeded local move or search trial; rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -def choose_category_validation(sizes, candidates, seed=SEED, trials=20000, val_share=VAL_SHARE, max_category_share=0.5):
  +def choose_category_validation(sizes, candidates, seed=SEED, trials=20001, val_share=VAL_SHARE, max_category_share=0.5):
  ```

- `src/data/folds.py:283:2` (bad_survived): equivalent: `pool >= 0` also checks categories no candidate has, where no cluster can hold more than half of zero tests

  ```diff
  -    allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] > max_category_share * pool[1:]))]
  +    allowed = [c for c in cands if not np.any((pool[1:] >= 0) & (vec[c][1:] > max_category_share * pool[1:]))]
  ```

- `src/data/folds.py:283:3` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] > max_category_share * pool[1:]))]
  +    allowed = [c for c in cands if not np.any((pool[1:] > 1) & (vec[c][1:] > max_category_share * pool[1:]))]
  ```

- `src/data/folds.py:283:6` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -    allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] > max_category_share * pool[1:]))]
  +    allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] >= max_category_share * pool[1:]))]
  ```

- `src/data/folds.py:291:0` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -            if n[0] + vec[c][0] > 1.15 * goal:
  +            if n[1] + vec[c][0] > 1.15 * goal:
  ```

- `src/data/folds.py:291:1` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -            if n[0] + vec[c][0] > 1.15 * goal:
  +            if n[0] - vec[c][0] > 1.15 * goal:
  ```

- `src/data/folds.py:291:2` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n[0] + vec[c][0] > 1.15 * goal:
  +            if n[0] + vec[c][1] > 1.15 * goal:
  ```

- `src/data/folds.py:291:3` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n[0] + vec[c][0] > 1.15 * goal:
  +            if n[0] + vec[c][0] >= 1.15 * goal:
  ```

- `src/data/folds.py:291:4` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -            if n[0] + vec[c][0] > 1.15 * goal:
  +            if n[0] + vec[c][0] > 2.15 * goal:
  ```

- `src/data/folds.py:292:0` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -                continue
  +                break
  ```

- `src/data/folds.py:294:0` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -            if n[0] >= 0.95 * goal:
  +            if n[1] >= 0.95 * goal:
  ```

- `src/data/folds.py:294:1` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            if n[0] >= 0.95 * goal:
  +            if n[0] > 0.95 * goal:
  ```

- `src/data/folds.py:294:2` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -            if n[0] >= 0.95 * goal:
  +            if n[0] >= 1.95 * goal:
  ```

- `src/data/folds.py:295:0` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -                break
  +                continue
  ```

- `src/data/folds.py:296:1` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if n[0] < 0.85 * goal:
  +        if n[0] <= 0.85 * goal:
  ```

- `src/data/folds.py:296:3` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        if n[0] < 0.85 * goal:
  +        if n[0] < 0.85 / goal:
  ```

- `src/data/folds.py:297:0` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -            continue
  +            break
  ```

- `src/data/folds.py:298:0` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        tv = 0.5 * float(np.abs(n[1:] / n[0] - dist).sum())
  +        tv = 1.5 * float(np.abs(n[1:] / n[0] - dist).sum())
  ```

- `src/data/folds.py:299:0` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (tv, abs(n[0] / pool[0] - val_share))
  +        key = (tv, abs(n[1] / pool[0] - val_share))
  ```

- `src/data/folds.py:299:1` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (tv, abs(n[0] / pool[0] - val_share))
  +        key = (tv, abs(n[0] * pool[0] - val_share))
  ```

- `src/data/folds.py:299:2` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (tv, abs(n[0] / pool[0] - val_share))
  +        key = (tv, abs(n[0] / pool[1] - val_share))
  ```

- `src/data/folds.py:299:3` (bad_survived): unimportant: changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a ReproFlake validation set; the guard test still passes and rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the files are never rebuilt, so no fold the study uses can change

  ```diff
  -        key = (tv, abs(n[0] / pool[0] - val_share))
  +        key = (tv, abs(n[0] / pool[0] + val_share))
  ```

- `src/data/folds.py:299:4` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        key = (tv, abs(n[0] / pool[0] - val_share))
  +        key = None
  ```

- `src/data/folds.py:300:1` (bad_survived): killed in the final run (tests added for `choose_category_validation`: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`)

  ```diff
  -        if best_key is None or key < best_key:
  +        if best_key is None or key <= best_key:
  ```

- `src/data/folds.py:312:0` (bad_survived): killed in the final run (tests added for `write_frozen`: `tests/test_folds.py::test_frozen_file_bytes_and_a_new_nested_directory`, `tests/test_folds.py::test_frozen_files_are_never_overwritten`)

  ```diff
  -        raise FileExistsError(f"{path} is frozen; later tasks read it, never regenerate it")
  +        raise FileExistsError(f"XX{path} is frozen; later tasks read it, never regenerate itXX")
  ```

- `src/data/folds.py:313:0` (bad_survived): killed in the final run (tests added for `write_frozen`: `tests/test_folds.py::test_frozen_file_bytes_and_a_new_nested_directory`, `tests/test_folds.py::test_frozen_files_are_never_overwritten`)

  ```diff
  -    folds_dir.mkdir(parents=True, exist_ok=True)
  +    folds_dir.mkdir(parents=False, exist_ok=True)
  ```

- `src/data/folds.py:314:0` (bad_survived): killed in the final run (tests added for `write_frozen`: `tests/test_folds.py::test_frozen_file_bytes_and_a_new_nested_directory`, `tests/test_folds.py::test_frozen_files_are_never_overwritten`)

  ```diff
  -    data = (json.dumps(content, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
  +    data = (json.dumps(content, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
  ```

- `src/data/folds.py:314:1` (bad_survived): killed in the final run (tests added for `write_frozen`: `tests/test_folds.py::test_frozen_file_bytes_and_a_new_nested_directory`, `tests/test_folds.py::test_frozen_files_are_never_overwritten`)

  ```diff
  -    data = (json.dumps(content, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
  +    data = (json.dumps(content, indent=1, ensure_ascii=True) + "\n").encode("utf-8")
  ```

- `src/data/folds.py:328:0` (bad_survived): killed in the final run (tests added for `load_folds`: `tests/test_folds.py::test_frozen_files_are_never_overwritten`)

  ```diff
  -        raise ValueError(f"{path}: SHA-256 {actual} does not match the frozen {expected}")
  +        raise ValueError(f"XX{path}: SHA-256 {actual} does not match the frozen {expected}XX")
  ```

