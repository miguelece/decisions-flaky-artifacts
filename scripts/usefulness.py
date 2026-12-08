"""Is a model useful in absolute terms? Review budgets for detection, top-k for categorization.

Detection (FlakeBench, IDoFT), raw scores, the four test folds pooled into one ranking (each test once):
* precision among the top 1%, 5% and 10% of tests, i.e. flaky tests found per 100 reviewed, and recall at the same
  cut-offs (the share of all flaky tests found); a random review finds the base rate per 100 and recalls the
  cut-off share. Ties at the cut count fractionally (the expectation over orders of the tied tests): Jev rounds
  to 0.01 and the length baselines are coarse, so an arbitrary order would move the numbers.
* Every saved detection model (the earlier score choices: Clef binary, Clef-flash and Jev six-way P(flaky) on
  FlakeBench, binary for all on IDoFT; Kev-4B's binary and six-way heads on FlakeBench) and both baselines; the
  best of each family by raw AUPRC is marked. CodeBERT CE on IDoFT has seed 42 only (`_xfb`, as in the IDoFT ->
  FlakeBench transfer).
* Sensitivity: per-fold budgets (the top share of each test fold, ranked by that fold's own model, summed), since
  pooling ranks four separately trained models' scores together.
Categorization (FlakeBench flaky tests, ReproFlake): top-1 and top-2 accuracy over the flaky categories'
probabilities, raw and BCTS (FlakeBench: fix-absent BCTS, ADR 0002 2026-10-26, and the per-category results'
`bcts_default` beside it), every model of the per-category results (`scripts/per_category.py` loads and calibrates
them), with the most common training category (top-1) and two most common (top-2) as floors. Tied categories at a cut get their expected share, as tied scores do in detection.
The plain sentences use Kev-4B for every dataset, fixed in advance (`SENTENCE_MODEL`).

Intervals: project-clustered bootstrap on the per-category results' resamples (`project_resamples`, 1,000, seed
20261013), of the mean over seeds for trained models (SD over seeds beside). The baseline marked "length + surface features" is the
logistic regression on length features plus six hand-built surface features of the test code (how the snippet
begins and ends); its other name stays out of anything shared.

    python scripts/usefulness.py         # -> results/usefulness/usefulness.{json,md}
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds, project_key
from src.eval.bootstrap import project_resamples
from src.pipeline import LOADERS, RUNS

OUT = ROOT / "results" / "usefulness"
CUTS = (0.01, 0.05, 0.10)
SEEDS = (42, 43, 44)
LENGTH = ROOT / "results" / "length_baselines"

# (family, name, source): source is ("run", run, head, seeds), ("hosted", model, question) or ("csv", file).
DETECTION = {
    "flakebench": [
        ("CodeBERT", "CodeBERT CE", ("run", "codebert_ce", "binary", SEEDS)),
        ("FlakyLens", "FlakyLens focal", ("run", "codebert_focal_flakebench", "binary", SEEDS)),   # FL, project decision 2026-11-24
        ("Laya", "RLCD Laya-512", ("run", "laya512_rlcd_advnone", "binary", SEEDS)),
        ("Laya", "CE-only Laya-512", ("run", "laya512_ce", "binary", SEEDS)),
        ("Kev", "Kev-4B (binary head)", ("run", "kev4b", "binary", SEEDS)),
        ("Kev", "Kev-4B (six-way head)", ("run", "kev4b_sixway", "sixway", SEEDS)),
        ("Clef", "Clef (six-way P(flaky))", ("hosted", "clef", "category")),   # one Clef score (project decision, 2026-11-01)
        ("Clef", "Clef-flash (six-way P(flaky))", ("hosted", "clef-flash", "category")),
        ("Jev", "Jev (six-way P(flaky))", ("hosted", "jev", "category")),
        ("baseline", "Length-only", ("csv", "predictions_flakebench_fresh_length.csv")),
        ("baseline", "Length + surface features", ("csv", "predictions_flakebench_fresh_length_plus_boundary.csv")),
    ],
    "idoft": [
        ("CodeBERT", "CodeBERT CE (seed 42)", ("run", "codebert_ce_idoft_xfb", "binary", (42,))),
        ("FlakyLens", "FlakyLens focal", ("run", "codebert_focal_idoft_xfb", "binary", SEEDS)),
        ("Laya", "RLCD Laya-512", ("run", "laya512_rlcd_advnone_idoft_xfb", "binary", SEEDS)),
        ("Laya", "CE-only Laya-512", ("run", "laya512_ce_idoft_xfb", "binary", SEEDS)),
        ("Kev", "Kev-4B", ("run", "kev4b_idoft_xfb", "binary", SEEDS)),
        ("Clef", "Clef", ("hosted", "clef", "flaky")),
        ("Clef", "Clef-flash", ("hosted", "clef-flash", "flaky")),
        ("Jev", "Jev", ("hosted", "jev", "flaky")),
        ("baseline", "Length-only", ("csv", "predictions_idoft_fresh_length.csv")),
        ("baseline", "Length + surface features", ("csv", "predictions_idoft_fresh_length_plus_boundary.csv")),
    ],
}
def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


per_category = _module("per_category")     # Ranking (weighted AUPRC) and the categorization loaders


# ---------------------------------------------------------------- review budgets on a fixed ranking

class Budget:
    """One score column sorted once into groups of tied scores. `found(y, w, frac)` is the expected weight of
    flaky tests among the top `frac` of the total weight, the tied group at the cut counted in proportion."""

    def __init__(self, score):
        score = np.asarray(score, float)
        self.order = np.argsort(-score, kind="mergesort")
        s = score[self.order]
        self.last = np.r_[np.nonzero(np.diff(s))[0], len(s) - 1]

    def found(self, y, w, frac):
        W = np.cumsum(w[self.order])[self.last]
        F = np.cumsum((w * y)[self.order])[self.last]
        n = frac * W[-1]
        g = int(np.searchsorted(W, n, side="left"))          # first group whose cumulative weight reaches n
        W0, F0 = (W[g - 1], F[g - 1]) if g > 0 else (0.0, 0.0)
        gw = W[g] - W0
        return float(F0 + ((F[g] - F0) * (n - W0) / gw if gw > 0 else 0.0)), float(n)


def detection_stats(budget, ranking, y, w, reverse=None, fold=None):
    """Precision, flaky per 100 reviewed and recall at each cut, plus AUPRC (weighted, `per_category.Ranking`).
    With `reverse` (a Budget on the negated scores), the same for non-flaky tests among the least suspicious ones:
    on IDoFT, 85% flaky, that minority is the useful one to find. With `fold`, also the per-fold budget (sensitivity):
    the top share of each test fold, ranked by that fold's own model, summed over folds (`_pf` keys)."""
    out = {"auprc": ranking.ap(y, w)}
    for side, b, target in (("top", budget, y), ("bottom", reverse, 1 - y)):
        if b is None:
            continue
        total, what = float(np.sum(w * target)), "" if side == "top" else "nonflaky_"
        for frac in CUTS:
            key = f"{side}{int(round(100 * frac))}"
            variants = [("", [w])] + ([("_pf", [w * (fold == k) for k in np.unique(fold)])] if fold is not None else [])
            for sfx, weights in variants:
                f, n = map(sum, zip(*(b.found(target, ww, frac) for ww in weights)))
                out[f"{key}{sfx}|{what}precision"] = f / n if n > 0 else None
                out[f"{key}{sfx}|{what}per_100_reviewed"] = 100 * f / n if n > 0 else None
                out[f"{key}{sfx}|{what}recall"] = f / total if total > 0 else None
            out[f"{key}|reviewed"] = frac * float(np.sum(w))
    return out


