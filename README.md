# Can Decision Models Detect and Categorize Flaky Tests from Test Code?

This repository holds the code, tests, frozen folds, saved predictions, results and supplement for the paper of the same name. Decision models answer a typed question with a probability in one forward pass. They claim to handle a new classification task with little task-specific training, and to give calibrated probabilities. The paper tests both claims on two flaky-test tasks, using only the test code: telling flaky from non-flaky tests (detection), and naming the cause of a known flaky test (categorization). The models compared are two fine-tuned decision models (Laya and Kev-4B), three zero-shot hosted decision models (Clef, Clef-flash and Jev) and two specialized classifiers (CodeBERT fine-tuned with cross-entropy, and with FlakyLens's focal-loss recipe). There are also two logistic-regression baselines: one on length features, and one on length features plus six hand-built surface features of the test code (how the snippet begins and ends).

- **Detection is weak for every model.** On FlakeBench, where 3.4% of tests are flaky, the best AUPRC is 0.161, against 0.034 for a random ranking. No model ranks better than the length-plus-surface-features baseline.
- **Categorization is where some decision models deliver.** Kev-4B and the three zero-shot models reach macro-F1 from 0.589 to 0.688, against a floor of 0.181, and the signal replicates on an independently built dataset.
- **The calibration claim does not hold.** Every model needs recalibration, and 0 of 30 model and calibration combinations stay calibrated when the flaky share moves.

The paper is [`paper/final_report.pdf`](paper/final_report.pdf). The supplement, with the full design, extended results and full tables, is [`paper/supplement.pdf`](paper/supplement.pdf).

## What each folder holds

| Folder | Contents |
|---|---|
| `src/` | Library code. `data/`: dataset loading, the model input (comments and test names removed), frozen folds, prevalence resampling. `features/`: the baselines' length and surface features. `models/`: CodeBERT, Laya, the hosted-model client. `calibration/`: temperature scaling, Platt, BCTS, prior correction. `eval/`: metrics and the bootstrap. `api/`: the hosted-model harness. `pipeline.py`: train, predict, calibrate on validation ids, evaluate. |
| `scripts/` | `run_model.py` (one training config) and one script per analysis; `reproduce_final.sh` is the one command below. |
| `tests/` | The test suite (pytest), on hand-built inputs and on the saved outputs. |
| `configs/` | One YAML file per trained model condition. |
| `data/processed/folds/` | The frozen folds: test ids only, with SHA-256 checksums checked on load. |
| `results/` | Every analysis's saved output, as JSON, Markdown and CSV. `results/runs/` holds each training run's predictions and metrics, and `results/hosted_zeroshot/` and similar folders hold the hosted models' saved answers. `results/final/` holds the paper's numbers (`numbers.tex`, one LaTeX macro per number, with each macro's source file and key in `numbers.json`), tables and figures. |
| `docs/` | `reproduction.md` (what each step needs, with measured times), `cues.md` (the frozen cue list), and `adr/` (design decisions: model input, calibration protocol, duplicates, name stripping, the RLCD fix, the prevalence metric). |
| `paper/` | The paper (`final_report.pdf`) and its supplement (`supplement.pdf`). |

## Install

The analyses ran on WSL2 Ubuntu with Python 3.11. `requirements.txt` pins every package as used. A CPU build of torch is enough for the one command and the tests; training needs the CUDA build.

```bash
uv venv --python 3.11 ~/.venvs/flakycal && source ~/.venvs/flakycal/bin/activate
uv pip install "torch==2.14.1" --index-url https://download.pytorch.org/whl/cu130   # or .../whl/cpu
uv pip install -r requirements.txt
export USE_TF=0 HF_HUB_OFFLINE=1     # Laya can hang on load if TensorFlow is importable; do not install it
```

## Get the datasets

The raw datasets are not redistributed. The repository holds only test ids, labels, predictions and results. Fetch the datasets into `data/raw/` at the versions used:

1. **FlakeBench**, from FlakyLens at commit `ec87cc2`:

   ```bash
   git clone https://github.com/UT-SE-Research/FlakyLens.git data/raw/flakebench/FlakyLens
   git -C data/raw/flakebench/FlakyLens checkout ec87cc2
   ```

2. **The IDoFT binary subset** built by Flakify, from FlakyXbert at commit `f7b7b27`:

   ```bash
   git clone https://github.com/seer-lab/FlakyXbert.git data/raw/idoft/FlakyXbert
   git -C data/raw/idoft/FlakyXbert checkout f7b7b27
   ```

3. **ReproFlake** (<https://sites.google.com/view/reproflakedataset>). ReproFlake ships project sources, not test methods, so each test method is cut out of its class file at the recorded flaky commit:
   1. Put ReproFlake's metadata (`test_config.csv` and the `research-data/` info files, from the repository its website links) in `data/raw/reproflake/meta/`.
   2. Download `CURATOR-671.zip` from ReproFlake's Zenodo record <https://doi.org/10.5281/zenodo.18474558> into `data/raw/reproflake/zips/`. That one test's commit is in no public repository.
   3. Run `python scripts/reproflake_tests.py extract`. It reads the committed manifest (`results/reproflake/tests/manifest.csv`), fetches each class file from GitHub with partial clones under `data/external/` (about 2.3 GB), and writes `data/processed/reproflake/tests.jsonl`.

Clone from WSL or Linux: Windows git fails on the datasets' long paths. After deduplication the folds hold 8,210 FlakeBench tests (276 flaky), 3,693 IDoFT tests (3,128 flaky) and 941 ReproFlake tests.

## The one command

From a git clone of this repository, with the datasets in place:

```bash
bash scripts/reproduce_final.sh
```

It regenerates every number, table and figure in the paper from the saved outputs in about 5 minutes on a CPU, using under 0.5 GB of memory. It then stops with an error unless every file under `results/` comes back byte for byte. It trains nothing, calls no hosted model and needs no network. It needs the git history only for its final byte check.

Every number the paper cites is a macro in `results/final/numbers.tex`. `docs/reproduction.md` lists each step's time and memory, and which upstream analyses need a GPU, a hosted model or the network.

## Tests

```bash
python -m pytest -q          # 30 to 40 minutes on a CPU, about 2 GB of memory
```

The suite was checked by mutation testing (`results/mutation/`, `results/mutation_public/`). On the tests this repository ships, it catches 91.7% of 1,141 mutants. With the fold-rebuild tests, which need inputs that are not published, it catches 93.4%.

## Rerunning the experiments

These steps are not needed to check the paper's numbers.

- **Training** (GPU) writes the predictions in `results/runs/`. One config, one seed: `python scripts/run_model.py configs/laya512_rlcd_advnone.yaml --folds 1 2 3 4 --seed 43`. Training is not bit-reproducible: rerunning a config and seed moves pooled AUPRC by up to about 0.03.
- **Kev-4B** trains in Kev's own environment (Python 3.13, torch 2.8.0, from Kev's lockfile), after its records are built with `scripts/kev_data.py` and `scripts/kev_lengths.py --truncate`. `scripts/kev_run_4bit.py` trains and scores one fold.

  ```bash
  git clone https://github.com/jaredpalmer/kev.git ~/src/kev && git -C ~/src/kev checkout 84847f0
  cd ~/src/kev && UV_PROJECT_ENVIRONMENT=~/.venvs/kev uv sync --frozen
  ```

- **Hosted models** (Clef, Clef-flash, Jev) are replayed from their saved answers. A live rerun needs API keys in `.env` (template `.env.example`) and costs money. The hosted models can change, so a live rerun may not reproduce the saved answers. The saved answers keep the fields the analyses read; cost, token and timing fields are left out.

## Hardware

Training and scoring ran on a 12 GB NVIDIA GeForce RTX 5070 Ti Laptop GPU under WSL2 Ubuntu. Per fold, Laya-512 takes about 7 to 15 minutes and Kev-4B up to about an hour. `docs/reproduction.md` gives the measured GPU hours per run family. Laya at 8,192 tokens and Kev-4B scoring need nearly all of the 12 GB.

## Rules every run follows

- **One model input.** Models see only `src/data/inputs.py::model_input`: the test code, tokenized and laid out deterministically, with comments and test names removed (ADR 0001, 0004).
- **Frozen folds.** Four project-disjoint folds per dataset, with a project-disjoint validation set inside each training portion, deduplicated on model input (ADR 0003). The fold files are checksum-checked on load and never regenerated. IDoFT results are never pooled with FlakeBench.
- **Calibration on validation ids only.** `src/calibration/posthoc.py` raises an error on any overlap with test ids (ADR 0002).
- **When a difference counts.** Comparisons use a project-clustered paired bootstrap with a fixed decision rule, described in the paper and the supplement.

## License

The code (`src/`, `scripts/`, `tests/`, `configs/`) is under the MIT License, in [`LICENSE`](LICENSE). The results, documentation, fold files, paper and supplement (`results/`, `docs/`, `data/processed/folds/`, `paper/`) are under the Creative Commons Attribution 4.0 International License (CC BY 4.0), in [`LICENSE-CC-BY-4.0`](LICENSE-CC-BY-4.0).

The datasets the code reads are not part of this repository and keep their own terms. FlakyFix's fix-category labels in `results/fix_categories/mapping.csv` are the FlakyFix authors' work, redistributed under CC BY 4.0 from its replication package (<https://doi.org/10.6084/m9.figshare.22756685>).
