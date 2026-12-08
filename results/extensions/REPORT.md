# Why the results came out this way: L11, X1, X2 and X3

Built by `python scripts/extensions_report.py`. Predictions and rules were committed in `results/extensions/PREREG.md` (`72ec15f`) before any score was computed or any hosted model was asked.

API spend: $0.49 of the $5.00 cap. No request failed, and nothing was retrained.

Hosted models: Clef and Clef-flash changed since October under the same version name, so the published Clef numbers rest on October's answers. Clef-flash now also varies between runs, as Jev does.

## L11: two label-conflict counts

- **Verdict:** 116 of 126 tests are order-dependent or implementation-dependent in IDoFT; 91 have an accepted fix; 47 of 47 pairs have an order-dependent flaky side.
- **Against the recheck (116 and 91 of its 124):** the same counts here. The base is 126 tests instead of 124; 124 join to IDoFT's `pr-data.csv` (`4903dc9`), and the rest count in neither.

**For the final report** (macros, then with their values):

- `Of the \ATwentyFiveSetIdoftFlaky{} FlakeBench tests that IDoFT labels flaky, \ATwentyFiveSetOdOrId{} are order-dependent or implementation-dependent in IDoFT, and \ATwentyFiveSetAcceptedFix{} have a fix that developers accepted.`
  - Of the 126 FlakeBench tests that IDoFT labels flaky, 116 are order-dependent or implementation-dependent in IDoFT, and 91 have a fix that developers accepted.
- `Every one of the \ATwentyFiveSetBothLabelOdPairs{} pairs labeled both ways has an order-dependent flaky side.`
  - Every one of the 47 pairs labeled both ways has an order-dependent flaky side.

## X1: detection by flaky category and by visible cue

- **Prediction:** test order dependency and tests with nothing visible are detected worst; async wait and time best.
- **Verdict:** the gap "mapped cue − nothing visible" counts. Each category's gap over test order dependency does not count: async wait and concurrency pass under two labelings but not with the conflicting tests left out. Length-only shows a cue gap too, a smaller one.
- **Counts:** 161 flaky tests with a mapped cue, 92 with nothing visible, 276 in all. Saved scores only.

Recall at the top 5%, published labels:

| Flaky tests | n | Kev-4B | Jev | Clef | Clef-flash | Length-only |
|---|---|---|---|---|---|---|
| async wait | 76 | 0.51 | 0.53 | 0.49 | 0.49 | 0.18 |
| concurrency | 37 | 0.50 | 0.51 | 0.49 | 0.38 | 0.24 |
| time | 33 | 0.31 | 0.33 | 0.30 | 0.15 | 0.15 |
| unordered collections | 40 | 0.09 | 0.00 | 0.10 | 0.05 | 0.10 |
| test order dependency | 90 | 0.08 | 0.05 | 0.09 | 0.08 | 0.04 |
| mapped cue | 161 | 0.43 | 0.44 | 0.43 | 0.38 | 0.19 |
| nothing visible | 92 | 0.07 | 0.04 | 0.08 | 0.04 | 0.03 |

**For the final report** (macros, then with their values):

- `Flaky tests whose code shows a listed pattern are caught far more often than flaky tests that show none: in the 5\% of tests each model finds most suspicious, Kev-4B's six-way head finds \XOneRecallMappedCueKev{} of the first group and \XOneRecallNothingVisibleKev{} of the second, and the gap holds under all three labelings for Kev-4B and every hosted model.`
  - Flaky tests whose code shows a listed pattern are caught far more often than flaky tests that show none: in the 5% of tests each model finds most suspicious, Kev-4B's six-way head finds 0.43 of the first group and 0.07 of the second, and the gap holds under all three labelings for Kev-4B and every hosted model.
- `Length alone shows a smaller gap in the same direction (\XOneRecallMappedCueLength{} against \XOneRecallNothingVisibleLength{}), so part of it may reflect test length, and the differences between flaky categories do not hold once the conflicting tests are left out.`
  - Length alone shows a smaller gap in the same direction (0.19 against 0.03), so part of it may reflect test length, and the differences between flaky categories do not hold once the conflicting tests are left out.

