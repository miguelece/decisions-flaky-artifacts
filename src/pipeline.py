"""End-to-end pipeline: frozen folds -> model_input -> train -> prediction files -> calibration
-> metrics, for one model config and one fold.

A config (YAML, `configs/`) names the model and task:

    name: codebert_ce            # output directory under results/runs/
    model: codebert | laya
    task: binary | sixway | fourway   # sixway: FlakeBench's five categories plus non-flaky (index 0);
                                      # fourway: ReproFlake's ID, OD, NIO, TD (every test is flaky)
    dataset: flakebench | idoft | reproflake   # idoft: binary only (no categories); reproflake: fourway only
    seed: 42
    keep_comments: false         # true only for the Javadoc comparison's comments-kept arm (model_input)
    codebert: {loss: ce, weighted: false, lr: 1.0e-5, batch_size: 8, max_epochs: 40, patience: 5}
    laya: {max_len: 512, head_max_len: 192, epochs: 3, micro_batch: 4, grad_accum: 4, rl_weight: 0.0,
           weighted: false}
    calibration: [raw, ts, platt, platt_em, known_prior]

Splits come only from `load_folds` (train = fold_of != k minus validation[k]; calibration is fitted on
validation[k] only; test = fold_of == k). Prediction files hold one line per test,
{test_id, fold, seed, label, probs, logits, truncated}; `label` is the binary label (binary task) or the
category index (six-way). Metrics come from `src/eval/metrics.py`; the binary detector is compared on the
same test tests with both length baselines of its dataset (`results/length_baselines/predictions_<dataset>_fresh_*.csv`).
"""
import json
import os
import time
from pathlib import Path

import numpy as np
import yaml
from scipy.special import softmax

from src.calibration.posthoc import EMPriorAdaptation, KnownPrior, make
from src.data.datasets import load_flakebench, load_idoft, load_reproflake
from src.data.folds import load_folds, project_key
from src.data.inputs import model_input
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.eval.metrics import (binary_metrics, brier_skill_score, ece, flaky_only_macro_f1, multiclass_metrics,
                              per_category_auprc, report)

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "runs"
LENGTH_BASELINES_DIR = ROOT / "results" / "length_baselines"
# Trained weights (config `save_weights: true`) live outside the repository, in WSL's home.
WEIGHTS = Path(os.environ.get("FLAKY_WEIGHTS", Path.home() / "codebert_checkpoints"))
CATEGORIES = ["non-flaky", "async wait", "concurrency", "time", "unordered collections", "test order dependency"]
# One-line definitions (the pilot's System One client, `src/models/systemone_client.py::FLAKY_CATEGORY`).
CATEGORY_DEFINITIONS = {
    "non-flaky": "Not flaky.",
    "async wait": "Depends on asynchronous work finishing within a fixed wait.",
    "concurrency": "Depends on thread interleaving or shared state between threads.",
    "time": "Depends on the system clock, dates or time zones.",
    "unordered collections": "Assumes an order for an unordered collection.",
    "test order dependency": "Depends on state left behind by other tests.",
}
CATEGORY_QUESTION = "Which kind of flakiness, if any, does this test have?"
# ReproFlake's four categories. Wording fixed 2026-10-20; the same text goes
# to Laya and Kev and to the hosted models.
REPROFLAKE_CATEGORIES = ["ID", "OD", "NIO", "TD"]
REPROFLAKE_DEFINITIONS = {
    "ID": "Assumes behavior the library leaves unspecified, such as the iteration order of a hash-based collection "
          "or of reflection.",
    "OD": "Depends on state left behind by other tests that ran before it.",
    "NIO": "Fails when run again in the same process because its first run changes state it depends on.",
    "TD": "Depends on how long operations take, such as fixed waits, timeouts or thread scheduling.",
}
FOURWAY_QUESTION = "Which kind of flakiness does this flaky test have?"
LABELS = {"sixway": CATEGORIES, "fourway": REPROFLAKE_CATEGORIES}
LOADERS = {"flakebench": load_flakebench, "idoft": load_idoft, "reproflake": load_reproflake}
# Length-baseline prediction files, formatted with the dataset name.
BASELINES = {"length": "predictions_{dataset}_fresh_length.csv",
             "length+boundary": "predictions_{dataset}_fresh_length_plus_boundary.csv"}