def topk_stats(P, y, cats, flaky, w):
    """Top-1 and top-2 accuracy over the `cats` columns on flaky tests. Where the true category ties with others it
    gets its expected share, as if tied categories were ordered at random (the rule of `Budget.found`): it occupies
    positions a+1..a+b, a = categories scored strictly higher, b = categories tied with it (itself included)."""
    S = P[:, cats]
    sy = S[np.arange(len(y)), [cats.index(v) if v in cats else 0 for v in y]]
    a = (S > sy[:, None]).sum(1)
    b = (S == sy[:, None]).sum(1)
    wf = w * flaky
    tot = float(np.sum(wf))
    if tot <= 0:
        return {"top1": None, "top2": None}
    return {f"top{k}": float(np.sum(wf * np.clip((k - a) / b, 0.0, 1.0)) / tot) for k in (1, 2)}


def seed_bootstrap(stat_fns, n, resamples):
    """{key: {point, sd, lo, hi, dropped, per_seed}} of the mean over `stat_fns` ({seed: f(w) -> dict})."""
    ones = np.ones(n)
    points = {s: f(ones) for s, f in stat_fns.items()}
    keys = list(next(iter(points.values())))
    draws = {k: [] for k in keys}
    for idx in resamples:
        w = np.bincount(idx, minlength=n).astype(float)
        per = [f(w) for f in stat_fns.values()]
        for k in keys:
            v = [d[k] for d in per]
            draws[k].append(np.nan if any(x is None for x in v) else float(np.mean(v)))
    out = {}
    for k in keys:
        pv = [points[s][k] for s in stat_fns]
        point = None if any(x is None for x in pv) else float(np.mean(pv))
        vals = np.asarray(draws[k], float)
        kept = vals[~np.isnan(vals)]
        lo, hi = (np.quantile(kept, [0.025, 0.975]) if len(kept) else (np.nan, np.nan))
        out[k] = {"point": point, "sd": float(np.std(pv, ddof=1)) if len(pv) > 1 and point is not None else None,
                  "lo": float(lo), "hi": float(hi), "dropped": int(len(vals) - len(kept)),
                  "per_seed": {str(s): points[s][k] for s in stat_fns}}
    return out


