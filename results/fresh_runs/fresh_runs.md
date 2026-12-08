# A30: a fresh model per fold

475 saved fold-seeds in 48 run sets (CodeBERT 186, Laya 181, Kev 108). No GPU: manifests, git history, the training code and the local model cache.

## Training code

| Where | Builds inside the call | Present |
|---|---|---|
| `src/models/codebert.py::train` | `AutoModelForSequenceClassification.from_pretrained`, `torch.optim.AdamW` | yes |
| `src/pipeline.py::run_laya` | `L.laya_model_dir`, `L.load_model`, `L.make_optimizer` | yes |
| `src/models/laya_rlcd.py::make_optimizer` | `torch.optim.AdamW` | yes |

- Laya's pin (`LAYA_REVISION`) at each of the 4 commits of its loader: 7b928d8 (constant).
- Commits that ever added a resume or checkpoint-load path to `src/` or `scripts/run_model.py`: 0.
- Local cache (offline loading reads only these): laya 7b928d8; codebert 3b0952f, 99d7ef8 (refs/main 3b0952f); kev c1b3758; kev_base 1001bb4 (refs/main 1001bb4).

## Per run set

| Run set | Family | Fold-seeds | Start pinned | Own paths, fold and seed | First-epoch loss at a fresh start | Separate processes |
|---|---|---|---|---|---|---|
| codebert_ce | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_balanced | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_idoft | CodeBERT | 4 | 0/4 | 4/4 | 4/4 | no |
| codebert_ce_idoft_comments | CodeBERT | 4 | 0/4 | 4/4 | 4/4 | no |
| codebert_ce_idoft_comments_p20 | CodeBERT | 1 | 0/1 | 1/1 | 1/1 | no |
| codebert_ce_idoft_p20 | CodeBERT | 1 | 0/1 | 1/1 | 1/1 | no |
| codebert_ce_idoft_xfb | CodeBERT | 4 | 0/4 | 4/4 | 4/4 | no |
| codebert_ce_reproflake | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_reproflake_xfb | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_saved | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_sixway | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ce_sixway_xrf | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_focal_flakebench | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_focal_flakebench_sixway | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_focal_idoft_xfb | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_focal_reproflake | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_focal_reproflake_xfb | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ls | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ls_p20 | CodeBERT | 1 | 0/1 | 1/1 | 1/1 | no |
| codebert_ls_sixway | CodeBERT | 12 | 0/12 | 12/12 | 12/12 | no |
| codebert_ls_sixway_p20 | CodeBERT | 3 | 0/3 | 3/3 | 3/3 | no |
| kev4b | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_balanced | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_idoft_context | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_idoft_xfb | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_reproflake | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_reproflake_context | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_reproflake_on_flakebench | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_sixway | Kev | 12 | 12/12 | 12/12 | — | yes |
| kev4b_sixway_on_reproflake | Kev | 12 | 12/12 | 12/12 | — | yes |
| laya1024_rlcd_advnone | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_idoft | Laya | 4 | 4/4 | 4/4 | 4/4 | no |
| laya512_ce_idoft_xfb | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_reproflake | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_reproflake_xfb | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_sixway | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_sixway_xrf | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_ce_weighted | Laya | 1 | 1/1 | 1/1 | 1/1 | no |
| laya512_rlcd_advnone | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_rlcd_advnone_idoft | Laya | 4 | 4/4 | 4/4 | 4/4 | no |
| laya512_rlcd_advnone_idoft_comments | Laya | 4 | 4/4 | 4/4 | 4/4 | no |
| laya512_rlcd_advnone_idoft_xfb | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_rlcd_advnone_reproflake | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_rlcd_advnone_reproflake_xfb | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_rlcd_advnone_sixway | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya512_rlcd_advnone_sixway_xrf | Laya | 12 | 12/12 | 12/12 | 12/12 | no |
| laya8192_rlcd_advnone | Laya | 12 | 12/12 | 12/12 | 12/12 | no |

## Not verifiable from the saved records

- **process**, 367 fold-seeds in 39 sets: folds trained one after another in one run_model.py process
- **start**, 186 fold-seeds in 21 sets: revision neither recorded nor pinned in code; offline loading reads only the cache, which holds main 3b0952f, refs/pr/9 99d7ef8
