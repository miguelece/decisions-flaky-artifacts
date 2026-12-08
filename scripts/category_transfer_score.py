"""Score each dataset's category models on the other dataset over the mapping
approved (2026-10-29; `results/category_transfer/mapping.md`, `src/eval/transfer.py`), and compare them with the target's own
model of the same family and with the target's category-prior floor.

Inputs (saved; nothing is retrained or re-queried here):
* transfer predictions: `results/runs/<source run>_on_<target>/fold<k>_seed<s>/predictions_test.jsonl`, source
  fold k's model on the target's fold-k test tests in mapped categories (`scripts/category_transfer_kev_inputs.py`), logits in the
  source's label order;
* the source run's own validation predictions (`<source run>/fold<k>_seed<s>/predictions_val.jsonl`);
* the target's in-dataset run of the same family (`<target run>/fold<k>_seed<s>/predictions_{val,test}.jsonl`).

Per (model, seed), the four folds pooled (each target test once). Logits become mapped-class logits by
log-sum-exp (`mapped_logits`). Raw is their softmax: the source probabilities restricted to the mapped source labels
and renormalized, merged classes summed. BCTS (`fix_absent=True`) is fitted per fold on the *source* run's validation
tests in mapped categories, with their source labels mapped: target labels are never used to fit. The
in-dataset reference is the target run's predictions carried onto the same classes the same way, BCTS fitted on the
target's own validation tests.

Metrics on the mapped classes: macro-F1 (pooled), per-class AUPRC with base rates, and multi-class Brier skill
(reference: a constant forecast at the target fold's training shares over the mapped classes, as in the ReproFlake
scores).
Floors: the target fold's most common training class, and classes drawn at the training shares (the mean over
draws); comparisons use the better one on the full set. Comparisons, macro-F1 by project-clustered paired bootstrap
(1,000 resamples, 95%): transfer minus in-dataset and transfer minus the floor. Trained models report k/3 seeds.
Variants: "main", and "without_concurrency" (the sensitivity: concurrency maps to nothing on FlakeBench).

    python scripts/category_transfer_score.py            # -> results/category_transfer/transfer.{json,md}
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.calibration.posthoc import BiasCorrectedTS
from src.data.datasets import load_flakebench, load_reproflake
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import paired_bootstrap
from src.eval.metrics import brier_multiclass
from src.eval.transfer import MAPPED, VARIANTS, mapped_label, mapped_logits
from src.pipeline import CATEGORIES, REPROFLAKE_CATEGORIES

RUNS = ROOT / "results" / "runs"
OUT = ROOT / "results" / "category_transfer"
SEEDS = (42, 43, 44)
LOADERS = {"flakebench": load_flakebench, "reproflake": load_reproflake}
LABELS = {"flakebench": CATEGORIES, "reproflake": REPROFLAKE_CATEGORIES}
OTHER = {"flakebench": "reproflake", "reproflake": "flakebench"}
# model: {"in_dataset": {dataset: its published category run}, "transfer": {source dataset: (run whose validation
# predictions fit BCTS, run directory of the transfer predictions, their file)}}. Kev scores its saved weights
# (`kev_run_4bit.py --score_on`); the others are retrained with `extra_test` (`configs/*_xrf.yaml`, `*_xfb.yaml`), so
# their validation and transfer predictions come from the same new run. A model enters a direction when its files exist.
_EXTRA = lambda run, target: (run, run, f"predictions_extra_{target}.jsonl")
MODELS = {
    "Kev-4B": {"in_dataset": {"flakebench": "kev4b_sixway", "reproflake": "kev4b_reproflake"},
               "transfer": {"flakebench": ("kev4b_sixway", "kev4b_sixway_on_reproflake", "predictions_test.jsonl"),
                            "reproflake": ("kev4b_reproflake", "kev4b_reproflake_on_flakebench",
                                           "predictions_test.jsonl")}},
    "CodeBERT CE": {"in_dataset": {"flakebench": "codebert_ce_sixway", "reproflake": "codebert_ce_reproflake"},
                    "transfer": {"flakebench": _EXTRA("codebert_ce_sixway_xrf", "reproflake"),
                                 "reproflake": _EXTRA("codebert_ce_reproflake_xfb", "flakebench")}},
    "CE-only Laya-512": {"in_dataset": {"flakebench": "laya512_ce_sixway", "reproflake": "laya512_ce_reproflake"},
                         "transfer": {"flakebench": _EXTRA("laya512_ce_sixway_xrf", "reproflake"),
                                      "reproflake": _EXTRA("laya512_ce_reproflake_xfb", "flakebench")}},
    "RLCD Laya-512": {"in_dataset": {"flakebench": "laya512_rlcd_advnone_sixway",
                                     "reproflake": "laya512_rlcd_advnone_reproflake"},
                      "transfer": {"flakebench": _EXTRA("laya512_rlcd_advnone_sixway_xrf", "reproflake"),
                                   "reproflake": _EXTRA("laya512_rlcd_advnone_reproflake_xfb", "flakebench")}},
    "FlakyLens focal": {"in_dataset": {"flakebench": "codebert_focal_flakebench_sixway",   # FL, released 2026-11-24
                                       "reproflake": "codebert_focal_reproflake"},
                        "transfer": {"reproflake": _EXTRA("codebert_focal_reproflake_xfb", "flakebench")}},
}
# Hosted zero-shot models are not a transfer result: their in-dataset category answers on the target,
# carried onto the mapped classes, are the reference. Files and clipping as in the hosted zero-shot scoring and the
# ReproFlake scores.
HOSTED = {"clef": "Clef", "clef-flash": "Clef-flash", "jev": "Jev"}
HOSTED_FILES = {"flakebench": ("results/hosted_zeroshot/{m}/{m}.jsonl", "category"),
                "reproflake": ("results/reproflake/zeroshot/main/{m}.jsonl", "fourway")}
CLIP = {"clef": 1e-6, "clef-flash": 1e-6, "jev": 0.005}
N_DRAWS = 200
DRAW_SEED = 20261029


# ---------------------------------------------------------------- data

class Dataset:
    """A dataset's frozen-fold tests: fold, validation sets, category, project."""

    def __init__(self, name):
        frozen = load_folds(name)
        recs = {r["test_id"]: r for r in LOADERS[name]()}
        self.name = name
        self.fold = {t: int(f) for t, f in frozen["fold_of"].items()}
        self.val = {k: set(frozen["validation"][str(k)]) for k in range(1, 5)}
        self.category = {t: recs[t]["category"] for t in self.fold}
        self.project = {t: project_key(recs[t]["project"]) for t in self.fold}

    def label(self, t, variant):
        return mapped_label(self.category[t], self.name, variant)