# ---------------------------------------------------------------- detection loading

def _read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_scores(run, head, seed):
    """{test_id: raw P(flaky)} over the run's four test folds."""
    out = {}
    for k in range(1, 5):
        for r in _read_jsonl(RUNS / run / f"fold{k}_seed{seed}" / "predictions_test.jsonl"):
            p = r["probs"]
            out[r["test_id"]] = float(p[1] if head == "binary" else 1.0 - p[0])
    return out


def hosted_scores(model, question, hosted_zeroshot):
    """{test_id: raw P(flaky)} from the hosted models' answers: P(true) for the binary question, 1 - P(non-flaky)
    for six-way."""
    ans, _ = hosted_zeroshot.answers(model, hosted_zeroshot.OUT)
    return {t: float(p[1] if question == "flaky" else 1.0 - p[0]) for (t, q), p in ans.items() if q == question}


def csv_scores(name):
    with open(LENGTH / name, encoding="utf-8", newline="") as f:
        return {r["test_id"]: float(r["p_flaky"]) for r in csv.DictReader(f)}


def detection_panel(dataset):
    recs = {r["test_id"]: r for r in LOADERS[dataset]()}
    fold_of = load_folds(dataset)["fold_of"]
    ids = sorted(fold_of)
    return (ids, np.array([recs[t]["label_binary"] for t in ids], float),
            np.array([project_key(recs[t]["project"]) for t in ids]), np.array([fold_of[t] for t in ids]))


def score_detection(dataset, hosted_zeroshot):
    ids, y, groups, fold = detection_panel(dataset)
    resamples = list(project_resamples(groups))
    out = {"n": len(ids), "n_flaky": int(y.sum()), "base_rate": float(y.mean()), "models": {}}
    for family, name, src in DETECTION[dataset]:
        if src[0] == "run":
            maps = {s: run_scores(src[1], src[2], s) for s in src[3]}
        elif src[0] == "hosted":
            maps = {"zero-shot": hosted_scores(src[1], src[2], hosted_zeroshot)}
        else:
            maps = {"fit": csv_scores(src[1])}
        fns = {}
        for s, m in maps.items():
            missing = set(ids) - set(m)
            if missing:
                raise ValueError(f"{dataset} {name} seed {s}: {len(missing)} tests without a score")
            score = np.array([m[t] for t in ids])
            budget, ranking, reverse = Budget(score), per_category.Ranking(score), Budget(-score)
            fns[s] = (lambda b, r, v: lambda w: detection_stats(b, r, y, w, v, fold))(budget, ranking, reverse)
        out["models"][name] = {"family": family, "seeds": [str(s) for s in maps], **seed_bootstrap(fns, len(ids), resamples)}
        print(f"  {dataset} {name}", flush=True)
    best = {}
    for name, m in out["models"].items():
        f = m["family"]
        if f != "baseline" and (f not in best or m["auprc"]["point"] > out["models"][best[f]]["auprc"]["point"]):
            best[f] = name
    out["best_of_family"] = best
    return out


