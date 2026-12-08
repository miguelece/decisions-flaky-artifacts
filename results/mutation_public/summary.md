# The public mutation score (H)

`python scripts/mutation_public.py`. The same mutants and test selection, run twice:
- **Full suite:** the working repository's tests (F3's final run, `results/mutation/mutation.json`).
- **Public suite:** a clone of the curated repository with the README's data only: no hosted answers, no pilot fold, no ReproFlake extraction, no CUDA (`results/mutation_public/mutation_public.json`).

| Module | Mutants tested | Full suite: detected | Score | Public suite: detected | Score |
|---|---:|---:|---:|---:|---:|
| `src/eval/metrics.py` | 371 | 364 | 98.1% | 364 | 98.1% |
| `src/eval/bootstrap.py` | 52 | 52 | 100.0% | 52 | 100.0% |
| `src/calibration/posthoc.py` | 194 | 184 | 94.8% | 184 | 94.8% |
| `src/calibration/temperature.py` | 89 | 75 | 84.3% | 75 | 84.3% |
| `src/data/folds.py` | 435 | 391 | 89.9% | 371 | 85.3% |
| **All five** | 1,141 | 1,066 | 93.4% | 1,046 | 91.7% |

The 20 mutants only the full suite detects, by the test F3 wrote for their function:
- 2: `tests/test_folds.py::test_rebuilding_from_the_raw_data_reproduces_the_frozen_file`, which needs the unpublished pilot fold.
- 18: `tests/test_reproflake_folds.py::test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file`, which needs ReproFlake's extracted tests (the README's metadata download and `reproflake_tests.py extract`, 2.3 GB).

With ReproFlake's extraction present, these attributions imply 1,064 of 1,141 (93.3%); inferred, not measured.