class Target:
    """The target's mapped test tests (pooled over folds, sorted), their classes, folds, projects and training
    shares over the mapped classes."""

    def __init__(self, ds, variant):
        self.ds, self.variant = ds, variant
        self.ids = sorted(t for t in ds.fold if ds.label(t, variant) is not None)
        self.pos = {t: i for i, t in enumerate(self.ids)}
        self.y = np.array([ds.label(t, variant) for t in self.ids])
        self.f = np.array([ds.fold[t] for t in self.ids])
        self.groups = np.array([ds.project[t] for t in self.ids])
        self.train_share = {}
        for k in range(1, 5):
            tr = [ds.label(t, variant) for t in ds.fold
                  if ds.fold[t] != k and t not in ds.val[k] and ds.label(t, variant) is not None]
            self.train_share[k] = np.bincount(tr, minlength=len(MAPPED)) / len(tr)


def _read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_logits(run, seed, split, file=None):
    """{fold: {test_id: logits}} of one run's split (or prediction `file`), or None if a fold is missing or not
    finished: both runners write train_info.json after the predictions, so a fold without it may be mid-write."""
    out = {}
    for k in range(1, 5):
        d = RUNS / run / f"fold{k}_seed{seed}"
        p = d / (file or f"predictions_{split}.jsonl")
        if not (p.exists() and (d / "train_info.json").exists()):
            return None
        out[k] = {r["test_id"]: np.asarray(r["logits"], float) for r in _read_jsonl(p)}
    return out