# ---------------------------------------------------------------- categorization

def topk_floors(panel):
    """Top-1 / top-2 accuracy of always answering the test fold's most common (two most common) training categories,
    and the expected top-1 accuracy of drawing at the training shares."""
    fl = np.nonzero(panel.flaky)[0]
    y, fold = panel.y[fl], panel.fold[fl]
    cats = np.asarray(panel.cats)
    first = np.array([cats[np.argsort(-panel.train_counts[k], kind="mergesort")[0]] for k in fold])
    second = np.array([cats[np.argsort(-panel.train_counts[k], kind="mergesort")[1]] for k in fold])
    second_by_fold = {int(k): panel.labels[cats[np.argsort(-panel.train_counts[k], kind="mergesort")[1]]]
                      for k in panel.folds}
    share = np.array([panel.train_counts[k][panel.cats.index(c)] / panel.train_counts[k].sum() for k, c in zip(fold, y)])
    counts = np.bincount(y, minlength=max(panel.cats) + 1)[panel.cats]
    top2_overall = [panel.cats[i] for i in np.argsort(-counts, kind="mergesort")[:2]]
    return {"majority_top1": float(np.mean(first == y)), "majority_top2": float(np.mean((first == y) | (second == y))),
            "drawn_top1": float(share.mean()), "largest_share": float(counts.max() / len(y)),
            "largest": panel.labels[panel.cats[int(counts.argmax())]],
            # A reference, not a floor: it uses the evaluated tests' own shares.
            "two_largest_overall_top2": float(np.isin(y, top2_overall).mean()),
            "two_largest_overall": [panel.labels[c] for c in top2_overall], "second_by_fold": second_by_fold}


def score_categorization(panel, models, resamples):
    out = {"n_flaky": int(panel.flaky.sum()), "floors": topk_floors(panel), "models": {}}
    flaky = panel.flaky.astype(float)
    for name, m in models.items():
        res = {"kind": m["kind"], "seeds": [str(s) for s in m["per_seed"]]}
        for meth in sorted({k for d in m["per_seed"].values() for k in d}):
            fns = {s: (lambda P: lambda w: topk_stats(P, panel.y, panel.cats, flaky, w))(d[meth])
                   for s, d in m["per_seed"].items()}
            res[meth] = seed_bootstrap(fns, len(panel.ids), resamples)
        out["models"][name] = res
        print(f"  {panel.name} {name}", flush=True)
    return out


# ---------------------------------------------------------------- report

def cell(s, nd=3, scale=1.0):
    if s is None or s["point"] is None:
        return "—"
    sd = f" (SD {scale * s['sd']:.{nd}f})" if s.get("sd") is not None else ""
    return f"{scale * s['point']:.{nd}f} [{scale * s['lo']:.{nd}f}, {scale * s['hi']:.{nd}f}]{sd}"


DATASET_NAMES = {"flakebench": "FlakeBench", "idoft": "IDoFT (binary subset)"}


# The plain sentences use one model fixed in advance, Kev-4B, the model carried forward from the earlier detection
# results, so no sentence picks its model on the tests it reports.
SENTENCE_MODEL = {"flakebench": "Kev-4B (binary head)", "idoft": "Kev-4B", "FlakeBench": "Kev-4B", "ReproFlake": "Kev-4B"}


def _n(x, scale=100):
    return f"{scale * x:.0f}"