REPORTED = ("auprc", "mcc", "f1_flaky", "brier_skill", "brier_resolution", "brier_reliability", "ece_flaky_class",
            "ece_flaky_class_mass", "ece_top_label", "signed_gap_flaky_class", "signed_gap_top_label", "nll", "aurc",
            "n_pred_flaky", "mean_p_on_flaky", "mean_p_on_nonflaky")


def load_config(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    cfg.setdefault("dataset", "flakebench")
    cfg.setdefault("seed", 42)
    cfg.setdefault("keep_comments", False)
    cfg.setdefault("save_weights", False)
    cfg.setdefault("extra_test", None)
    cfg.setdefault("train_subsample", None)
    if cfg["train_subsample"] not in (None, "balanced") or (cfg["train_subsample"] and cfg["task"] != "binary"):
        raise ValueError("train_subsample is 'balanced', for a binary task")
    category_transfer = ({cfg["dataset"], cfg["extra_test"]} == {"flakebench", "reproflake"}
                         and cfg["task"] in ("sixway", "fourway"))          # the category transfer
    if cfg["extra_test"] is not None and not category_transfer and (cfg["extra_test"] == cfg["dataset"]
                                                                    or cfg["task"] != "binary"):
        raise ValueError("extra_test must be another dataset, for a binary task (or FlakeBench six-way <-> "
                         "ReproFlake four-way)")
    if cfg["save_weights"] and cfg["model"] != "codebert":
        raise ValueError("save_weights is implemented for CodeBERT only")
    if cfg["dataset"] == "idoft" and cfg["task"] != "binary":
        raise ValueError("IDoFT has no flakiness categories; only task: binary")
    if (cfg["dataset"] == "reproflake") != (cfg["task"] == "fourway"):
        raise ValueError("task fourway is ReproFlake's, and ReproFlake has only task fourway (every test is flaky)")
    cfg.setdefault("calibration", ["raw", "ts", "platt", "platt_em", "known_prior"] if cfg["task"] == "binary"
                   else ["raw", "ts", "bcts"] if cfg["task"] == "fourway" else ["raw", "ts", "bcts", "bcts_em"])
    return cfg


def n_classes(task):
    return 2 if task == "binary" else len(LABELS[task])


def fold_splits(fold, dataset="flakebench"):
    """{train, val, test: [records]} for fold `fold` of the frozen fold file."""
    folds = load_folds(dataset)
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    val = set(folds["validation"][str(fold)])
    out = {"train": [], "val": [], "test": []}
    for t, f in sorted(folds["fold_of"].items()):
        split = "test" if f == fold else "val" if t in val else "train"
        out[split].append(by_id[t])
    return out


def training_rows(cfg, train, fold):
    """The rows a config trains on: the fold's training split, or its balanced subsample (`train_subsample`).
    Known-prior correction takes its source share from these rows."""
    if cfg.get("train_subsample") == "balanced":
        from src.data.resample import balanced_subsample
        return balanced_subsample(train, fold, cfg["seed"])
    return train


def extra_test_rows(dataset):
    """Every test of `dataset`'s frozen folds (8,210 for FlakeBench), for config `extra_test` (the IDoFT -> FlakeBench transfer):
    a model trained on another dataset also scores these. Calibration stays fitted on its own validation ids."""
    folds = load_folds(dataset)
    by_id = {r["test_id"]: r for r in LOADERS[dataset]()}
    return [by_id[t] for t in sorted(folds["fold_of"])]


def transfer_rows(dataset, fold):
    """The category transfer FlakeBench <-> ReproFlake: `dataset`'s fold-`fold` test tests whose category the approved mapping keeps
    (`src/eval/transfer.py`), for a category model trained on the other dataset. Each row's `category` is a source
    label its category stands for, so the source task's question and `target()` apply; `target_category` keeps its
    own, which the category transfer's scoring reads (`scripts/category_transfer_score.py`). As Kev's transfer records (`scripts/category_transfer_kev_inputs.py`)."""
    from src.eval.transfer import source_question_label
    return [{**r, "category": label, "target_category": r["category"]} for r in fold_splits(fold, dataset)["test"]
            if (label := source_question_label(r["category"], dataset)) is not None]


def target(r, task):
    return r["label_binary"] if task == "binary" else LABELS[task].index(r["category"])


def class_prior(records, task):
    return np.bincount([target(r, task) for r in records], minlength=n_classes(task)) / len(records)


# ---------------------------------------------------------------- training

def run_codebert(cfg, splits, device, log, weights_dir=None):
    """With `weights_dir`, the restored best model and its tokenizer are saved there (save_pretrained)."""
    from src.models import codebert as C
    c, task = cfg["codebert"], cfg["task"]
    k = n_classes(task)
    text = lambda r: model_input(r, keep_comments=cfg["keep_comments"])
    model, tok, info = C.train([text(r) for r in splits["train"]], [target(r, task) for r in splits["train"]],
                               [text(r) for r in splits["val"]], [target(r, task) for r in splits["val"]],
                               device, lr=c["lr"], epochs=c["max_epochs"], batch_size=c["batch_size"],
                               patience=c["patience"], seed=cfg["seed"], log=log, loss=c["loss"], num_labels=k,
                               weighted=c["weighted"], label_smoothing=c.get("label_smoothing", 0.0))
    out = {}
    for split in [s for s in ("val", "test", "extra") if s in splits]:
        ids, trunc = C.encode(tok, [text(r) for r in splits[split]])
        out[split] = (C.predict_logits(model, ids, tok.pad_token_id, device), trunc)
    info.update(c)
    if weights_dir is not None:
        Path(weights_dir).mkdir(parents=True, exist_ok=True)
        model.save_pretrained(weights_dir)
        tok.save_pretrained(weights_dir)
        info["weights_dir"] = str(weights_dir)
        log(f"[codebert] weights saved to {weights_dir}")
    return out, info


def choice_question(task):
    """The Choice question of a multi-class task, as {instructions, criteria} with criteria in LABELS order."""
    from src.models import laya_rlcd as L
    if task == "fourway":
        return L.choice_question(FOURWAY_QUESTION, {c: REPROFLAKE_DEFINITIONS[c] for c in REPROFLAKE_CATEGORIES})
    return L.choice_question(CATEGORY_QUESTION, CATEGORY_DEFINITIONS)


def run_laya(cfg, splits, device, log):
    import torch
    from src.models import laya_rlcd as L
    c, task = cfg["laya"], cfg["task"]
    model_dir = L.laya_model_dir()
    tok, lcfg = L.load_tokenizer_and_cfg(model_dir, c["max_len"], c["head_max_len"])
    text = lambda r: model_input(r, keep_comments=cfg["keep_comments"])
    if task == "binary":
        k = 2
        build = lambda r: L.build_item(tok, lcfg, text(r), r["label_binary"])
    else:
        k = n_classes(task)
        q = choice_question(task)
        assert list(q["crit"]) == LABELS[task]
        build = lambda r: L.build_choice_item(tok, lcfg, text(r), target(r, task), q)
    items = {s: [build(r) for r in rows] for s, rows in splits.items()}
    prior = class_prior(splits["train"], task)
    class_weights = (1.0 / (k * prior)).tolist() if c.get("weighted") else None
    torch.manual_seed(cfg["seed"])
    model = L.load_model(model_dir, lcfg, device)
    epochs = c["epochs"]
    n_micro = -(-len(items["train"]) // c["micro_batch"])
    opt, sched = L.make_optimizer(model, -(-n_micro // c["grad_accum"]) * epochs)
    y_val = torch.tensor([it["label"] for it in items["val"]])
    best = {"val_loss": float("inf"), "epoch": -1, "state": None}
    history = []
    rl_class_weights = (1.0 / (k * prior)).tolist() if c.get("rl_balanced") else None
    s0, s1 = c.get("sigma_start", L.SIGMA_START), c.get("sigma_end", L.SIGMA_END)
    for ep in range(epochs):
        sigma = s0 + (s1 - s0) * ep / max(1, epochs - 1)
        rl_weight = 0.0 if ep < c.get("warmup_ce_epochs", 0) else c["rl_weight"]
        t0 = time.perf_counter()
        loss, _ = L.train_epoch(model, items["train"], opt, sched, tok.pad_token_id, device, sigma, c["micro_batch"],
                                c["grad_accum"], seed=cfg["seed"] + ep, log_every=250,
                                max_tokens=c.get("max_tokens"), class_weights=class_weights,
                                rl_weight=rl_weight, adv_norm=c.get("adv_norm", "global"),
                                rl_class_weights=rl_class_weights)
        val_logits = L.predict_logits(model, items["val"], tok.pad_token_id, device, n_options=k,
                                      max_tokens=c.get("max_tokens"))
        val_ce = float(torch.nn.functional.cross_entropy(val_logits, y_val))
        pv = torch.softmax(val_logits, -1)
        fit = {"val_mean_p_true_class": float(pv[torch.arange(len(y_val)), y_val].mean())}
        if task != "fourway":                   # index 0 is non-flaky; ReproFlake has no non-flaky class
            fit.update(val_mean_p_flaky_on_flaky=float((1 - pv[y_val != 0, 0]).mean()),
                       val_mean_p_flaky_on_nonflaky=float((1 - pv[y_val == 0, 0]).mean()))
        history.append({"epoch": ep + 1, "train_loss": loss, "val_ce": val_ce, "sigma": sigma, "rl_weight": rl_weight,
                        "seconds": time.perf_counter() - t0,
                        "peak_GiB": torch.cuda.max_memory_allocated() / 2 ** 30, **fit})
        shown = (f"P(true class) val {fit['val_mean_p_true_class']:.4f}" if task == "fourway" else
                 f"P(flaky) val flaky {fit['val_mean_p_flaky_on_flaky']:.4f} / non-flaky "
                 f"{fit['val_mean_p_flaky_on_nonflaky']:.4f}")
        log(f"[laya/{task}] epoch {ep + 1}: train {loss:.4f} | val CE {val_ce:.4f} | {shown} | "
            f"{history[-1]['seconds']:.0f}s")
        if val_ce < best["val_loss"]:
            best = {"val_loss": val_ce, "epoch": ep + 1,
                    "state": {n: v.detach().cpu().clone() for n, v in model.state_dict().items()}}
    model.load_state_dict(best["state"])
    out = {s: (L.predict_logits(model, items[s], tok.pad_token_id, device, n_options=k,
                                max_tokens=c.get("max_tokens")).numpy(),
               [it["truncated"] for it in items[s]]) for s in ("val", "test", "extra") if s in items}
    info = {"best_epoch": best["epoch"], "best_val_ce": best["val_loss"], "history": history,
            "class_weights": class_weights, "train_prior": prior.tolist(),
            "selection": "lowest unweighted validation cross-entropy over epochs",
            "rl_class_weights": rl_class_weights,
            "loss_terms": "soft CE" + (" + RLCD REINFORCE x%g (adv_norm %s%s)" % (
                c["rl_weight"], c.get("adv_norm", "global"),
                ", CE-only warm-up %d epoch(s)" % c["warmup_ce_epochs"] if c.get("warmup_ce_epochs") else "")
                if c["rl_weight"] else " only"),
            **c}
    return out, info


# ---------------------------------------------------------------- outputs

def write_predictions(path, records, logits, truncated, fold, seed, task):
    probs = softmax(np.asarray(logits, float), axis=1)
    with open(path, "w", encoding="utf-8") as f:
        for r, z, p, tr in zip(records, logits, probs, truncated):
            f.write(json.dumps({"test_id": r["test_id"], "fold": fold, "seed": seed, "label": target(r, task),
                                "probs": [float(v) for v in p], "logits": [float(v) for v in z],
                                "truncated": bool(tr)}) + "\n")


def read_predictions(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def calibrate(cfg, val_rows, val_logits, test_rows, test_logits, train_rows):
    """{method: test probabilities}, {method: params and EM diagnostics}. Fit on validation ids only."""
    task = cfg["task"]
    y_val = np.array([target(r, task) for r in val_rows])
    val_ids = [r["test_id"] for r in val_rows]
    test_ids = [r["test_id"] for r in test_rows]
    probs, info = {}, {}
    for m in cfg["calibration"]:
        if m == "known_prior":
            weighted = cfg.get(cfg["model"], {}).get("weighted")
            k = test_logits.shape[1]
            source = np.full(k, 1.0 / k) if weighted else class_prior(train_rows, task)
            cal = KnownPrior(source, class_prior(test_rows, task))
        else:
            cal = make(m)
        cal.fit(val_logits, y_val, val_ids)
        probs[m] = cal.apply(test_logits, test_ids)
        info[m] = cal.params()
        if isinstance(cal, EMPriorAdaptation):
            info[m]["em"] = cal.diagnostics
    return probs, info


def _lean(p, y):
    """The few binary statistics bootstrapped per resample (cheaper than binary_metrics)."""
    from sklearn.metrics import average_precision_score
    both = 0 < y.sum() < len(y)
    return {"auprc": float(average_precision_score(y, p)) if both else None,
            # Non-flaky as the positive class: on IDoFT (about 85% flaky) the flaky-class AUPRC has a high floor.
            "auprc_nonflaky_positive": float(average_precision_score(1 - y, 1 - p)) if both else None,
            "brier_skill": brier_skill_score(p, y), "ece_flaky_class": ece(p, y),
            "signed_gap_flaky_class": float(p.mean() - y.mean())}


def binary_block(p, y, category, groups, with_ci=True):
    rep = report(p, y, category)
    out = {"overall": {**{k: rep["overall"][k] for k in REPORTED},
                       "auprc_nonflaky_positive": _lean(p, y)["auprc_nonflaky_positive"]},
           "flaky_only": {k: rep["flaky_only"][k] for k in ("mean_p_on_flaky", "ece_flaky_class", "signed_gap_flaky_class",
                                                            "nll")},
           "per_category": {c: {k: m[k] for k in ("auprc", "brier_skill", "ece_flaky_class", "mean_p_on_flaky")}
                            for c, m in rep.get("per_category", {}).items()}}
    if with_ci:
        out["ci"] = {}
        for key in ("auprc", "auprc_nonflaky_positive", "brier_skill", "ece_flaky_class", "signed_gap_flaky_class"):
            b = cluster_bootstrap(lambda i, key=key: _lean(p[i], y[i])[key], groups)
            out["ci"][key] = [b["lo"], b["hi"], b["dropped"]]
    return out


def baseline_predictions(test_ids, dataset="flakebench"):
    import pandas as pd
    out = {}
    for name, fname in BASELINES.items():
        df = pd.read_csv(LENGTH_BASELINES_DIR / fname.format(dataset=dataset)).set_index("test_id")
        out[name] = df.loc[test_ids, "p_flaky"].to_numpy(float)
    return out


def evaluate_fourway(test_rows, probs_by_method, cal_info):
    """ReproFlake: per calibration method, four-way macro-F1, per-category F1, accuracy, multi-class Brier,
    top-label and class-wise ECE (`multiclass_metrics`), per-category AUPRC (one category against the other three,
    base rate beside it), and an ID/OD/TD column (2026-10-20): macro-F1 on the ID, OD and TD tests, argmax over
    their three probabilities. No detection block: every test is flaky. Comparisons across seeds with the ReproFlake
    baselines are in `results/reproflake/baselines/`."""
    labels = REPROFLAKE_CATEGORIES
    category = [r["category"] for r in test_rows]
    out = {"n_test": len(test_rows), "by_category": {c: category.count(c) for c in labels}, "methods": {}}
    for m, probs in probs_by_method.items():
        block = multiclass_metrics(probs, category, labels, nonflaky=None)
        block["per_category_auprc"] = per_category_auprc(probs, category, labels, nonflaky=None)
        has_three = any(c != "NIO" for c in category)
        block["macro_f1_three_way"] = (flaky_only_macro_f1(probs, category, labels, nonflaky="NIO")["pooled"]
                                       if has_three else None)
        out["methods"][m] = {"fourway": block, "calibration_params": cal_info.get(m)}
    return out


def evaluate(cfg, test_rows, probs_by_method, cal_info):
    """Binary detection metrics for every calibration method, the six-way metrics for the six-way head,
    and the comparison with both length baselines on the same tests. ReproFlake: `evaluate_fourway`."""
    task = cfg["task"]
    if task == "fourway":
        return evaluate_fourway(test_rows, probs_by_method, cal_info)
    y = np.array([r["label_binary"] for r in test_rows])
    category = np.array([r["category"] for r in test_rows], dtype=object)
    if cfg["dataset"] == "idoft":
        category = None                                         # IDoFT records no flakiness category
    groups = np.array([project_key(r["project"]) for r in test_rows])
    out = {"n_test": len(y), "n_flaky": int(y.sum()), "flaky_rate": float(y.mean()), "methods": {}}
    for m, probs in probs_by_method.items():
        p_flaky = probs[:, 1] if task == "binary" else 1.0 - probs[:, 0]
        block = {"detection": binary_block(p_flaky, y, category, groups, with_ci=m in ("raw", "platt", "bcts", "platt_em", "bcts_em")),
                 "calibration_params": cal_info.get(m)}
        if task == "sixway":
            block["sixway"] = multiclass_metrics(probs, list(category), CATEGORIES)
        out["methods"][m] = block
    base = baseline_predictions([r["test_id"] for r in test_rows], cfg["dataset"])
    p_raw = probs_by_method["raw"][:, 1] if task == "binary" else 1.0 - probs_by_method["raw"][:, 0]
    out["baselines"] = {}
    for name, pb in base.items():
        diff = paired_bootstrap(lambda i: _lean(p_raw[i], y[i])["auprc"], lambda i: _lean(pb[i], y[i])["auprc"], groups)
        out["baselines"][name] = {"detection": binary_block(pb, y, category, groups, with_ci=False),
                                  "auprc_difference_model_minus_baseline": diff}
    return out


def summary_rows(cfg, metrics):
    """Markdown rows: model x calibration method, with both baselines."""
    def fmt(v, d=3):
        return "—" if v is None else f"{v:.{d}f}"

    if cfg["task"] == "fourway":
        labels = REPROFLAKE_CATEGORIES
        rows = ["| Model / method | Macro-F1 four-way | Macro-F1 ID/OD/TD | Accuracy | Multi-class Brier | "
                + " | ".join(f"AUPRC {c}" for c in labels) + " |", "|---|---|---|---|---|" + "---|" * len(labels)]
        for m, block in metrics["methods"].items():
            s = block["fourway"]
            au = s["per_category_auprc"]["per_category"]
            rows.append(f"| {cfg['name']} / {m} | {fmt(s['macro_f1']['pooled'])} | {fmt(s['macro_f1_three_way'])} | "
                        f"{fmt(s['accuracy'])} | {fmt(s['brier_multiclass'])} | "
                        + " | ".join(fmt(au[c]["auprc"]) for c in labels) + " |")
        return "\n".join(rows)
    rows = ["| Model / method | AUPRC | MCC | ECE flaky-class | Signed gap | Brier skill | Resolution | "
            "vs length-only AUPRC [95% CI] | vs length + surface features AUPRC [95% CI] |", "|---|---|---|---|---|---|---|---|---|"]

    diffs = {n: b["auprc_difference_model_minus_baseline"] for n, b in metrics["baselines"].items()}
    for m, block in metrics["methods"].items():
        o = block["detection"]["overall"]
        cmp = [f"{fmt(diffs[n]['point'])} [{fmt(diffs[n]['lo'])}, {fmt(diffs[n]['hi'])}]" if m == "raw" else "" for n in BASELINES]
        rows.append(f"| {cfg['name']} / {m} | {fmt(o['auprc'])} | {fmt(o['mcc'])} | {fmt(o['ece_flaky_class'], 4)} | "
                    f"{fmt(o['signed_gap_flaky_class'], 4)} | {fmt(o['brier_skill'])} | {fmt(o['brier_resolution'], 4)} | "
                    f"{cmp[0]} | {cmp[1]} |")
    for n, b in metrics["baselines"].items():
        o = b["detection"]["overall"]
        rows.append(f"| {n} | {fmt(o['auprc'])} | {fmt(o['mcc'])} | {fmt(o['ece_flaky_class'], 4)} | "
                    f"{fmt(o['signed_gap_flaky_class'], 4)} | {fmt(o['brier_skill'])} | {fmt(o['brier_resolution'], 4)} | | |")
    if cfg["task"] == "sixway":
        rows += ["", "| Method | Macro-F1 (six-way, pooled) | " + " | ".join(CATEGORIES) + " |",
                 "|---|---|" + "---|" * len(CATEGORIES)]
        for m, block in metrics["methods"].items():
            s = block["sixway"]
            mf = s["macro_f1"]["pooled"] if isinstance(s["macro_f1"], dict) else s["macro_f1"]
            rows.append(f"| {m} | {fmt(mf)} | " + " | ".join(fmt(s["per_category_f1"][c]) for c in CATEGORIES) + " |")
    return "\n".join(rows)


def run(cfg, fold, device=None, log=print, out_root=RUNS):
    """Train, predict, calibrate and score one config on one fold. Returns the run directory."""
    import torch
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    device = device or torch.device("cuda")
    out = Path(out_root) / cfg["name"] / f"fold{fold}_seed{cfg['seed']}"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    splits = fold_splits(fold, cfg["dataset"])
    splits["train"] = training_rows(cfg, splits["train"], fold)
    log(f"[{cfg['name']}] fold {fold}: train {len(splits['train'])} / val {len(splits['val'])} / test {len(splits['test'])}")
    if cfg["extra_test"]:
        splits["extra"] = (extra_test_rows(cfg["extra_test"]) if cfg["task"] == "binary"
                           else transfer_rows(cfg["extra_test"], fold))
        log(f"[{cfg['name']}] also scoring {len(splits['extra'])} {cfg['extra_test']} tests")
    if cfg["model"] == "codebert":
        wdir = WEIGHTS / cfg["name"] / f"fold{fold}_seed{cfg['seed']}" if cfg["save_weights"] else None
        preds, info = run_codebert(cfg, splits, device, log, weights_dir=wdir)
    else:
        preds, info = run_laya(cfg, splits, device, log)
    for s in ("val", "test"):
        write_predictions(out / f"predictions_{s}.jsonl", splits[s], preds[s][0], preds[s][1], fold, cfg["seed"], cfg["task"])
    if cfg["extra_test"]:
        write_predictions(out / f"predictions_extra_{cfg['extra_test']}.jsonl", splits["extra"], preds["extra"][0],
                          preds["extra"][1], fold, cfg["seed"], cfg["task"])
    probs, cal_info = calibrate(cfg, splits["val"], np.asarray(preds["val"][0], float), splits["test"],
                                np.asarray(preds["test"][0], float), splits["train"])
    metrics = evaluate(cfg, splits["test"], probs, cal_info)
    trunc = np.array(preds["test"][1])
    if cfg["task"] == "fourway":
        cat = np.array([r["category"] for r in splits["test"]], dtype=object)
        metrics["truncation"] = {"all": float(trunc.mean()),
                                 **{c: float(trunc[cat == c].mean()) for c in REPROFLAKE_CATEGORIES if (cat == c).any()}}
    else:
        yt = np.array([r["label_binary"] for r in splits["test"]])
        metrics["truncation"] = {"all": float(trunc.mean()), "flaky": float(trunc[yt == 1].mean()),
                                 "nonflaky": float(trunc[yt == 0].mean())}
    info.update(config=cfg, fold=fold, wall_seconds=time.perf_counter() - t0,
                peak_GiB=torch.cuda.max_memory_allocated() / 2 ** 30, torch=torch.__version__)
    (out / "train_info.json").write_text(json.dumps(info, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(summary_rows(cfg, metrics) + "\n", encoding="utf-8")
    log(f"[{cfg['name']}] fold {fold} done in {info['wall_seconds'] / 60:.1f} min\n" + summary_rows(cfg, metrics))
    return out