def hosted_logits(model, ds):
    """{split: {fold: {id: log p}}} of a hosted model's category answers on `ds`, as `run_logits` gives for a
    trained run: each answer is a test's for the fold that tests it and a validation item where it validates."""
    path, question = HOSTED_FILES[ds.name]
    path = ROOT / path.format(m=model)
    if not path.exists():
        return None
    z = {r["test_id"]: np.log(np.clip([r["probs"][c] for c in LABELS[ds.name]], CLIP[model], None))
         for r in _read_jsonl(path) if r["question"] == question}
    if set(ds.fold) - set(z):
        return None
    return {"test": {k: {t: z[t] for t, f in ds.fold.items() if f == k} for k in range(1, 5)},
            "val": {k: {t: z[t] for t in ds.val[k]} for k in range(1, 5)}}


def mapped_probs(test_logits, val_logits, fit_ds, labels, logit_ds, target, variant):
    """(raw, bcts, params): pooled probabilities over MAPPED in target.ids order. `test_logits` / `val_logits` are
    {fold: {id: logits}} in `logit_ds`'s label order; BCTS is fitted per fold on `fit_ds`'s validation tests in
    mapped categories (the source for transfer, the target itself in-dataset)."""
    n = len(target.ids)
    raw, cal, params = np.full((n, len(MAPPED)), np.nan), np.full((n, len(MAPPED)), np.nan), {}
    for k in range(1, 5):
        vt = sorted(t for t in val_logits[k] if fit_ds.label(t, variant) is not None)
        zv = mapped_logits(np.stack([val_logits[k][t] for t in vt]), labels, logit_ds, variant)
        yv = np.array([fit_ds.label(t, variant) for t in vt])
        want = [t for t in target.ids if target.ds.fold[t] == k]
        missing = set(want) - set(test_logits[k])
        if missing:
            raise ValueError(f"fold {k}: {len(missing)} target tests have no prediction")
        zt = mapped_logits(np.stack([test_logits[k][t] for t in want]), labels, logit_ds, variant)
        bc = BiasCorrectedTS(fix_absent=True).fit(zv, yv, vt)
        rows = [target.pos[t] for t in want]
        raw[rows] = softmax(zt, axis=1)
        cal[rows] = bc.apply(zt, want)
        params[k] = {**bc.params(), "n_fit": len(vt), "fit_counts": np.bincount(yv, minlength=len(MAPPED)).tolist()}
    assert not np.isnan(raw).any()
    return raw, cal, params


# ---------------------------------------------------------------- metrics

def macro_f1(y, pred, k=len(MAPPED)):
    """Macro-F1 over all k classes, a class with no test and no prediction scoring 0 (as sklearn with
    labels=range(k), zero_division=0, which `src/eval/metrics.py::macro_f1` uses)."""
    cm = np.bincount(y * k + pred, minlength=k * k).reshape(k, k)
    tp, denom = np.diag(cm), cm.sum(0) + cm.sum(1)
    return float(np.mean(np.where(denom > 0, 2 * tp / np.maximum(denom, 1), 0.0)))


def floors(target):
    """The majority and prior-share floors as prediction arrays: (majority_pred, draws (N_DRAWS, n))."""
    maj = np.array([target.train_share[k].argmax() for k in target.f])
    rng = np.random.default_rng(DRAW_SEED)
    draws = np.empty((N_DRAWS, len(target.ids)), int)
    for k in range(1, 5):
        m = target.f == k
        draws[:, m] = rng.choice(len(MAPPED), (N_DRAWS, m.sum()), p=target.train_share[k])
    return maj, draws