def detection_sentence(name, res):
    who = SENTENCE_MODEL[name]
    m = res["models"][who]
    base = res["base_rate"]
    if base > 0.5:                               # IDoFT: the non-flaky tests are the minority worth finding
        nf = res["n"] - res["n_flaky"]
        cap = min(1.0, 0.05 * res["n"] / nf)
        r = m["bottom5|nonflaky_recall"]
        return (f"IDoFT: {_n(base)} of every 100 tests are flaky because its non-flaky tests are mostly the fixed versions "
                f"of its flaky tests, so these numbers ask whether a model can tell a fixed test from a flaky one, not "
                f"how it would do in a real project. Among the 5% of tests that {who} rates least likely to be flaky, "
                f"{m['bottom5|nonflaky_per_100_reviewed']['point']:.0f} of every 100 are non-flaky (random: "
                f"{_n(1 - base)}), which finds {_n(r['point'])} of every 100 non-flaky tests (at most {_n(cap)} can be "
                f"found with that budget; between about {_n(r['lo'])} and {_n(r['hi'])} depending on which projects are "
                f"in the data). Its 5% most suspicious tests are {m['top5|per_100_reviewed']['point']:.1f} in 100 flaky "
                f"(random: {_n(base)}).")
    r = m["top5|recall"]
    p = m["top5|per_100_reviewed"]["point"]
    return (f"FlakeBench ({100 * base:.1f} of every 100 tests flaky): reviewing the 5% of tests (about "
            f"{0.05 * res['n']:.0f}) that {who.split(' (')[0]}, a fine-tuned model, rates most likely to be flaky finds "
            f"{_n(r['point'])} of every 100 flaky tests (between about {_n(r['lo'])} and {_n(r['hi'])} depending on which "
            f"projects are in the data; a random 5% finds 5), on average over three training runs. {p:.0f} of every "
            f"100 tests reviewed are flaky (random: {100 * base:.0f}), so about {round((100 - p) / 20):.0f} of every 5 "
            f"reviewed are false alarms.")


def categorization_sentence(name, res):
    who = SENTENCE_MODEL[name]
    raw, cal = res["models"][who]["raw"], res["models"][who]["bcts"]
    fl = res["floors"]
    if name == "FlakeBench":
        hosted = [n for n in ("Clef", "Jev") if n in res["models"]]
        # Every hosted value carries its interval, before and after calibration. "Similar" would be an equivalence
        # claim, so the sentence states only that the paired differences include zero (`scripts/top_pairs.py`).
        iv = lambda v: f"{_n(v['point'])} ({_n(v['lo'])} to {_n(v['hi'])})"
        return (f"FlakeBench: given a test already known to be flaky, and looking only at its five causes, {who}'s first "
                f"guess is right for {_n(raw['top1']['point'])} of every 100 (between about {_n(raw['top1']['lo'])} and "
                f"{_n(raw['top1']['hi'])}) and its top two for {_n(raw['top2']['point'])}, before calibration; after "
                f"calibration (BCTS) {_n(cal['top1']['point'])} and {_n(cal['top2']['point'])}. Always answering the most "
                f"common cause gets {_n(fl['majority_top1'])}, and the two most common {_n(fl['majority_top2'])}. The "
                f"zero-shot {' and '.join(hosted)} get the first guess right for "
                + " and ".join(iv(res["models"][n]["raw"]["top1"]) for n in hosted) + " before calibration, and "
                + " and ".join(iv(res["models"][n]["bcts"]["top1"]) for n in hosted)
                + f" after; their paired differences with {who} include zero either way.")
    second = sorted(set(fl["second_by_fold"].values()))
    return (f"ReproFlake: no model's first guess clearly beats always answering the most common cause ({fl['largest']}, "
            f"{_n(fl['majority_top1'])} of 100): {who}'s is right for {_n(raw['top1']['point'])} before calibration and "
            f"{_n(cal['top1']['point'])} after. Its top two guesses are right for {_n(raw['top2']['point'])} (after "
            f"calibration {_n(cal['top2']['point'])}), against {_n(fl['majority_top2'])} for the two causes most common in "
            f"training. That floor is low because the second most common training cause ({', '.join(second)} by fold) is "
            f"not the second most common among the tested ones; always answering the two most common causes overall "
            f"({' or '.join(fl['two_largest_overall'])}) would give {_n(fl['two_largest_overall_top2'])}, a reference that "
            f"uses the tested tests' own shares.")


