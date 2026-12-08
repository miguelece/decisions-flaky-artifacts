"""The earlier hand-made mutation checks, kept as tests.

Each mutant is one edit (or a pair that only makes sense together) to one file. `test_mutant_is_killed` runs the
tests the original check ran in a child pytest with `mutant_plugin` applying the edit at import, and requires
that they fail (exit code 1, at least one failure, no collection or setup error); the child runs go `WORKERS` at a
time, each with its own `--basetemp`. `test_targeted_tests_pass_unmutated` runs the same tests without any edit.
`origin` names the analysis the hand-made check was written for (one of `ORIGINS`); `kept` says whether the
original mutation text survives (`archived`: the original mutation scripts were kept, and their edits are copied
verbatim) or was rebuilt from a one-line description of the check (`rebuilt`: the original scripts were not kept).
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from mutant_plugin import mutated_source

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
T = "tests/"
ORIGINS = ("the hosted zero-shot run", "the category metrics", "the token-capped prediction fix", "the Kev metrics",
           "the prevalence analysis", "the IDoFT -> FlakeBench transfer", "the balanced-subsample training",
           "the decision analysis", "the ReproFlake test methods", "the ReproFlake folds",
           "the ReproFlake baselines")

MUTANTS = [
    # ---- hosted zero-shot run (full-pass script)
    dict(id="hosted_idoft_asked_sixway", origin="the hosted zero-shot run", kept="rebuilt",
         path="scripts/hosted_zeroshot.py",
         what="IDoFT also asked the six-way question",
         edits=[('"idoft": ("flaky",)}', '"idoft": ("flaky", "category")}')], tests=[T + "test_hosted_zeroshot.py"]),
    dict(id="hosted_full_spend_per_model", origin="the hosted zero-shot run", kept="rebuilt",
         path="scripts/hosted_zeroshot.py",
         what="each model gets the whole $25 instead of a third",
         edits=[("PER_MODEL_CAP = SPEND_CAP_USD / len(MODELS)", "PER_MODEL_CAP = SPEND_CAP_USD")],
         tests=[T + "test_hosted_zeroshot.py"]),
    dict(id="hosted_dryrun_limit_ignored", origin="the hosted zero-shot run", kept="rebuilt",
         path="scripts/hosted_zeroshot.py",
         what="the dry-run limit is ignored", edits=[("recs[:limit] if limit else recs", "recs")],
         tests=[T + "test_hosted_zeroshot.py"]),
    # ---- category metrics
    dict(id="metrics_nonflaky_as_category", origin="the category metrics", kept="rebuilt", path="src/eval/metrics.py",
         what="per-category AUPRC counts non-flaky as a category",
         edits=[("        if c == nonflaky:\n            continue\n", "")], tests=[T + "test_metrics.py"]),
    dict(id="metrics_argmax_all_columns", origin="the category metrics", kept="rebuilt", path="src/eval/metrics.py",
         what="flaky-only macro-F1 takes the argmax over all columns, non-flaky included",
         edits=[("pred = probs[keep][:, cols].argmax(1)", "pred = probs[keep].argmax(1)")],
         tests=[T + "test_metrics.py"]),
    dict(id="metrics_category_vs_nonflaky_only", origin="the category metrics", kept="rebuilt",
         path="src/eval/metrics.py", what="per-category AUPRC scored against non-flaky tests only",
         edits=[("        pos = (y == c).astype(int)\n",
                 "        m = (y == c) | (y == nonflaky)\n        pos = (y[m] == c).astype(int)\n"),
                ("float(average_precision_score(pos, probs[:, i]))", "float(average_precision_score(pos, probs[m, i]))")],
         tests=[T + "test_metrics.py"]),
    # ---- token-capped prediction fix
    dict(id="laya_prediction_order_not_restored", origin="the token-capped prediction fix", kept="rebuilt",
         path="src/models/laya_rlcd.py", what="capped prediction returns logits in batch order, not input order",
         edits=[("    out = torch.empty(len(items), n_options)\n",
                 "    out = torch.empty(len(items), n_options)\n    pos = 0\n"),
                ("        out[idx] = logits.float()[:, :n_options].cpu()\n",
                 "        out[pos:pos + len(idx)] = logits.float()[:, :n_options].cpu(); pos += len(idx)\n")],
         tests=[T + "test_training_pieces.py"]),
    dict(id="laya_token_cap_ignored", origin="the token-capped prediction fix", kept="rebuilt",
         path="src/models/laya_rlcd.py",
         what="prediction batches ignore the padded-token cap",
         edits=[('if cur and (len(cur) == batch_size or (len(cur) + 1) * len(items[i]["ids"]) > max_tokens):',
                 "if cur and len(cur) == batch_size:")], tests=[T + "test_training_pieces.py"]),
    # ---- Kev metrics
    dict(id="kev_label_check_off", origin="the Kev metrics", kept="rebuilt", path="scripts/kev_metrics.py",
         what="a prediction label that disagrees with the target is accepted",
         edits=[("    if bad:\n        raise ValueError", "    if False:\n        raise ValueError")],
         tests=[T + "test_kev_metrics.py"]),
    dict(id="kev_completeness_check_off", origin="the Kev metrics", kept="rebuilt", path="scripts/kev_metrics.py",
         what="a run without train_info.json counts as finished",
         edits=[('return (d / "train_info.json").exists() and (d / "predictions_test.jsonl").exists()',
                 'return (d / "predictions_test.jsonl").exists()')], tests=[T + "test_kev_metrics.py"]),
    # ---- prevalence analysis
    dict(id="prevalence_em_not_per_draw", origin="the prevalence analysis", kept="archived",
         path="scripts/prevalence.py",
         what="EM not applied per draw", edits=[('ps["cal_em"] = np.concatenate(em)', 'ps["cal_em"] = ps["cal"]')],
         tests=[T + "test_prevalence.py"]),
    dict(id="prevalence_robustness_lowest_share", origin="the prevalence analysis", kept="archived",
         path="scripts/prevalence.py",
         what="robustness check against the lowest share", edits=[("top = max(shares)", "top = min(shares)")],
         tests=[T + "test_prevalence.py"]),
    dict(id="prevalence_flaky_only_ece_all_tests", origin="the prevalence analysis", kept="archived",
         path="scripts/prevalence.py",
         what="flaky-only ECE over all tests",
         edits=[('"flaky_only_ece": ece(p[flaky], y[flaky])', '"flaky_only_ece": ece(p, y)')],
         tests=[T + "test_prevalence.py"]),
    dict(id="prevalence_unfinished_seed_scored", origin="the prevalence analysis", kept="archived",
         path="scripts/prevalence.py",
         what="an unfinished seed is scored", edits=[("if not laya_sweeps.complete(run, seed):", "if False:")],
         tests=[T + "test_prevalence.py"]),
    # ---- IDoFT -> FlakeBench transfer
    dict(id="transfer_identical_inputs_kept", origin="the IDoFT -> FlakeBench transfer", kept="archived",
         path="scripts/idoft_transfer.py",
         what="the primary set keeps identical-input tests",
         edits=[('if repo_key(r) not in shared and r["test_id"] not in same_input]', "if repo_key(r) not in shared]")],
         tests=[T + "test_idoft_transfer.py"]),
    dict(id="transfer_flaky_column_swapped", origin="the IDoFT -> FlakeBench transfer", kept="archived",
         path="scripts/idoft_transfer.py",
         what="the non-flaky column read as P(flaky)",
         edits=[("probs[m][:, 1] for m in METHODS", "probs[m][:, 0] for m in METHODS")],
         tests=[T + "test_idoft_transfer.py"]),
    dict(id="transfer_em_prior_wrong_class", origin="the IDoFT -> FlakeBench transfer", kept="archived",
         path="scripts/idoft_transfer.py",
         what="EM prior of the wrong class",
         edits=[('i["platt_em"]["em"]["estimated_prior"][1] for i in infos]))',
                 'i["platt_em"]["em"]["estimated_prior"][0] for i in infos]))')], tests=[T + "test_idoft_transfer.py"]),
    dict(id="transfer_unfinished_seed_scored", origin="the IDoFT -> FlakeBench transfer", kept="archived",
         path="scripts/idoft_transfer.py",
         what="an unfinished seed is scored",
         edits=[('for f in ("metrics.json", "predictions_extra_flakebench.jsonl"))',
                 'for f in ("predictions_extra_flakebench.jsonl",))')], tests=[T + "test_idoft_transfer.py"]),
    # ---- balanced subsample
    dict(id="balanced_training_rows_ignore_subsample", origin="the balanced-subsample training", kept="archived",
         path="src/pipeline.py", what="training rows ignore the subsample",
         edits=[('    if cfg.get("train_subsample") == "balanced":', "    if False:")],
         tests=[T + "test_resample.py", T + "test_pipeline.py", T + "test_kev_run.py"]),
    dict(id="balanced_nonflaky_with_replacement", origin="the balanced-subsample training", kept="archived",
         path="src/data/resample.py", what="non-flaky tests drawn with replacement",
         edits=[("rng.choice(nonflaky, len(flaky), replace=False)", "rng.choice(nonflaky, len(flaky), replace=True)")],
         tests=[T + "test_resample.py", T + "test_pipeline.py", T + "test_kev_run.py"]),
    dict(id="balanced_kev_balanced_rebuilt", origin="the balanced-subsample training", kept="archived",
         path="scripts/kev_data.py", what="Kev's balanced file rebuilt instead of copied",
         edits=[('        by_id = {json.loads(x)["_meta"]["id"]: x for x in lines}\n',
                 '        by_id = {json.loads(x)["_meta"]["id"]: x for x in lines}\n'
                 '        by_id_rec = {r["test_id"]: r for r in fold_splits(k, dataset)["train"]}\n'),
                ('by_id[t] + "\\n" for t in keep',
                 'json.dumps(kev_record(by_id_rec[t], task), ensure_ascii=False) + "\\n" for t in keep')],
         tests=[T + "test_resample.py", T + "test_pipeline.py", T + "test_kev_run.py"]),
    dict(id="balanced_kev_runner_ignores_subsample", origin="the balanced-subsample training", kept="archived",
         path="scripts/kev_run_4bit.py", what="the Kev runner ignores the subsample",
         edits=[('    if train_subsample == "balanced":', "    if False:")],
         tests=[T + "test_resample.py", T + "test_pipeline.py", T + "test_kev_run.py"]),
    # ---- decision analysis
    dict(id="decisions_cost_threshold_one_half", origin="the decision analysis", kept="rebuilt",
         path="scripts/decisions.py",
         what="cost-minimising label at 0.5 instead of C / (C + 1)",
         edits=[("flag = p > ratio / (ratio + 1)", "flag = p > 0.5")], tests=[T + "test_decisions.py"]),
    dict(id="decisions_label_rule_inverted", origin="the decision analysis", kept="rebuilt",
         path="scripts/decisions.py",
         what="selective label flaky below 0.5", edits=[("pred = (p >= 0.5).astype(int)", "pred = (p < 0.5).astype(int)")],
         tests=[T + "test_decisions.py"]),
    # ---- ReproFlake test methods
    dict(id="reproflake_tests_annotation_rule_off", origin="the ReproFlake test methods", kept="rebuilt",
         path="scripts/reproflake_tests.py",
         what="annotated declarations no longer preferred",
         edits=[('annotated = [d for d in decls if "@" in d["header"]]', "annotated = []")],
         tests=[T + "test_reproflake_tests.py"]),
    dict(id="reproflake_tests_module_preference_off", origin="the ReproFlake test methods", kept="rebuilt",
         path="scripts/reproflake_tests.py",
         what="class files outside the module not demoted", edits=[("        hits = inside or hits\n", "")],
         tests=[T + "test_reproflake_tests.py"]),
    dict(id="reproflake_tests_brittle_not_od", origin="the ReproFlake test methods", kept="rebuilt",
         path="scripts/reproflake_tests.py",
         what="ReproFlake's `britle` tests not mapped to OD", edits=[('"britle": "OD", ', "")],
         tests=[T + "test_reproflake_tests.py"]),
    dict(id="reproflake_tests_extends_ignores_imports", origin="the ReproFlake test methods", kept="rebuilt",
         path="scripts/reproflake_tests.py",
         what="an extended class resolved by package only, imports ignored",
         edits=[('return imports.get(name, f"{pkg}.{name}" if pkg else name)', 'return f"{pkg}.{name}" if pkg else name')],
         tests=[T + "test_reproflake_tests.py"]),
    dict(id="reproflake_tests_brackets_kept", origin="the ReproFlake test methods", kept="rebuilt",
         path="scripts/reproflake_tests.py",
         what="parameterized names looked up with their brackets",
         edits=[("return cls, m.group(1), m.group(2)", 'return cls, method, ""')], tests=[T + "test_reproflake_tests.py"]),
    # ---- ReproFlake folds
    dict(id="reproflake_folds_validation_guard_off", origin="the ReproFlake folds", kept="rebuilt",
         path="src/data/folds.py",
         what="a cluster holding most of a category may go to validation",
         edits=[("allowed = [c for c in cands if not np.any((pool[1:] > 0) & (vec[c][1:] > max_category_share * pool[1:]))]",
                 "allowed = cands")], tests=[T + "test_reproflake_folds.py"]),
    dict(id="reproflake_folds_category_blind_cost", origin="the ReproFlake folds", kept="rebuilt",
         path="src/data/folds.py",
         what="the fold cost sees test counts only, not categories",
         edits=[("return float(np.sum(((counts / t - 1) ** 2)[:, targets > 0]))",
                 "return float(np.sum(((counts / t - 1) ** 2)[:, :1]))")], tests=[T + "test_reproflake_folds.py"]),
    dict(id="reproflake_folds_dedupe_wrong_field", origin="the ReproFlake folds", kept="rebuilt",
         path="scripts/reproflake_folds.py",
         what="duplicates grouped by project instead of category",
         edits=[('deduplicate(records, texts, label="category")', 'deduplicate(records, texts, label="project")')],
         tests=[T + "test_reproflake_folds.py"]),
    dict(id="reproflake_folds_validation_from_test_fold", origin="the ReproFlake folds", kept="rebuilt",
         path="scripts/reproflake_folds.py",
         what="validation drawn from the test fold's projects too",
         edits=[("train_clusters = [c for c, f in test_fold.items() if f != k]", "train_clusters = list(test_fold)"),
                ("val_ids = sorted(t for t in fold_of if fold_of[t] != k and cluster_of", "val_ids = sorted(t for t in fold_of if cluster_of")],
         tests=[T + "test_reproflake_folds.py"]),
    # ---- ReproFlake baselines
    dict(id="reproflake_baselines_probability_columns_by_position", origin="the ReproFlake baselines", kept="rebuilt",
         path="scripts/reproflake_baselines.py", what="probability columns read by position",
         edits=[("P[:, clf.classes_] = clf.predict_proba(", "P[:, :len(clf.classes_)] = clf.predict_proba(")],
         tests=[T + "test_reproflake_baselines.py"]),
    dict(id="reproflake_baselines_three_way_keeps_nio", origin="the ReproFlake baselines", kept="rebuilt",
         path="scripts/reproflake_baselines.py",
         what="the three-way score keeps NIO",
         edits=[('three = flaky_only_macro_f1(P, y_lab, CATEGORIES, nonflaky="NIO", folds=fold)',
                 "three = flaky_only_macro_f1(P, y_lab, CATEGORIES, nonflaky=NONE, folds=fold)")],
         tests=[T + "test_reproflake_baselines.py"]),
]
IDS = [m["id"] for m in MUTANTS]


WORKERS = min(8, os.cpu_count() or 1)


def child_pytest(tests, basetemp, mutant=None):
    """Run `tests` in a child pytest from the repository root; with `mutant`, under the plugin. (exit code, summary)."""
    env = {**os.environ, "USE_TF": "0", "HF_HUB_OFFLINE": "1", "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep)}
    env.pop("MUTANT_SPEC", None)
    args = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "-W", "ignore",
            f"--basetemp={basetemp}", *tests]
    if mutant is not None:
        env["MUTANT_SPEC"] = json.dumps({"path": mutant["path"], "edits": mutant["edits"]})
        args[4:4] = ["-p", "mutant_plugin"]
    out = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=1200)
    lines = [l for l in out.stdout.strip().splitlines() if l.strip()]
    return out.returncode, lines[-1] if lines else out.stderr.strip()[-500:]


@pytest.fixture(scope="module")
def kills(request, tmp_path_factory):
    """Every selected mutant's child run, `WORKERS` at a time, each in its own temporary directory."""
    wanted = [it.callspec.params["m"] for it in request.session.items
              if getattr(it, "originalname", None) == "test_mutant_is_killed"]
    with ThreadPoolExecutor(WORKERS) as ex:
        runs = ex.map(lambda m: child_pytest(m["tests"], tmp_path_factory.mktemp(m["id"]), m), wanted)
        return {m["id"]: r for m, r in zip(wanted, runs)}


def test_catalogue_ids_unique_and_every_origin_named():
    assert len(set(IDS)) == len(IDS) == 35
    assert all(m["kept"] in ("archived", "rebuilt") and m["origin"] in ORIGINS for m in MUTANTS)


@pytest.mark.parametrize("m", MUTANTS, ids=IDS)
def test_mutation_applies_once_and_compiles(m):
    source = (ROOT / m["path"]).read_text(encoding="utf-8")
    mutated = mutated_source(source, m["edits"])
    assert mutated != source
    compile(mutated, m["path"], "exec", dont_inherit=True)


def test_targeted_tests_pass_unmutated(tmp_path):
    tests = sorted({t for m in MUTANTS for t in m["tests"]})
    rc, summary = child_pytest(tests, tmp_path)
    assert rc == 0, summary


@pytest.mark.parametrize("m", MUTANTS, ids=IDS)
def test_mutant_is_killed(m, kills):
    rc, summary = kills[m["id"]]
    assert rc == 1 and re.search(r"\d+ failed", summary) and "error" not in summary, (rc, summary)