def floor_stat(target):
    """(name, value on the full set, statistic(idx)) of the better floor."""
    maj, draws = floors(target)
    y = target.y
    f_maj = lambda i: macro_f1(y[i], maj[i])
    f_draw = lambda i: float(np.mean([macro_f1(y[i], d[i]) for d in draws]))
    every = np.arange(len(y))
    cands = {"majority": f_maj, "prior_shares": f_draw}
    vals = {n: f(every) for n, f in cands.items()}
    best = max(vals, key=vals.get)
    cache = {}                                  # every comparison draws the same resamples (bootstrap SEED)

    def stat(i):
        key = i.tobytes()
        if key not in cache:
            cache[key] = cands[best](i)
        return cache[key]
    return best, vals, stat


def metrics(P, target):
    from sklearn.metrics import average_precision_score
    y = target.y
    ref = np.stack([target.train_share[k] for k in target.f])
    b, b_ref = brier_multiclass(P, y), brier_multiclass(ref, y)
    au = {c: (float(average_precision_score(y == j, P[:, j])) if 0 < (y == j).sum() < len(y) else None)
          for j, c in enumerate(MAPPED)}
    return {"n": int(len(y)), "macro_f1": macro_f1(y, P.argmax(1)), "accuracy": float((P.argmax(1) == y).mean()),
            "per_class_auprc": au, "base_rate": {c: float((y == j).mean()) for j, c in enumerate(MAPPED)},
            "brier_skill": 1 - b / b_ref}


def compare(P, Q_stat, target):
    """macro-F1 of P minus a reference statistic, paired over project resamples."""
    y = target.y
    d = paired_bootstrap(lambda i: macro_f1(y[i], P[i].argmax(1)), Q_stat, target.groups)
    return {k: d[k] for k in ("point", "lo", "hi", "excludes_zero")}


ARMS = {True: ("transfer", "in_dataset"), False: ("transfer",)}
COMPARISONS = {True: ("transfer_minus_in_dataset", "transfer_minus_floor", "in_dataset_minus_floor"),
               False: ("transfer_minus_floor",)}


def summarize(per_seed, key_path):
    v = [_get(per_seed[s], key_path) for s in per_seed]
    v = [x for x in v if x is not None]
    return {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None} if v else None


def _get(d, path):
    for p in path:
        d = d[p]
    return d