TERMS = ["- **AUPRC**: area under the precision-recall curve, ranking quality; a random ranking scores the base rate.",
         "- **Raw / BCTS**: the model's own probabilities / after bias-corrected temperature scaling (one temperature "
         "and one bias per category, fitted on each fold's validation tests).",
         "- **IDoFT**: the International Dataset of Flaky Tests, here its binary subset, whose non-flaky tests are mostly "
         "fixed versions of its flaky tests.",
         "- **P(flaky)**: a model's probability that a test is flaky. **Binary / six-way head**: Kev-4B trained to answer "
         "flaky or not, or to name the category (P(flaky) = 1 - P(non-flaky)).",
         "- **Top-1 / top-2 accuracy**: the true cause is the model's most probable / one of its two most probable.",
         "- **CE**: cross-entropy. **SD**: standard deviation over three training seeds; the hosted, zero-shot models "
         "(Clef, Clef-flash, Jev) answer once and have none.",
         "- **Length + surface features**: a logistic regression on length features plus six hand-built surface "
         "features of the test code (how the snippet begins and ends). **Length-only**: the same on length alone (on "
         "ReproFlake, a four-way logistic regression on length features)."]


def render(result):
    L = ["# Absolute usefulness", "",
         "Generated by `scripts/usefulness.py`. Each cell is a point value with its 95% project-clustered interval "
         "(1,000 resamples of whole projects); fine-tuned models are the mean over seeds 42-44, SD over seeds after it. "
         "The intervals are not tests: claims that one model beats another or random need paired intervals (per seed, "
         "k/3). The \"random review\" rows are fixed reference values.", "",
         "Detection ranks the four test folds' tests together, each scored by the model trained without that fold, on "
         "raw scores; \"per-fold\" ranks each fold by its own model and sums (a sensitivity). Where tied scores straddle "
         "a cut-off, or tied categories straddle top-1 / top-2, the expected share is counted, as if ties were ordered at "
         "random. ★ marks the best of its family by raw AUPRC on these same tests (a summary, not a held-out choice). "
         "The plain sentences all use Kev-4B, fixed in advance.", "", "## Terms", ""] + TERMS + ["", "## In plain words", ""]
    L += [f"- {detection_sentence(d, r)}" for d, r in result["detection"].items()]
    L += [f"- {categorization_sentence(d, r)}" for d, r in result["categorization"].items()]
    for d, res in result["detection"].items():
        L += ["", f"## Detection: {DATASET_NAMES[d]} ({res['n']:,} tests, {res['n_flaky']:,} flaky, base rate "
                  f"{res['base_rate']:.3f})", "",
              "Per budget: flaky tests found per 100 reviewed (= precision × 100) and recall (the share of all flaky "
              "tests found). The top 1% / 5% / 10% is about "
              + " / ".join(f"{frac * res['n']:.0f}" for frac in CUTS) + " tests.", "",
              "| Model | AUPRC | Top 1%: per 100 | Top 1%: recall | Top 5%: per 100 | Top 5%: recall | "
              "Top 10%: per 100 | Top 10%: recall |", "|---|---|---|---|---|---|---|---|"]
        best = set(res["best_of_family"].values())
        for name, m in res["models"].items():
            star = " ★" if name in best else ""
            L.append(f"| {name}{star} | {cell(m['auprc'])} | "
                     + " | ".join(f"{cell(m[f'top{c}|per_100_reviewed'], 1)} | {cell(m[f'top{c}|recall'])}"
                                  for c in (1, 5, 10)) + " |")
        L.append(f"| *random review* | {res['base_rate']:.3f} | "
                 + " | ".join(f"{100 * res['base_rate']:.1f} | {frac:.3f}" for frac in CUTS) + " |")
        L += ["", "Per-fold budgets (sensitivity), flaky found per 100 reviewed: pooled → per-fold.", "",
              "| Model | Top 1% | Top 5% | Top 10% |", "|---|---|---|---|"]
        for name, m in res["models"].items():
            L.append(f"| {name} | " + " | ".join(
                f"{m[f'top{c}|per_100_reviewed']['point']:.1f} → {m[f'top{c}_pf|per_100_reviewed']['point']:.1f}"
                for c in (1, 5, 10)) + " |")
        if res["base_rate"] > 0.5:
            nf = res["n"] - res["n_flaky"]
            caps = " / ".join(f"{min(1.0, frac * res['n'] / nf):.3f}" for frac in CUTS)
            L += ["", f"Least suspicious first: non-flaky tests ({nf:,}, the minority here) found per 100 reviewed among "
                      f"the 1% / 5% / 10% of tests with the lowest P(flaky), and their recall (at most {caps} with those "
                      "budgets). Forward recall above is capped near the budget for the same reason.", "",
                  "| Model | Bottom 1%: non-flaky per 100 | recall | Bottom 5%: non-flaky per 100 | recall | "
                  "Bottom 10%: non-flaky per 100 | recall |", "|---|---|---|---|---|---|---|"]
            for name, m in res["models"].items():
                L.append(f"| {name} | " + " | ".join(
                    f"{cell(m[f'bottom{c}|nonflaky_per_100_reviewed'], 1)} | {cell(m[f'bottom{c}|nonflaky_recall'])}"
                    for c in (1, 5, 10)) + " |")
            L.append("| *random review* | " + " | ".join(f"{100 * (1 - res['base_rate']):.1f} | {frac:.3f}"
                                                         for frac in CUTS) + " |")
    for d, res in result["categorization"].items():
        fl = res["floors"]
        L += ["", f"## Categorization: {d} ({res['n_flaky']:,} flaky tests; top-k over the flaky categories only)", "",
              "| Model | Method | Top-1 accuracy | Top-2 accuracy |", "|---|---|---|---|"]
        for name, m in res["models"].items():
            for meth in ("raw", "bcts", "bcts_default"):
                if meth in m:
                    L.append(f"| {name} | {meth} | {cell(m[meth]['top1'])} | {cell(m[meth]['top2'])} |")
        L.append(f"| *most common training category (two most common)* | — | {fl['majority_top1']:.3f} | "
                 f"{fl['majority_top2']:.3f} |")
        L.append(f"| *drawn at training shares* | — | {fl['drawn_top1']:.3f} | — |")
        notes = []
        if any("bcts_default" in m for m in res["models"].values()):
            notes.append("`bcts` keeps a category's bias at 0 in a fold whose validation tests hold none of it (test order "
                         "dependency in folds 2 and 4; ADR 0002, 2026-10-26). `bcts_default` is the original BCTS, "
                         "which drives that category's probability to about 0 there, kept for continuity.")
        if fl["largest_share"] > 0.5:
            best1 = max(m[meth]["top1"]["point"] for m in res["models"].values() for meth in ("raw", "bcts") if meth in m)
            notes.append(f"{fl['largest']} holds {fl['largest_share']:.0%} of these tests, and always answering it scores "
                         f"{fl['majority_top1']:.3f} top-1; no model and method does better than {best1:.3f}, and the "
                         "hosted models' raw answers are well below it until calibrated. Top-2 accuracy and the "
                         "per-category macro-F1 (each category weighted equally) separate the models better. The "
                         f"two-most-common floor is low because the second most common "
                         f"training category per fold ({', '.join(f'{k}: {v}' for k, v in fl['second_by_fold'].items())}) "
                         f"is rare among the tested ones; answering {' or '.join(fl['two_largest_overall'])} for every "
                         f"test would give {fl['two_largest_overall_top2']:.3f} (a reference using the tested shares).")
        if notes:
            L += [""] + notes
    return "\n".join(L) + "\n"


def main(out=OUT):
    hosted_zeroshot = _module("hosted_zeroshot_score")
    result = {"cuts": list(CUTS), "detection": {}, "categorization": {}}
    for dataset in ("flakebench", "idoft"):
        print(f"detection {dataset}", flush=True)
        result["detection"][dataset] = score_detection(dataset, hosted_zeroshot)
    fb, by_id, folds = per_category.flakebench_panel()
    result["categorization"]["FlakeBench"] = score_categorization(fb, per_category.flakebench_models(fb, by_id, folds),
                                                                  list(project_resamples(fb.groups)))
    reproflake_scores = _module("reproflake_scores")
    rf, data = per_category.reproflake_panel(reproflake_scores)
    rf_models = per_category.reproflake_models(rf, data, reproflake_scores)
    result["categorization"]["ReproFlake"] = score_categorization(rf, rf_models,
                                                                  list(project_resamples(rf.groups)))
    out.mkdir(parents=True, exist_ok=True)
    (out / "usefulness.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "usefulness.md").write_text(render(result), encoding="utf-8")


if __name__ == "__main__":
    main()
