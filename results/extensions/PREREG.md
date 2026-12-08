# Pre-registration: why the results came out this way (X1, X2, X3) and two label-conflict counts (L11)

**Status:** committed before any score was computed and before any request was sent to a hosted model (the project decisions of 2026-12-04; approval and three choices on 2026-12-03, listed in §6). Nothing here is retrained, and the cue list `cues-v1` is unchanged.

**What was looked at first.** An input probe counted tests and lines (the sizes below). It read no model score. Values of IDoFT's category and status columns were listed over the whole IDoFT map, not over L11's 126 tests.

## 0. Shared rules

- **Decision rule** (`scripts/decision_rule.py`): project-clustered bootstrap at 10,000 resamples with the published draws. Fine-tuned models use the two-level interval (projects and seeds), and all three seeds' own intervals must agree. Hosted models use one interval. A verdict that changes between replicates is marked † (not stable) and is not stated as holding.
- **Holm** runs over one family per task, named in each section. A cell counts only if its Holm-adjusted p is below 0.05 as well.
- **No effect** is claimed only through an equivalence test (90% interval inside the threshold). Thresholds (A14): FlakeBench macro-F1 0.12, top-1 accuracy 0.11. Where no threshold exists, the wording is "no difference shown".
- **Inputs:** every text goes through `src/data/inputs.py::model_input`. Cues come from `cues()` in `scripts/examples.py`, checked against tag `cues-v1` by `scripts/cue_validation.py::check_frozen`. The surface features are not used anywhere.
- All three analyses were chosen after the main results were known; each gets an A21 row.

## 1. X1: are flaky tests whose cause plausibly sits outside the test detected worse?

**Already known, so X1 is not blind.** F5's tally of FlakeBench detection examples showed "nothing visible in the test" for 0 of the 31 flaky tests every strong model caught and for 33 of the 95 that no model caught. The per-category detection rates have not been computed.

**Data.** Saved detection scores: Kev-4B six-way head (seeds 42–44), Jev, Clef and Clef-flash (six-way P(flaky)), and length-only as the control. Three labellings, as in L9.

| Labelling | Flaky tests | Async wait | Concurrency | Time | Unordered | Test order | Mapped cue | Nothing visible | Other cues only |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Published | 276 | 76 | 37 | 33 | 40 | 90 | 161 | 92 | 23 |
| Flaky wins | 359 | 76 | 37 | 33 | 40 | 90 | 177 | 135 | 47 |
| Conflicts left out | 229 | 76 | 37 | 33 | 40 | 43 | 156 | 55 | 18 |

- The 83 tests that only "flaky wins" makes flaky carry no FlakeBench category, so they enter the cue split and not the category rows.
- "Mapped cue" means at least one of C2's four mapped cues (sleep or wait, clock or date, hash-based iteration, threads). Tests with only static-state or network/file cues are in neither side of the cue split.

**Metrics.** Recall at the top 5%: the share of a subgroup's tests among the 5% of all tests with the highest score, ties counted in proportion (F6's budget). Beside it, AUPRC of the subgroup against all non-flaky tests, averaged over the test folds that hold the subgroup. AUPRC depends on subgroup size, so it is reported but never compared across subgroups.

**Prediction.** Test order dependency and "nothing visible" tests are detected worst; async wait and time best.

**Rule.** Five gaps in recall: each other category minus test order dependency (4), and mapped cue minus nothing visible (1). A gap counts only if, under all three labellings, it is above zero with the decision rule and Holm (family: 5 gaps × Kev-4B and the three hosted models = 20 cells per labelling) for Kev-4B's six-way head and for at least two hosted models. Length-only's gaps are reported as the control and are outside the family: if length-only shows the same gap (its interval above zero under the published labels), the text says the gap may come from length.

**Outcome sentences fixed now.** If every gap counts: detection works better where a listed cause is visible in the test. If some count: name them. If none: where the cause sits does not explain weak detection in this data.

## 2. X2: do the hosted models use the visible pattern when naming the cause?

**Sample.** FlakeBench flaky tests whose labelled category has its mapped cue in the model input: 120 tests (async wait 59, unordered collections 23, concurrency 19, time 19). Edits are made on the model-input text by `scripts/cue_deletion_variants.py`:
- **cue deleted:** every body line touched by a match of the mapped cue's pattern;
- **control:** the same number of body lines, drawn with a fixed seed (20261204) from lines that match no cue pattern and hold more than punctuation (the plan says "non-cue, non-signature lines"; punctuation-only lines are excluded so that the control removes real code).
- The signature is never edited. A test is dropped, and counted, when the cue also sits outside the body, nothing would be left of the body, or too few control lines exist. The probe keeps 117 (2 had too few control lines, 1 has no method body). Median deletion: 1 line.
- Each edited text is sent as a record's code through `model_input`; all 120 original texts come back unchanged by that route.