def score_direction(source, target_ds, variant):
    """Every model with both runs scored: transfer and in-dataset, per seed, raw and BCTS, with comparisons."""
    tgt = Target(target_ds, variant)
    floor_name, floor_vals, floor_f = floor_stat(tgt)
    out = {"source": source.name, "target": target_ds.name, "variant": variant, "n": len(tgt.ids),
           "by_class": {c: int((tgt.y == j).sum()) for j, c in enumerate(MAPPED)},
           "floors": {**floor_vals, "better": floor_name}, "models": {}, "missing": []}
    for model, runs in MODELS.items():
        if source.name not in runs["transfer"]:
            continue
        fit_run, tr_dir, tr_file = runs["transfer"][source.name]
        tgt_run = runs["in_dataset"].get(target_ds.name)     # None: no model on the target (transfer arm only)
        per_seed = {}
        for seed in SEEDS:
            tr_test = run_logits(tr_dir, seed, None, tr_file)
            src_val = run_logits(fit_run, seed, "val")
            if tgt_run:
                in_test, in_val = run_logits(tgt_run, seed, "test"), run_logits(tgt_run, seed, "val")
                if None in (in_test, in_val):
                    continue
            if None in (tr_test, src_val):
                continue
            tr = mapped_probs(tr_test, src_val, source, LABELS[source.name], source.name, tgt, variant)
            per_seed[seed] = {"bcts_params": {"transfer": tr[2]}}
            if tgt_run:
                ind = mapped_probs(in_test, in_val, target_ds, LABELS[target_ds.name], target_ds.name, tgt, variant)
                per_seed[seed]["bcts_params"]["in_dataset"] = ind[2]
            for m, j in (("raw", 0), ("bcts", 1)):
                y = tgt.y
                per_seed[seed][m] = {"transfer": metrics(tr[j], tgt),
                                     "transfer_minus_floor": compare(tr[j], floor_f, tgt)}
                if tgt_run:
                    in_stat = lambda i, Q=ind[j]: macro_f1(y[i], Q[i].argmax(1))
                    per_seed[seed][m].update({"in_dataset": metrics(ind[j], tgt),
                                              "transfer_minus_in_dataset": compare(tr[j], in_stat, tgt),
                                              "in_dataset_minus_floor": compare(ind[j], floor_f, tgt)})
        if len(per_seed) < len(SEEDS):
            out["missing"].append(f"{model} ({'not run' if not per_seed else f'{len(per_seed)} of 3 seeds'})")
        if not per_seed:
            continue
        summary = {}
        for m in ("raw", "bcts"):
            s = {}
            for arm in ARMS[bool(tgt_run)]:
                s[arm] = {k: summarize({sd: per_seed[sd][m] for sd in per_seed}, (arm, k))
                          for k in ("macro_f1", "accuracy", "brier_skill")}
                s[arm]["per_class_auprc"] = {c: summarize({sd: per_seed[sd][m] for sd in per_seed},
                                                          (arm, "per_class_auprc", c)) for c in MAPPED}
            for c in COMPARISONS[bool(tgt_run)]:
                pts = [per_seed[sd][m][c] for sd in per_seed]
                s[c] = {"point_mean": float(np.mean([p["point"] for p in pts])),
                        "k_above": sum(p["excludes_zero"] and p["point"] > 0 for p in pts),
                        "k_below": sum(p["excludes_zero"] and p["point"] < 0 for p in pts), "seeds": len(pts)}
            summary[m] = s
        out["models"][model] = {"transfer_only": not tgt_run, "seeds": sorted(per_seed), "per_seed": per_seed, "summary": summary}
    out["hosted"] = {}
    for m, name in HOSTED.items():
        lg = hosted_logits(m, target_ds)
        if lg is None:
            out["missing"].append(f"{name} (hosted)")
            continue
        P = mapped_probs(lg["test"], lg["val"], target_ds, LABELS[target_ds.name], target_ds.name, tgt, variant)
        out["hosted"][name] = {"bcts_params": P[2], **{c: {"in_dataset": metrics(P[j], tgt),
                                                           "in_dataset_minus_floor": compare(P[j], floor_f, tgt)}
                                                       for c, j in (("raw", 0), ("bcts", 1))}}
    return out


# ---------------------------------------------------------------- report

