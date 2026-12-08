# A20: near-duplicate tests across folds

Two scored tests are near duplicates when their model-input token sets have Jaccard similarity of at least 0.9 (`src/data/java.py::tokenize` of `model_input`). A pair in two folds puts one test in the other's training or validation data whenever either fold is the test fold. Counts at 0.8 and at 1.0 (identical token sets) are shown for context. Identical model inputs were already removed before the folds were built (ADR 0003), except conflicting-label groups, which share a fold.

## Counts per dataset

| Dataset | Tests | Pairs across folds, J ≥ 0.8 | J ≥ 0.9 | J = 1.0 | Tests in a pair across folds (J ≥ 0.9) | Pairs inside one fold, J ≥ 0.9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FlakeBench | 8,210 | 1,795 | 86 | 0 | 87 | 2,355 |
| IDoFT | 3,693 | 53 | 0 | 0 | 0 | 3,313 |
| ReproFlake | 941 | 13 | 0 | 0 | 0 | 1,590 |

## Pairs per fold pair (J ≥ 0.9)

Diagonal cells (`k-k`) are pairs inside one fold, for context.

| Dataset | 1-1 | 1-2 | 1-3 | 1-4 | 2-2 | 2-3 | 2-4 | 3-3 | 3-4 | 4-4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FlakeBench | 457 | 86 | 0 | 0 | 483 | 0 | 0 | 713 | 0 | 702 |
| IDoFT | 202 | 0 | 0 | 0 | 308 | 0 | 0 | 1,148 | 0 | 1,655 |
| ReproFlake | 587 | 0 | 0 | 0 | 916 | 0 | 0 | 44 | 0 | 43 |

## The pairs across folds (J ≥ 0.9)

- **FlakeBench:** 86 pairs over 87 tests; 86 share the binary label (0 flaky–flaky, 86 non-flaky–non-flaky); 86 have the same label including the cause; 0 have identical token sets. Split of the other test when each fold is tested (b/a): train/train 86. Tests in more than one pair: `fb-02510` (Tencent_Firestorm, fold 1, 13 distinct tokens) is in 86.

  | Projects | Pairs |
  | --- | ---: |
  | Tencent_Firestorm / apache_hive | 86 |

- **IDoFT:** none.

- **ReproFlake:** none.

Every pair is listed in `pairs.csv` (`across_folds` true), with both test ids, projects, labels, folds and token counts.

For context, the pairs across folds at J ≥ 0.8, by label:

| Dataset | Pairs | Same binary label | Flaky–flaky | Non-flaky–non-flaky | Same label (category or cause) |
| --- | ---: | ---: | ---: | ---: | ---: |
| FlakeBench | 1,795 | 1,795 | 0 | 1,795 | 1,795 |
| IDoFT | 53 | 53 | 53 | 0 | 53 |
| ReproFlake | 13 | 13 | 13 | 0 | 1 |

## One project per letter case

- **FlakeBench:** no project is spelled two ways.
- **IDoFT, `struts`:** `Struts` 11 (9 scored), `struts` 2 (2 scored). Scored tests in fold(s) [3] (one fold); every validation set takes all or none of it; bootstrap groups in the shared detection panel: ['struts'].
- **ReproFlake:** no project is spelled two ways.

The fold builder keys projects by `src/data/folds.py::project_key` (lower case). The bootstrap group builders do too: `src/pipeline.py:368`, `scripts/usefulness.py:203`, `scripts/per_category.py:130`, `scripts/category_transfer_score.py:100`, `scripts/two_level.py:742`, `scripts/context_score.py:574` (each line checked).