**Arms.** Primary: the 97 kept tests not read while the cue list was built (async wait 47, unordered collections 19, time 18, concurrency 13). Beside it: all 117.

**Models:** Jev, Clef-flash and Clef. Same six-way question, settings and parsing as the original run. Each variant is saved in its own folder (`x2/cue/`, `x2/control/`). A fixed 30-test subset is asked the original text again (`x2/rerun/`) to measure run-to-run drift; it decides nothing, because (cue) and (control) are asked in the same session.

**Metrics,** paired per test, cue deleted minus control deleted: P(labelled category) as returned (primary), and top-1 accuracy over the flaky categories (F6's rule, ties counted in proportion). Per category where n ≥ 20. The original (unedited) values are shown beside them.

**Prediction.** Deleting the cue lines lowers P(labelled category) more than deleting control lines, for every model.

**Rule.** For each model, the effect counts if its interval is below zero and its Holm-adjusted p is below 0.05 (family: 3 models × 2 metrics = 6 cells on the primary arm). A model without an effect gets an equivalence test on top-1 (±0.11); P(labelled category) has no threshold, so the wording is "no difference shown". The prediction is supported only if it holds for every model. Wording: "removing the matched lines lowered…", never that a model relies on them. Hosted models only.

## 3. X3: do the category definitions drive zero-shot categorization?

**What.** Jev and Clef-flash answer the six-way question with the category names only. The instruction text is unchanged. The definitions are sent as empty strings; if either model refuses that on the 20 smoke-test tests, both get the category's name as its definition instead. Compared with the saved answers given with definitions.

**Sample.** The 276 flaky tests carry the metrics. BCTS is fitted per fold on that fold's validation tests, so the names-only question is also asked of every validation test: 4,211 tests per model (project decision, 2026-12-03).

**Stale answers.** The smoke test before the run is compared with the saved October one. If a model's version string changed, or Clef-flash's answers moved by more than 0.01 on any smoke test (Jev's move by up to 0.16 between runs of one day), that model's with-definitions answers are asked again for the same 4,211 tests and the fresh ones are used.

**Metrics,** names-only minus with-definitions, paired: flaky-only macro-F1 and top-1 accuracy, raw (primary) and after BCTS (`fix_absent`), with BCTS refitted inside each resample.

**Prediction.** A small drop; most of the signal stays.

**Rule.** A difference counts (meaningful) if its interval excludes zero, its Holm-adjusted p is below 0.05 (family: 2 models × 2 metrics × 2 methods = 8 cells) and it exceeds A14's threshold. Otherwise an equivalence test: equivalent, or "no difference shown". The prediction is supported for a model if its raw macro-F1 is equivalent within ±0.12, refuted by a meaningful drop, and undetermined otherwise.

## 4. L11: two counts for the label-conflicts paragraph

Base: the 126 FlakeBench tests IDoFT labels flaky (`label_noise.py::noise_sets`), joined through `results/context/idoft_rows.csv` (IDoFT's `pr-data.csv` at `4903dc9`), over every flaky IDoFT row with the same model input.
- **N:** tests where a joined row's category includes OD, OD-Vic, OD-Brit or ID. **M:** tests where a joined row's status is Accepted, DeveloperFixed or InspiredAFix.
- **Pairs:** of the 47 pairs with both labels, those whose flaky test FlakeBench labels "test order dependency".
- Expected: close to the 2026-12-04 recheck (116 and 91 of its 124); any gap is explained, not tuned away. No rule decides anything here.

## 5. Checks the scripts must pass

- The published recall and AUPRC of each model reproduce their saved values before any subgroup is reported. The saved with-definitions answers reproduce the published macro-F1 and top-1.
- Scripts have tests with planted mutants; outputs are scanned for confidential terms.

## 6. Budget and the project's choices (2026-12-03)

- API spend is capped at $5 across every folder of this work. Estimate: X3 about $0.26, X2 and the smoke tests a few cents; up to $0.27 more if stale answers are asked again.
- Smoke tests run before and after (labels `x_before`, `x_after`). Model versions are logged.
- the project chose: start on commit of this file, without a separate signature; ask X3's question of the validation tests too; keep raw answers under `results/extensions/`. They are never public: the curation leaves out every `.jsonl`.