def _f(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def _ms(s):
    return "—" if s is None else (_f(s["mean"]) + ("" if s["sd"] is None else f" ± {s['sd']:.3f}"))


def _k(c):
    if c is None:
        return "—"
    if c["k_above"]:
        return f"{c['point_mean']:+.3f} ({c['k_above']}/{c['seeds']} above)"
    if c["k_below"]:
        return f"{c['point_mean']:+.3f} ({c['k_below']}/{c['seeds']} below)"
    return f"{c['point_mean']:+.3f} (0/{c['seeds']})"


TITLES = {"flakebench": "FlakeBench", "reproflake": "ReproFlake"}


def fit_notes(d, src, tgt):
    """BCTS fit sets per fold for each arm (the same tests for every seed), and folds where a seed's fit is
    degenerate: temperature below 0.25 or a bias above 10 in magnitude."""
    out = []
    for model, r in d["models"].items():
        for arm, name in (("transfer", f"{src} validation (transfer)"), ("in_dataset", f"{tgt} validation (in-dataset)")):
            params = {s: r["per_seed"][s]["bcts_params"][arm] for s in r["per_seed"]
                      if arm in r["per_seed"][s]["bcts_params"]}
            if not params:                                   # a transfer-only model has no in-dataset fit
                continue
            first = next(iter(params.values()))
            sets = "; ".join(f"fold {k}: {v['n_fit']} ({'/'.join(map(str, v['fit_counts']))})" for k, v in first.items())
            bad = sorted({(k, s) for s, p in params.items() for k, v in p.items()
                          if v["temperature"] < 0.25 or max(abs(b) for b in v["bias"]) > 10})
            note = ("" if not bad else " **Degenerate fits:** " + ", ".join(
                f"fold {k} seed {s} (T {params[s][k]['temperature']:.2f}, max |bias| "
                f"{max(abs(b) for b in params[s][k]['bias']):.1f})" for k, s in bad) + ".")
            out.append(f"- {model}, BCTS on {name}, tests per fold (ID/OD/TD): {sets}.{note}")
    return out


def direction_md(d):
    src, tgt = TITLES[d["source"]], TITLES[d["target"]]
    br = ", ".join(f"{c} {n} ({n / d['n']:.1%})" for c, n in d["by_class"].items())
    fl = d["floors"]
    lines = [f"Target: {d['n']} {tgt} tests ({br}). Floors (macro-F1): majority {fl['majority']:.3f}, "
             f"prior shares {fl['prior_shares']:.3f}; comparisons use the {fl['better'].replace('_', ' ')} floor.", ""]
    if d["missing"]:
        lines += [f"Missing: {', '.join(d['missing'])}.", ""]
    lines += ["| Model | Calibration | Arm | Macro-F1 | AUPRC ID | AUPRC OD | AUPRC TD | Brier skill |",
              "|---|---|---|---|---|---|---|---|"]
    for model, r in d["models"].items():
        for m in ("raw", "bcts"):
            for arm, name in (("transfer", f"{src} → {tgt}"), ("in_dataset", f"{tgt} in-dataset")):
                if arm not in r["summary"][m]:
                    continue
                s = r["summary"][m][arm]
                au = [_ms(s["per_class_auprc"][c]) for c in MAPPED]
                lines.append(f"| {model} | {m.upper() if m == 'bcts' else m} | {name} | {_ms(s['macro_f1'])} | "
                             + " | ".join(au) + f" | {_ms(s['brier_skill'])} |")
    for model, r in d.get("hosted", {}).items():
        for m in ("raw", "bcts"):
            s = r[m]["in_dataset"]
            au = [_f(s["per_class_auprc"][c]) for c in MAPPED]
            lines.append(f"| {model} (hosted, zero-shot) | {m.upper() if m == 'bcts' else m} | {tgt} in-dataset | "
                         f"{_f(s['macro_f1'])} | " + " | ".join(au) + f" | {_f(s['brier_skill'])} |")
    base = " / ".join(f"{d['by_class'][c] / d['n']:.3f}" for c in MAPPED)
    lines += ["", f"AUPRC base rates (ID / OD / TD): {base}.", ""] + fit_notes(d, src, tgt) + [
              "",
              "| Model | Calibration | Transfer − in-dataset | Transfer − floor | In-dataset − floor |", "|---|---|---|---|---|"]
    for model, r in d["models"].items():
        for m in ("raw", "bcts"):
            s = r["summary"][m]
            lines.append(f"| {model} | {m.upper() if m == 'bcts' else m} | {_k(s.get('transfer_minus_in_dataset'))} | "
                         f"{_k(s['transfer_minus_floor'])} | {_k(s.get('in_dataset_minus_floor'))} |")
    for model, r in d.get("hosted", {}).items():
        for m in ("raw", "bcts"):
            c = r[m]["in_dataset_minus_floor"]
            mark = " *" if c["excludes_zero"] else ""
            lines.append(f"| {model} (hosted) | {m.upper() if m == 'bcts' else m} | — | — | "
                         f"{c['point']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}]{mark} |")
    lines += ["", "Trained models: mean difference over seeds, with the seeds (of 3) whose 95% interval excludes zero. "
              "Hosted: one run, 95% interval; * excludes zero."]
    only = [m for m, r in d["models"].items() if r.get("transfer_only")]
    if only:
        lines += ["", f"No {tgt} model for {', '.join(only)} (not trained on {tgt}'s categories), so its rows have the "
                      "transfer arm only."]
    return lines


def report(results, mapping_md):
    table = mapping_md.split("## The table", 1)[1].split("\n## ", 1)[0].strip()
    lines = ["# Cross-dataset category transfer, FlakeBench ↔ ReproFlake", "",
             "Written by `scripts/category_transfer_score.py`. Mapping approved 2026-10-29 (`results/category_transfer/mapping.md`).",
             "", "## The mapping", "", table, "",
             "**How it is scored.** Each model's logits are carried onto the three mapped classes (log-sum-exp within "
             "a class: the source probabilities restricted to mapped labels, merged classes summed, renormalized). BCTS "
             "is fitted on the source dataset's validation tests; target labels are never used to fit. Each source "
             "fold-k model scores the target's fold-k test tests, so each target test has one prediction per seed. "
             "Mean ± SD over seeds; comparisons are macro-F1 by project-clustered paired bootstrap, with k/3 the seeds "
             "whose interval excludes zero.", "",
             "**Raw is the primary column** (project decision, 2026-10-29). In each direction one arm's BCTS is fitted on "
             "FlakeBench's validation folds, which hold only 24–37 tests in the mapped classes, with no OD test in two "
             "folds; fold 2's fit is degenerate on every seed (the fit notes under each table). BCTS is reported beside "
             "raw, as planned, and flagged.", "",
             "**Lossy by construction.** The mapping drops time and NIO and merges async wait with concurrency. "
             "Category is close to project on ReproFlake: OD is 69% ormlite-core (85 of 123), TD 36 tests from 10 "
             "projects; NIO (95% junit-quickcheck) is excluded anyway. The class shares flip between the datasets "
             "(ID 16.5% of FlakeBench's mapped tests, 81.0% of ReproFlake's).", ""]
    for key, title in (("flakebench_to_reproflake", "FlakeBench models → ReproFlake"),
                       ("reproflake_to_flakebench", "ReproFlake models → FlakeBench")):
        lines += [f"## {title}", ""] + direction_md(results["main"][key]) + [""]
    lines += ["## Sensitivity: without concurrency", "",
              "The sensitivity (2026-10-29): FlakeBench's concurrency maps to nothing, so TD is async wait alone.", ""]
    for key, title in (("flakebench_to_reproflake", "FlakeBench models → ReproFlake"),
                       ("reproflake_to_flakebench", "ReproFlake models → FlakeBench")):
        lines += [f"### {title}", ""] + direction_md(results["without_concurrency"][key]) + [""]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ds = {n: Dataset(n) for n in LOADERS}
    results = {v: {f"{s}_to_{OTHER[s]}": score_direction(ds[s], ds[OTHER[s]], v) for s in ds} for v in VARIANTS}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "transfer.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    (OUT / "transfer.md").write_text(report(results, (OUT / "mapping.md").read_text(encoding="utf-8")),
                                     encoding="utf-8")
    for v in VARIANTS:
        for key, d in results[v].items():
            for model, r in d["models"].items():
                s = r["summary"]["bcts"]
                print(v, key, model, "transfer", _ms(s["transfer"]["macro_f1"]), "in", _ms(s.get("in_dataset", {}).get("macro_f1")),
                      "floor", f"{d['floors'][d['floors']['better']]:.3f}")


if __name__ == "__main__":
    main()