## X2: the cue lines deleted against random lines

- **Prediction:** deleting the cue lines lowers the probability of the labelled category more than deleting control lines, for every model.
- **Verdict:** the prediction holds for Jev, Clef-flash, Clef. Async wait drives most of it; on unordered collections the probability moves little.
- **Counts:** 120 tests qualified, 117 could be edited, 97 of them not read while the cue list was built (the primary arm). The original texts were asked again in the same session.

| Model | Original | Cue lines deleted | Other lines deleted | Difference | Holm p |
|---|---|---|---|---|---|
| Jev | 0.60 | 0.32 | 0.60 | -0.28 [-0.35, -0.21] | 0.001 |
| Clef-flash | 0.50 | 0.31 | 0.50 | -0.20 [-0.25, -0.14] | 0.001 |
| Clef | 0.48 | 0.31 | 0.50 | -0.18 [-0.25, -0.12] | 0.001 |

Probability of the labelled category, primary arm.

**For the final report** (macros, then with their values):

- `Deleting the lines that match the cue of a test's category changed the probability hosted models give that category by \XTwoJevPLabelUnreadAllDiff{} (Jev), \XTwoClefFlashPLabelUnreadAllDiff{} (Clef-flash) and \XTwoClefPLabelUnreadAllDiff{} (Clef), compared with deleting as many other lines.`
  - Deleting the lines that match the cue of a test's category changed the probability hosted models give that category by -0.281 (Jev), -0.197 (Clef-flash) and -0.183 (Clef), compared with deleting as many other lines.
- `With other lines deleted, the probabilities stay near those for the unchanged text (Jev \XTwoJevPLabelUnreadAllControl{} against \XTwoJevPLabelUnreadAllOriginal{}), so the drop comes with the matched lines and not with a shorter test; it is largest for async wait (Jev \XTwoJevPLabelUnreadAsyncWaitDiff{}).`
  - With other lines deleted, the probabilities stay near those for the unchanged text (Jev 0.601 against 0.598), so the drop comes with the matched lines and not with a shorter test; it is largest for async wait (Jev -0.474).

## X3: category names without the definitions

- **Prediction:** a small drop; most of the signal stays.
- **Verdict (raw macro-F1):** Jev undetermined; Clef-flash supported. A difference of 0.12 is the smallest that counts. Raw first-guess accuracy: Jev -0.106 (no difference shown); Clef-flash -0.098 (no difference shown).
- **Counts:** 276 flaky tests, with the calibration fitted on each fold's validation tests. The same question asked twice moved macro-F1 by at most 0.007.

| Model | Names only | With definitions | Difference | Verdict |
|---|---|---|---|---|
| Jev | 0.594 | 0.659 | -0.065 [-0.143, +0.015] | no difference shown |
| Clef-flash | 0.520 | 0.574 | -0.054 [-0.114, +0.043] | equivalent |

Flaky-only macro-F1, raw answers. Clef-flash's with-definitions answers were asked again in the same session.

**For the final report** (macros, then with their values):

- `Asking hosted models with the category names alone, without the one-line definitions, changed flaky-only macro-F1 by \XThreeClefFlashRawMacroFDiff{} for Clef-flash, which is equivalent within the smallest meaningful difference, and by \XThreeJevRawMacroFDiff{} for Jev.`
  - Asking hosted models with the category names alone, without the one-line definitions, changed flaky-only macro-F1 by -0.054 for Clef-flash, which is equivalent within the smallest meaningful difference, and by -0.065 for Jev.
- `For Jev the data can neither show a drop nor rule out a change of \XThreeJevRawMacroFDiffLo{}, so whether the definitions matter for it stays open.`
  - For Jev the data can neither show a drop nor rule out a change of -0.143, so whether the definitions matter for it stays open.
