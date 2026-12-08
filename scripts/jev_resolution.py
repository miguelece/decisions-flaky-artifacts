"""Write-up A26: Jev's resolution: clip, ties and bins (the working notes).

Jev returns probabilities rounded to 0.01, 0.00 and 1.00 included. The calibrators take log-probabilities, so a
0.00 needs a floor, the clip: 0.005 for Jev (a rounded 0.00 means "below 0.005"), 1e-6 for Clef and Clef-flash
(`scripts/hosted_zeroshot_score.py::CLIP`, `scripts/reproflake_scores.py::CLIP`, ADR 0002's hosted-model amendment).

  (a) clips     for each saved artifact that holds a Jev calibrated number: the commit that last wrote it, and Jev's
                clip in every scorer it reads, at that commit (read-only git).
  (b) clip      Jev's Platt rows (detection, N2's input: FlakeBench six-way P(flaky), IDoFT binary) and BCTS rows
                (FlakeBench six-way: fix-absent and the preliminary default fit; ReproFlake four-way, fix-absent) at
                clips 1e-6, 0.001, 0.005 and 0.01, and the verdicts they feed: A2's ReproFlake ranks and its Kev-4B
                minus Jev pair, S1's FlakeBench ranks, F6's top-1 and top-2 beside Clef, A18's coverage. Every other
                model keeps its published value. The published clip must first reproduce every Jev value it touches
                to 1e-9, or the script stops.
  (c) ties      per dataset and score: distinct values, the largest tie block's share, counts at 0.00 and 1.00; and
                equal-mass ECE bins: edges that fall inside a tie block, tests in blocks split by an edge, and ECE
                as computed (a stable sort, so test-id order places tied tests) beside random orders within ties
                and whole blocks kept in one bin.
  (d) tie rule  top-1 and top-2 under the published rule (a tied true category gets its expected share), with ties
                counted as hits and as misses, for Jev and Clef: the sentence for each table note.

CPU only, on saved answers and predictions; nothing is re-queried or retrained.
    python scripts/jev_resolution.py      # -> results/jev_resolution/a26.{json,md}
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

# One BLAS thread per process, before numpy: C1's worker pool runs many small fits (A13's measured trap).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds
from src.eval.metrics import N_BINS, bin_ids, brier, ece
from src.pipeline import LOADERS

OUT = ROOT / "results" / "jev_resolution"
CLIPS = (1e-6, 0.001, 0.005, 0.01)
PUBLISHED_CLIP = 0.005
CHECK_TOL = 1e-9
TIE_ORDERS = 1000
TIE_SEED = 20261111
TOPK = (1, 2)

# Saved artifacts with a Jev calibrated number, the scorer that wrote each, and the scripts whose CLIP it reads.
E13_SRC, T7_SRC, T_SRC = "scripts/hosted_zeroshot_score.py", "scripts/reproflake_scores.py", "scripts/category_transfer_score.py"
ARTIFACTS = [
    ("Preliminary E13 (X6)", "results/hosted_zeroshot/zeroshot.json", "scripts/hosted_zeroshot_score.py", (E13_SRC,)),
    ("Preliminary T2 (six-way vs binary P(flaky))", "results/hosted_score/hosted_score.json", "scripts/hosted_score.py", (E13_SRC,)),
    ("Preliminary T3 (category metrics)", "results/category_metrics/category_metrics.json", "scripts/category_metrics.py", (E13_SRC,)),
    ("Preliminary T7 (prevalence)", "results/prevalence/prevalence.json", "scripts/prevalence.py", (E13_SRC,)),
    ("Preliminary T9 (decisions)", "results/decisions/decisions.json", "scripts/decisions.py", (E13_SRC,)),
    ("Preliminary T7 (ReproFlake, E17)", "results/reproflake/scores/scores.json", "scripts/reproflake_scores.py", (T7_SRC,)),
    ("F4 (per category)", "results/per_category/per_category.json", "scripts/per_category.py", (E13_SRC, T7_SRC)),
    ("F6 (usefulness)", "results/usefulness/usefulness.json", "scripts/usefulness.py", (E13_SRC, T7_SRC)),
    ("S (statistics)", "results/statistics/statistics.json", "scripts/writeup_statistics.py", (E13_SRC, T7_SRC)),
    ("F7 (IDoFT)", "results/context/score_idoft.json", "scripts/context_score.py", (E13_SRC, T7_SRC)),
    ("F7 (ReproFlake)", "results/context/score_reproflake.json", "scripts/context_score.py", (E13_SRC, T7_SRC)),
    ("G (figures)", "results/figures/figures.json", "scripts/figures.py", (T7_SRC,)),
    ("T (transfer)", "results/category_transfer/transfer.json", "scripts/category_transfer_score.py", (T_SRC,)),
    ("A2 (ReproFlake ID/OD/TD)", "results/reproflake_idodtd/reproflake_idodtd.json", "scripts/reproflake_idodtd.py", (E13_SRC, T7_SRC)),
    ("A13 (two-level intervals)", "results/two_level/two_level.json", "scripts/two_level.py", (E13_SRC, T7_SRC, T_SRC)),
    ("A18 (risk-coverage)", "results/risk_coverage/risk_coverage.json", "scripts/risk_coverage.py", (E13_SRC,)),
    ("J (Jev repeat)", "results/jev_repeat/repeat.json", "scripts/jev_repeat.py", (E13_SRC,)),
    ("C1 (combined model)", "results/combined_baseline/combined_baseline.json", "scripts/combined_baseline.py", (E13_SRC,)),
]


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- (a) which clip each artifact used

def jev_clip_in(source):
    """Jev's clip in a scorer's source text: "jev" in its `CLIP = {...}` line; without one, the single module-level
    `EPS = x` that clipped every hosted model alike (T7 before 2274814); None without either."""
    eps = None
    for line in (source or "").splitlines():
        if line.startswith("CLIP = {") and '"jev"' in line:
            return float(line.split('"jev":')[1].split("}")[0].split(",")[0])
        if line.startswith("EPS = "):
            eps = float(line.split("=")[1].split("#")[0])
    return eps


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def _show(git, commit, path):
    """The file at a commit, or None where it did not exist yet."""
    try:
        return git("show", f"{commit}:{path}")
    except subprocess.CalledProcessError:
        return None


def clip_record(artifacts=ARTIFACTS, git=_git):
    """Per artifact: the commit that last wrote it, its date, and Jev's clip in each scorer it reads, in the code at
    that commit (the code a run used is the commit's only when the run was committed with it: the logs say so)."""
    rows = []
    for what, path, writer, sources in artifacts:
        log = git("log", "-1", "--format=%h %cI", "--", path).split()
        if not log:
            rows.append({"what": what, "artifact": path, "writer": writer, "commit": None, "date": None, "clips": {}})
            continue
        commit, date = log
        clips = {src: jev_clip_in(_show(git, commit, src)) for src in sources}
        rows.append({"what": what, "artifact": path, "writer": writer, "commit": commit, "date": date, "clips": clips})
    return rows


def clip_history(git=_git):
    """Every commit that changed Jev's clip line in a scorer: (scorer, commit, date, clip before, clip after)."""
    out = []
    for src in (E13_SRC, T7_SRC, T_SRC):
        commits = git("log", "--format=%h %cI", "--reverse", "--", src).split("\n")
        before = None
        for c in filter(None, commits):
            h, d = c.split()
            now = jev_clip_in(_show(git, h, src))
            if now != before:
                out.append({"scorer": src, "commit": h, "date": d, "before": before, "after": now})
                before = now
    return out


# ---------------------------------------------------------------- (c) ties and equal-mass bins

def tie_facts(score):
    """Distinct values, the largest tie block's size and share, and counts exactly at 0.00 and 1.00."""
    s = np.asarray(score, float)
    vals, counts = np.unique(s, return_counts=True)
    return {"n": int(len(s)), "distinct": int(len(vals)), "largest_block": int(counts.max()),
            "largest_block_value": float(vals[counts.argmax()]), "largest_block_share": float(counts.max() / len(s)),
            "at_0": int(np.sum(s == 0.0)), "at_1": int(np.sum(s == 1.0))}


def split_blocks(score, n_bins=N_BINS):
    """Equal-mass bins (`src/eval/metrics.py::bin_ids`, scheme "mass") against tie blocks: the bin edges that fall
    inside a block of equal scores, and the tests in blocks spread over more than one bin."""
    s = np.asarray(score, float)
    b = bin_ids(s, n_bins, "mass")
    order = np.argsort(s, kind="mergesort")
    ss, bb = s[order], b[order]
    edges = np.nonzero(np.diff(bb))[0]                    # an edge sits between sorted positions i and i + 1
    inside = int(np.sum(ss[edges] == ss[edges + 1]))
    split = 0
    for v in np.unique(s):
        m = s == v
        if len(np.unique(b[m])) > 1:
            split += int(m.sum())
    return {"edges": int(len(edges)), "edges_inside_a_block": inside, "tests_in_split_blocks": split}


def ece_block_whole(score, target, n_bins=N_BINS):
    """Equal-mass ECE with each tie block kept whole: the block goes to the bin of its first test in sorted order."""
    s, t = np.asarray(score, float), np.asarray(target, float)
    b = bin_ids(s, n_bins, "mass")
    order = np.argsort(s, kind="mergesort")
    first = {}
    for i in order:
        first.setdefault(s[i], b[i])
    bw = np.array([first[v] for v in s])
    return float(sum((bw == k).mean() * abs(s[bw == k].mean() - t[bw == k].mean()) for k in np.unique(bw)))


def ece_tie_orders(score, target, n_orders=TIE_ORDERS, seed=TIE_SEED, n_bins=N_BINS):
    """Equal-mass ECE as computed (test-id order inside ties), its range over random orders within ties, and with
    tie blocks kept whole. Shuffling the input before the stable sort draws a random order within each block."""
    s, t = np.asarray(score, float), np.asarray(target, float)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_orders):
        p = rng.permutation(len(s))
        draws.append(ece(s[p], t[p], n_bins, "mass"))
    d = np.asarray(draws)
    return {"as_computed": ece(s, t, n_bins, "mass"), "random_min": float(d.min()), "random_max": float(d.max()),
            "random_mean": float(d.mean()), "blocks_whole": ece_block_whole(s, t, n_bins),
            "width": ece(s, t, n_bins, "width")}


# ---------------------------------------------------------------- (d) top-k under three tie rules

def topk_rules(P, y, cats, flaky, ks=TOPK):
    """Top-k accuracy over the `cats` columns on flaky tests under four rules for a true category tied with others
    at the cut: expected share (F6's published rule, `usefulness.py::topk_stats`), counted as a hit, as a miss,
    and the column order a stable sort gives (ties broken by category order, as a plain argsort does). Also the
    share of flaky tests whose true category straddles each cut."""
    S = np.asarray(P, float)[:, cats]
    col = np.array([cats.index(v) if v in cats else 0 for v in y])
    sy = S[np.arange(len(y)), col]
    a = (S > sy[:, None]).sum(1)                       # categories strictly above the true one
    b = (S == sy[:, None]).sum(1)                      # tied with it, itself included
    before = ((S == sy[:, None]) & (np.arange(len(cats))[None, :] < col[:, None])).sum(1)
    f = np.asarray(flaky, bool)
    out = {}
    for k in ks:
        out[f"top{k}"] = {"expected": float(np.mean(np.clip((k - a[f]) / b[f], 0.0, 1.0))),
                          "ties_hit": float(np.mean(a[f] < k)),
                          "ties_miss": float(np.mean(a[f] + b[f] <= k)),
                          "column_order": float(np.mean(a[f] + before[f] < k)),
                          "straddling": float(np.mean((a[f] < k) & (a[f] + b[f] > k)))}
    return out


# ---------------------------------------------------------------- shared metrics

def brier_skill_own_share(p, y, fold):
    """Binary Brier skill against each test fold's own flaky share (A17's rule, `metric_definitions.py`)."""
    p, y, fold = np.asarray(p, float), np.asarray(y, float), np.asarray(fold)
    r = np.zeros(len(y))
    for g in np.unique(fold):
        r[fold == g] = y[fold == g].mean()
    ref = float(np.mean((r - y) ** 2))
    return None if ref == 0 else 1.0 - brier(p, y) / ref


# ---------------------------------------------------------------- inputs

class Inputs:
    """Every saved input, loaded once: modules (their CLIP dicts are set per clip), panels, labels and answers."""

    def __init__(self):
        self.F4 = _module("per_category")
        self.F6 = _module("usefulness")
        self.S = _module("writeup_statistics")
        self.A18 = _module("risk_coverage")
        self.A3 = _module("top_pairs")
        self.A23 = _module("equivalence")
        self.base = None                               # every model's saved rows, for A3's tables (built once)
        self.kev = None
        self.E13 = _module("hosted_zeroshot_score")
        self.T7 = self.F4._module("reproflake_scores")
        self.fb, self.fb_by_id, self.fb_folds = self.F4.flakebench_panel()
        self.rf, self.data = self.F4.reproflake_panel(self.T7)
        self.idoft_by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
        self.idoft_folds = load_folds("idoft")
        self.ans = {m: self.E13.answers(m, self.E13.OUT)[0] for m in ("jev", "clef")}
        self.published = {"a2": _json("results/reproflake_idodtd/reproflake_idodtd.json"), "a18": _json("results/risk_coverage/risk_coverage.json"),
                          "a3": _json("results/top_pairs/top_pairs.json"), "a23": _json("results/equivalence/equivalence.json"),
                          "a9": _json("results/fold_detection/fold_detection.json"), "f6": _json("results/usefulness/usefulness.json"),
                          "s": _json("results/statistics/statistics.json"), "t7": _json("results/reproflake/scores/scores.json")}

    def set_clip(self, clip):
        self.E13.CLIP["jev"] = clip
        self.T7.CLIP["jev"] = clip


def _json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- (b) Jev's rows at one clip

DETECTION = {"flakebench": ("category", "fb_by_id", "fb_folds"), "idoft": ("flaky", "idoft_by_id", "idoft_folds")}


def detection_rows(inp, dataset):
    """Raw and Platt P(flaky) (`E13.pooled_detection`, N2) with A18's selective metrics, AUPRC, Brier and ECE."""
    question, by_attr, fold_attr = DETECTION[dataset]
    by_id, folds = getattr(inp, by_attr), getattr(inp, fold_attr)
    ids, probs = inp.E13.pooled_detection("jev", question, inp.ans["jev"], by_id, folds)
    y = np.array([by_id[t]["label_binary"] for t in ids], float)
    fold = np.array([folds["fold_of"][t] for t in ids])
    out = {}
    for m in ("raw", "platt"):
        p = np.asarray(probs[m], float)
        r = {k: v for k, v in inp.A18.evaluate(p, y, inp.A18.RISKS[dataset]).items() if not k.startswith("curve")}
        rank = inp.F4.Ranking(p)
        r["auprc_pooled"] = rank.ap(y, np.ones(len(y)))
        r["auprc_fold"] = float(np.mean([rank.ap(y, (fold == k).astype(float)) for k in sorted(set(fold.tolist()))]))
        r["brier"] = brier(p, y)
        r["brier_skill"] = brier_skill_own_share(p, y, fold)
        r["ece_width"] = ece(p, y, N_BINS, "width")
        r["ece_mass"] = ece(p, y, N_BINS, "mass")
        out[m] = r
    return out, {"ids": ids, "y": y, "fold": fold, "p": {m: np.asarray(probs[m], float) for m in probs}}


def flakebench_sixway(inp, model):
    """`per_category.py::flakebench_models`'s hosted entry (default=True) for one model at the current clips."""
    E13, F4, panel, folds = inp.E13, inp.F4, inp.fb, inp.fb_folds
    ans = inp.ans[model]
    ids, probs, _, _ = E13.pooled(model, "flakebench", "category", ans, inp.fb_by_id, folds)
    logit = lambda t: E13.log_probs(np.asarray(ans[t, "category"], float), E13.CLIP[model])
    val = {k: {t: logit(t) for t in folds["validation"][str(k)]} for k in range(1, 5)}
    test = {k: {t: logit(t) for t, f in folds["fold_of"].items() if f == k} for k in range(1, 5)}
    return {"raw": F4.aligned(panel, ids, probs["raw"]),
            "bcts": F4.fix_absent_probs(panel, inp.fb_by_id, folds, val, test),
            "bcts_default": F4.aligned(panel, ids, probs["bcts"])}


def reproflake_fourway(inp, model):
    raw, cal, _ = inp.T7.probabilities(inp.T7.hosted_logits(model, inp.data), inp.data)
    return {"raw": raw, "bcts": cal}


def macro_point(S, P, panel, keep, cats):
    """A2's and S1's macro-F1 point: argmax over `cats`, on the tests in `keep` (`writeup_statistics.py::F1Bank`)."""
    return float(S.F1Bank(S.argmax_labels(P, cats)[None], panel.y, keep, cats).macro(np.ones(len(panel.ids)))[0])


def rf_scopes(panel):
    NIO = panel.labels.index("NIO")
    return {"four_way": (np.ones(len(panel.ids), bool), list(panel.cats)),
            "idodtd": (panel.flaky & (panel.y != NIO), [c for c in panel.cats if c != NIO])}


def jev_rows(inp, clip):
    """Every Jev row A26 recomputes, at `clip`."""
    inp.set_clip(clip)
    S, F6, T7 = inp.S, inp.F6, inp.T7
    det = {d: detection_rows(inp, d)[0] for d in DETECTION}
    fb = flakebench_sixway(inp, "jev")
    rf = reproflake_fourway(inp, "jev")
    fb_flaky = inp.fb.flaky
    out = {"detection": det, "flakebench": {}, "reproflake": {}}
    for m, P in fb.items():
        out["flakebench"][m] = {"flaky_only_macro_f1": macro_point(S, P, inp.fb, fb_flaky, inp.fb.cats),
                                **F6.topk_stats(P, inp.fb.y, inp.fb.cats, fb_flaky.astype(float), np.ones(len(fb_flaky)))}
    for m, P in rf.items():
        row = {k: v for k, v in T7.metrics(P, inp.data).items() if k != "n"}
        row["idoft_three_way_macro_f1"] = T7.f1_idoft_three(P, inp.data.y_lab, np.nonzero(inp.data.idoft_three)[0])
        for metric, (keep, cats) in rf_scopes(inp.rf).items():
            row[f"a2_{metric}"] = macro_point(S, P, inp.rf, keep, cats)
        row.update(F6.topk_stats(P, inp.rf.y, inp.rf.cats, inp.rf.flaky.astype(float), np.ones(len(inp.rf.ids))))
        out["reproflake"][m] = row
    return out, {"fb": fb, "rf": rf}


# ---------------------------------------------------------------- the published values Jev's rows must reproduce

def _a18_name(A18, dataset):
    return next(name for key, name, *_ in A18.MODELS[dataset] if key == "jev")


def check_published(inp, rows, tol=CHECK_TOL):
    """(mismatches, values compared) of Jev's rows at the published clip against every saved value they reproduce."""
    pub, bad, n = inp.published, [], [0]

    def cmp(where, got, ref):
        n[0] += 1
        if got is None or ref is None:
            if got is not ref:
                bad.append((where, got, ref))
        elif abs(got - ref) > tol:
            bad.append((where, got, ref))

    for d in DETECTION:
        a18 = pub["a18"][d]["rows"][_a18_name(inp.A18, d)]["zero-shot"]
        for m in ("raw", "platt"):
            for k, v in a18[m].items():
                if not k.startswith("curve"):
                    cmp(f"A18 {d} {m} {k}", rows["detection"][d][m][k], v)
        a9 = pub["a9"][d]["models"][next(n for n in pub["a9"][d]["models"] if n.startswith("Jev"))]["values"]
        cmp(f"A9 {d} raw auprc_pooled", rows["detection"][d]["raw"]["auprc_pooled"], a9["auprc_pooled"]["point"])
        cmp(f"A9 {d} raw auprc_fold", rows["detection"][d]["raw"]["auprc_fold"], a9["auprc_fold"]["point"])
    s1 = pub["s"]["margins"]
    for m in ("raw", "bcts"):
        cmp(f"S1 FlakeBench {m}", rows["flakebench"][m]["flaky_only_macro_f1"], s1[m]["rows"]["Jev"]["flakebench"]["value"]["point"])
        cmp(f"S1 ReproFlake {m}", rows["reproflake"][m]["a2_four_way"], s1[m]["rows"]["Jev"]["reproflake"]["value"]["point"])
        a2 = pub["a2"]["margins"][m]["Jev"]
        for metric in ("four_way", "idodtd"):
            cmp(f"A2 {m} {metric}", rows["reproflake"][m][f"a2_{metric}"], a2[metric]["value"]["point"])
        t7 = pub["t7"]["models"]["Jev"]["per_seed"]["zero-shot"][m]
        for k, v in t7["all"].items():
            if k == "n":
                continue
            if isinstance(v, dict):
                for c, x in v.items():
                    cmp(f"T7 {m} {k} {c}", rows["reproflake"][m][k][c], x)
            else:
                cmp(f"T7 {m} {k}", rows["reproflake"][m][k], v)
        cmp(f"T7 {m} idoft_three_way_macro_f1", rows["reproflake"][m]["idoft_three_way_macro_f1"], t7["idoft_three_way_macro_f1"])
    for ds, key in (("FlakeBench", "flakebench"), ("ReproFlake", "reproflake")):
        f6 = pub["f6"]["categorization"][ds]["models"]["Jev"]
        for m in f6:
            if m in ("kind", "seeds"):
                continue
            for k in TOPK:
                cmp(f"F6 {ds} {m} top{k}", rows[key][m][f"top{k}"], f6[m][f"top{k}"]["point"])
    return bad, n[0]


# ---------------------------------------------------------------- verdicts that could move

def ranks_with(points, name, value, S):
    """S's ranks with `name`'s published point replaced by `value`."""
    return S.ranks({**points, name: value})


def kev_pairs(inp, jev_rf, resamples_groups=None):
    """A2's Kev-4B minus Jev pairs (both metrics, both methods) on the project resamples: margin, k ahead/behind."""
    S, T7, panel = inp.S, inp.T7, inp.rf
    if inp.kev is None:
        inp.kev = {}
        for seed in inp.F4.SEEDS:
            raw, cal, _ = T7.probabilities(T7.trained_logits("kev4b_reproflake", seed), inp.data)
            inp.kev[seed] = {"raw": raw, "bcts": cal}
    kev = inp.kev
    out = {}
    for m in ("raw", "bcts"):
        out[m] = {}
        for metric, (keep, cats) in rf_scopes(panel).items():
            preds = {s: S.argmax_labels(d[m], cats) for s, d in kev.items()}
            ref = S.F1Bank(S.argmax_labels(jev_rf[m], cats)[None], panel.y, keep, cats)
            arm = S.Arm(preds, ref, panel.y, keep, cats)
            S.run_arms([arm], panel.groups if resamples_groups is None else resamples_groups, len(panel.ids))
            s = arm.summary(len(panel.ids))
            out[m][metric] = {"diff": s["margin"], "k_ahead": s["k_ahead"],
                              "k_behind": sum(v["hi"] < 0 for v in s["per_seed_margin"].values())}
    return out


# A23's BCTS claims on A3's tables: (claim id, claim, SESOI key, pairs), as `equivalence.py::pair_rows`. Both E6
# claims share their pair labels, so a saved row is found by id, claim and pair together.
A23_CLAIMS = {"fb_top1": ("hosted_top1", "the zero-shot Clef and Jev are level with Kev-4B on the first guess (FlakeBench)",
                          "fb_topk", (("Kev-4B", "Clef"), ("Kev-4B", "Jev"))),
              "fb_macro_f1": ("top_models", "Kev-4B, Jev and Clef cannot be told apart (FlakeBench flaky-only macro-F1)",
                              "fb_macro_f1", (("Kev-4B", "Jev"), ("Kev-4B", "Clef"), ("Jev", "Clef"))),
              "rf_idodtd": ("top_models", "Kev-4B, Jev and Clef cannot be told apart (ReproFlake ID/OD/TD macro-F1)",
                            "rf_macro_f1", (("Kev-4B", "Jev"), ("Kev-4B", "Clef"), ("Jev", "Clef")))}


def pair_tables(inp, probs):
    """A3's BCTS pair tables (every pair in A3's four models, Holm within each table) and A23's BCTS equivalence rows,
    with Jev's rows at the current clip and every other model's as saved (`A3.model_stats`, `collect`, `pair_rows`)."""
    A3, A23, F4 = inp.A3, inp.A23, inp.F4
    if inp.base is None:
        inp.base = {"fb": F4.flakebench_models(inp.fb, inp.fb_by_id, inp.fb_folds, default=False),
                    "rf": F4.reproflake_models(inp.rf, inp.data, inp.T7)}
    fb = {n: inp.base["fb"][n] for n in A3.MODELS}
    rf = {n: inp.base["rf"][n] for n in A3.MODELS}
    fb["Jev"] = {"kind": "zero-shot", "per_seed": {"zero-shot": {m: probs["fb"][m] for m in ("raw", "bcts")}}}
    rf["Jev"] = {"kind": "zero-shot", "per_seed": {"zero-shot": {m: probs["rf"][m] for m in ("raw", "bcts")}}}
    panels = {"flakebench": inp.fb, "reproflake": inp.rf}
    a3, a23 = {}, []
    for (t, meth), (fns, ds) in A3.model_stats(inp.fb, fb, inp.rf, rf).items():
        if meth != "bcts":                             # raw is the answer as returned (clip-free argmax and ranking)
            continue
        p = panels[ds]
        values = A3.collect(fns, p.groups, len(p.ids))
        a3[t] = A3.pair_rows(values, t)
        if t in A23_CLAIMS:
            cid, claim, key, pairs = A23_CLAIMS[t]
            mean = lambda m: (np.mean([values[k][0] for k in values if k[0] == m]),
                              np.mean([values[k][1] for k in values if k[0] == m], axis=0))
            for a, b in pairs:
                (pa, da), (pb, db) = mean(a), mean(b)
                r = A23.row(cid, claim, "", f"{a} − {b}, BCTS", pa - pb, da - db, key)
                a23.append({k: r[k] for k in ("id", "claim", "what", "point", "ci90", "ci95", "sesoi", "verdict")})
    return {"a3": a3, "a23": a23}


def check_pair_tables(inp, pt, tol=CHECK_TOL):
    """(mismatches, values compared) of A3's and A23's BCTS rows at the published clip against the saved ones."""
    bad, n = [], 0
    for t, rows in pt["a3"].items():
        ref = inp.published["a3"]["tables"][t]["bcts"]
        for r, q in zip(rows, ref):
            where = f"A3 {t} {r['a']} - {r['b']}"
            if (r["a"], r["b"]) != (q["a"], q["b"]):
                bad.append((where, "pair order", (q["a"], q["b"])))
                continue
            for k in ("point", "lo", "hi"):
                n += 1
                if abs(r["diff"][k] - q["diff"][k]) > tol:
                    bad.append((f"{where} {k}", r["diff"][k], q["diff"][k]))
            for k in ("p", "p_holm"):
                n += 1
                if abs(r[k] - q[k]) > tol:
                    bad.append((f"{where} {k}", r[k], q[k]))
            for k in ("excludes_zero", "holm", "above_threshold", "meaningful", "k_ahead", "k_behind"):
                if k in q:
                    n += 1
                    if r.get(k) != q[k]:
                        bad.append((f"{where} {k}", r.get(k), q[k]))
    saved = {(q["id"], q["claim"], q["what"]): q for q in inp.published["a23"]["rows"]}
    for r in pt["a23"]:
        q = saved.get((r["id"], r["claim"], r["what"]))
        if q is None:
            bad.append((f"A23 {r['id']} {r['what']}", "not saved", None))
            continue
        for k in ("point",):
            n += 1
            if abs(r[k] - q[k]) > tol:
                bad.append((f"A23 {r['id']} {r['what']} {k}", r[k], q[k]))
        for k in ("ci90", "ci95"):
            for i in (0, 1):
                n += 1
                if abs(r[k][i] - q[k][i]) > tol:
                    bad.append((f"A23 {r['id']} {r['what']} {k}[{i}]", r[k][i], q[k][i]))
        n += 1
        if r["verdict"] != q["verdict"]:
            bad.append((f"A23 {r['id']} {r['what']} verdict", r["verdict"], q["verdict"]))
    return bad, n


def verdicts(inp, rows, probs):
    """At one clip: Jev's A2 and S1 ranks with every other model at its published point, the Kev-4B pair, A3's and
    A23's BCTS pair verdicts, F6's top-k against Clef, A18's coverage beside the other models' published coverages,
    and the sign of Jev's Platt Brier skill."""
    pub, S = inp.published, inp.S
    v = {"a2_ranks": {}, "s1_ranks": {}}
    for m in ("raw", "bcts"):
        for metric in ("four_way", "idodtd"):
            pts = {n: r[metric]["value"]["point"] for n, r in pub["a2"]["margins"][m].items()}
            rk = ranks_with(pts, "Jev", rows["reproflake"][m][f"a2_{metric}"], S)
            v["a2_ranks"][f"{m}/{metric}"] = {"jev": rk["Jev"], "order": sorted(rk, key=rk.get)[:4]}
        pts = {n: r["flakebench"]["value"]["point"] for n, r in pub["s"]["margins"][m]["rows"].items()
               if r.get("flakebench") and r["flakebench"].get("value")}
        rk = ranks_with(pts, "Jev", rows["flakebench"][m]["flaky_only_macro_f1"], S)
        v["s1_ranks"][m] = {"jev": rk["Jev"], "order": sorted(rk, key=rk.get)[:4]}
    v["kev_pairs"] = kev_pairs(inp, probs["rf"])
    f6 = pub["f6"]["categorization"]
    v["f6_vs_clef"] = {f"{ds}/{m}/top{k}": {"jev": rows[key][m][f"top{k}"],
                                            "clef": f6[ds]["models"]["Clef"][m][f"top{k}"]["point"]}
                       for ds, key in (("FlakeBench", "flakebench"), ("ReproFlake", "reproflake"))
                       for m in ("raw", "bcts") for k in TOPK}
    a18 = pub["a18"]
    v["a18_coverage_rank"] = {}
    for d in DETECTION:
        name = _a18_name(inp.A18, d)
        e = min(inp.A18.RISKS[d]) if d == "idoft" else 0.01
        key = f"coverage_at_{e:g}"
        pts = {n: a18[d]["summary"][n]["platt"][key]["mean"] for n in a18[d]["summary"] if "platt" in a18[d]["summary"][n]}
        pts[name] = rows["detection"][d]["platt"][key]
        v["a18_coverage_rank"][d] = {"risk": e, "jev": pts[name], "rank": S.ranks(pts)[name], "of": len(pts)}
    v["platt_brier_skill_positive"] = {d: bool(rows["detection"][d]["platt"]["brier_skill"] > 0) for d in DETECTION}
    pt = pair_tables(inp, probs)
    v["a3"] = {t: [{"pair": f"{r['a']} − {r['b']}", "diff": r["diff"], "p_holm": r["p_holm"],
                    "verdict": inp.A3._verdict(r).replace("**", "")} for r in rows_]
               for t, rows_ in pt["a3"].items()}
    v["a23"] = [{"id": r["id"], "what": r["what"] + (", ReproFlake" if "ReproFlake" in r["claim"] else ", FlakeBench"),
                 "point": r["point"], "ci90": r["ci90"], "sesoi": r["sesoi"], "verdict": r["verdict"]} for r in pt["a23"]]
    v["_pair_tables"] = pt
    return v


def check_pairs(inp, v, tol=CHECK_TOL):
    """(mismatches, values compared) of the Kev-4B minus Jev pairs at the published clip against A2's saved pairs:
    point, interval, k ahead and behind."""
    bad, n = [], 0
    for m, d in v["kev_pairs"].items():
        for metric, x in d.items():
            ref = inp.published["a2"]["pairs"][m]["Jev"][metric]
            for k in ("point", "lo", "hi"):
                n += 1
                if abs(x["diff"][k] - ref["diff"][k]) > tol:
                    bad.append((f"A2 pair {m} {metric} {k}", x["diff"][k], ref["diff"][k]))
            for k in ("k_ahead", "k_behind"):
                n += 1
                if x[k] != ref[k]:
                    bad.append((f"A2 pair {m} {metric} {k}", x[k], ref[k]))
    return bad, n


# ---------------------------------------------------------------- C1: the combined model's Jev row (project decision, 2026-11-11)

C1_KEYS = ("diff", "ci90", "p", "p_holm", "verdict", "combined", "refitted_baseline", "k_above", "k_below")


def _registered(name):
    """A sibling script registered in sys.modules, so a forked worker pool can pickle its functions (C1's `_m`)."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def c1_sweep(clips=CLIPS, workers=None):
    """C1's six rows in both arms at each Jev clip: C1's own load, checks, point fits, the published 1,000 project
    draws and Holm over the six (`combined_baseline.py`), with Jev's unit rebuilt from `hosted_logodds(p, clip)`."""
    C1 = _registered("combined_baseline")
    D = C1.load()
    C1.check_published(D)
    j = next(i for i, u in enumerate(D["units"]) if u["row"] == "Jev")
    p = D["raw"]["Jev", None]
    out = {}
    for c in clips:
        z = C1.hosted_logodds(p, c)
        unit = {**D["units"][j], "clip": c, "parts": [(vp, tp, z[vp], z[tp]) for vp, tp, _, _ in D["units"][j]["parts"]]}
        Dc = {**D, "units": D["units"][:j] + [unit] + D["units"][j + 1:]}
        Dc["point"] = C1.point_values(Dc)
        values = C1.resample_all(Dc, C1.PUBLISHED, C1.WORKERS if workers is None else workers)
        arms = C1.analyse(Dc, values)
        out[f"{c:g}"] = {arm: [{"model": r["model"], **{k: r[k] for k in C1_KEYS},
                                "per_seed": [{k: s[k] for k in ("seed", "point", "lo", "hi")} for s in r["per_seed"]]}
                               for r in arms[arm]["rows"]] for arm in C1.ARMS}
        print(f"  C1 at clip {c:g}", flush=True)
    return out


def check_c1(rows, saved, tol=CHECK_TOL):
    """(mismatches, values compared) of C1's rows at the published clip against combined_baseline.json's published rows (first 1,000
    resamples), both arms: intervals, p, Holm, verdict, points and per-seed intervals."""
    bad, n = [], 0
    for arm, rs in rows.items():
        for r, q in zip(rs, saved[arm]["rows"]):
            where = f"C1 {arm} {r['model']}"
            if r["model"] != q["model"]:
                bad.append((where, "row order", q["model"]))
                continue
            nums = [(f"diff {k}", r["diff"][k], q["diff"][k]) for k in ("point", "lo", "hi")]
            nums += [(f"ci90 {k}", r["ci90"][k], q["ci90"][k]) for k in ("lo", "hi")]
            nums += [(k, r[k], q[k]) for k in ("p", "p_holm", "combined", "refitted_baseline")]
            nums += [(f"seed {s['seed']} {k}", s[k], t[k]) for s, t in zip(r["per_seed"], q["per_seed"])
                     for k in ("point", "lo", "hi")]
            for k, a, b in nums:
                n += 1
                if abs(a - b) > tol:
                    bad.append((f"{where} {k}", a, b))
            for k in ("verdict", "k_above", "k_below"):
                n += 1
                if r[k] != q[k]:
                    bad.append((f"{where} {k}", r[k], q[k]))
    return bad, n


# ---------------------------------------------------------------- (c) and (d) at the published clip

def resolution(inp):
    """Tie facts and equal-mass bin splits for each Jev score, at the published clip."""
    inp.set_clip(PUBLISHED_CLIP)
    out = {}
    for d in DETECTION:
        _, info = detection_rows(inp, d)
        for m in ("raw", "platt"):
            out[f"{d}/{m}"] = {**tie_facts(info["p"][m]), **split_blocks(info["p"][m]),
                               "ece": ece_tie_orders(info["p"][m], info["y"])}
    # The answers themselves: every option probability of every evaluated test.
    fb_ids = sorted(inp.fb_folds["fold_of"])
    for q, ids in (("flakebench_binary", fb_ids), ("flakebench_sixway", fb_ids)):
        question = "flaky" if q.endswith("binary") else "category"
        opts = np.concatenate([np.asarray(inp.ans["jev"][t, question], float) for t in ids])
        out[f"answers/{q}"] = {**tie_facts(opts), "tests": len(ids)}
    id_ids = sorted(inp.idoft_folds["fold_of"])
    out["answers/idoft_binary"] = {**tie_facts(np.concatenate([np.asarray(inp.ans["jev"][t, "flaky"], float)
                                                               for t in id_ids])), "tests": len(id_ids)}
    out["answers/reproflake_fourway"] = {**tie_facts(_unclipped_reproflake(inp)), "tests": len(inp.data.ids)}
    return out


def _unclipped_reproflake(inp):
    path = inp.T7.HOSTED_DIR / "jev.jsonl"
    rows = {r["test_id"]: r["probs"] for r in inp.T7._read_jsonl(path)}
    return np.concatenate([[rows[t][c] for c in inp.T7.CATS] for t in inp.data.ids]).astype(float)


def tie_rules(inp):
    """(d): top-k under the three tie rules, Jev and Clef, raw and BCTS, FlakeBench and ReproFlake."""
    inp.set_clip(PUBLISHED_CLIP)
    out = {}
    for model in ("jev", "clef"):
        fb = flakebench_sixway(inp, model)
        rf = reproflake_fourway(inp, model)
        for ds, panel, P in (("FlakeBench", inp.fb, fb), ("ReproFlake", inp.rf, rf)):
            for m in ("raw", "bcts"):
                out[f"{ds}/{model}/{m}"] = topk_rules(P[m], panel.y, panel.cats, panel.flaky)
    return out


# ---------------------------------------------------------------- run

def main(out=OUT):
    clips_rec = {"history": clip_history(), "artifacts": clip_record()}
    inp = Inputs()
    order = (PUBLISHED_CLIP,) + tuple(c for c in CLIPS if c != PUBLISHED_CLIP)     # the check runs first
    sweep = {}
    for clip in order:
        rows, probs = jev_rows(inp, clip)
        v = verdicts(inp, rows, probs)
        if clip == PUBLISHED_CLIP:
            (bad1, n1), (bad2, n2) = check_published(inp, rows), check_pairs(inp, v)
            bad3, n3 = check_pair_tables(inp, v["_pair_tables"])
            bad, n_checked = bad1 + bad2 + bad3, n1 + n2 + n3
            if bad:
                for b in bad[:20]:
                    print("MISMATCH", *b)
                raise SystemExit(f"A26: the published clip does not reproduce {len(bad)} published Jev values; stopping")
            print(f"published clip reproduces all {n_checked} checked Jev values to {CHECK_TOL:g}", flush=True)
        v.pop("_pair_tables")
        sweep[f"{clip:g}"] = {"rows": rows, "verdicts": v}
        print(f"clip {clip:g} done", flush=True)
    sweep = {f"{c:g}": sweep[f"{c:g}"] for c in CLIPS}
    c1 = c1_sweep()
    bad, n_c1 = check_c1(c1[f"{PUBLISHED_CLIP:g}"], _json("results/combined_baseline/combined_baseline.json")["arms"])
    if bad:
        for b in bad[:20]:
            print("MISMATCH", *b)
        raise SystemExit(f"A26: the published clip does not reproduce {len(bad)} of C1's published values; stopping")
    print(f"C1 at the published clip reproduces all {n_c1} checked values to {CHECK_TOL:g}", flush=True)
    for c in CLIPS:
        sweep[f"{c:g}"]["verdicts"]["c1"] = {arm: [{"model": r["model"], "diff": r["diff"], "p_holm": r["p_holm"],
                                                    "verdict": r["verdict"]} for r in rows]
                                             for arm, rows in c1[f"{c:g}"].items()}
    result = {"clips": [f"{c:g}" for c in CLIPS], "published_clip": f"{PUBLISHED_CLIP:g}", "check_tol": CHECK_TOL,
              "n_checked": n_checked + n_c1, "a_clip_record": clips_rec, "b_sweep": sweep, "c1": c1,
              "c_resolution": resolution(inp), "d_tie_rules": tie_rules(inp), "tie_orders": TIE_ORDERS,
              "tie_seed": TIE_SEED}
    result["moved"] = moved(result)
    out.mkdir(parents=True, exist_ok=True)
    (out / "jev_resolution.json").write_text(json.dumps(result, indent=1, default=_default) + "\n", encoding="utf-8")
    (out / "jev_resolution.md").write_text(render(result), encoding="utf-8")
    return result


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def moved(r):
    """Every verdict whose outcome differs from the published clip's at some clip: ranks, the Kev-4B pair's
    interval verdict, F6's Jev-vs-Clef order, A18's coverage rank."""
    base = r["b_sweep"][r["published_clip"]]["verdicts"]
    out = []
    for c, s in r["b_sweep"].items():
        v = s["verdicts"]
        for key in ("a2_ranks", "s1_ranks"):
            for k, x in v[key].items():
                if x["jev"] != base[key][k]["jev"]:
                    out.append({"clip": c, "verdict": f"{key} {k}", "published": base[key][k]["jev"], "here": x["jev"]})
        for m, d in v["kev_pairs"].items():
            for metric, x in d.items():
                b = base["kev_pairs"][m][metric]
                if _pair_verdict(x) != _pair_verdict(b):
                    out.append({"clip": c, "verdict": f"Kev-4B minus Jev {m} {metric}",
                                "published": _pair_verdict(b), "here": _pair_verdict(x)})
        for k, x in v["f6_vs_clef"].items():
            if _ahead(x) != _ahead(base["f6_vs_clef"][k]):
                out.append({"clip": c, "verdict": f"F6 {k} Jev vs Clef",
                            "published": _ahead(base["f6_vs_clef"][k]), "here": _ahead(x)})
        for d, x in v["a18_coverage_rank"].items():
            if x["rank"] != base["a18_coverage_rank"][d]["rank"]:
                out.append({"clip": c, "verdict": f"A18 {d} coverage rank", "published": base["a18_coverage_rank"][d]["rank"],
                            "here": x["rank"]})
        for d, x in v.get("platt_brier_skill_positive", {}).items():
            b = base["platt_brier_skill_positive"][d]
            if x != b:
                out.append({"clip": c, "verdict": f"Platt Brier skill above 0, {d}", "published": b, "here": x})
        for t, rows in v.get("a3", {}).items():
            for x, b in zip(rows, base["a3"][t]):
                if x["verdict"] != b["verdict"]:
                    out.append({"clip": c, "verdict": f"A3 {t} {x['pair']}", "published": b["verdict"], "here": x["verdict"]})
        for x, b in zip(v.get("a23", []), base.get("a23", [])):
            if x["verdict"] != b["verdict"]:
                out.append({"clip": c, "verdict": f"A23 {x['id']} {x['what']}", "published": b["verdict"], "here": x["verdict"]})
        for arm, rows in v.get("c1", {}).items():
            for x, b in zip(rows, base["c1"][arm]):
                if x["verdict"] != b["verdict"]:
                    out.append({"clip": c, "verdict": f"C1 {arm} {x['model']}", "published": b["verdict"],
                                "here": x["verdict"]})
    return out


def _pair_verdict(x):
    d = x["diff"]
    return "Kev-4B ahead" if d["lo"] > 0 else "Jev ahead" if d["hi"] < 0 else "level"


def _ahead(x):
    return "Jev" if x["jev"] > x["clef"] else "Clef" if x["clef"] > x["jev"] else "equal"


# ---------------------------------------------------------------- report

def f(x, nd=3, sign=False):
    if x is None:
        return "—"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def render(r):
    clips = r["clips"]
    sw = r["b_sweep"]
    L = ["# A26: Jev's resolution: clip, ties and bins", "",
         "Jev returns probabilities rounded to 0.01, 0.00 and 1.00 included. The calibrators read log-probabilities, "
         "so a 0.00 needs a floor (the clip). Jev's clip is 0.005, because a rounded 0.00 means below 0.005; Clef's "
         "and Clef-flash's is 1e-6. CPU only, on saved answers; nothing re-queried or retrained.", "",
         "## (a) Which clip each saved Jev number used", "",
         "Every change to Jev's clip line in a scorer, from git:", "",
         "| Scorer | Commit | Date | Jev clip before | after |", "|---|---|---|---|---|"]
    for h in r["a_clip_record"]["history"]:
        L.append(f"| `{h['scorer']}` | `{h['commit']}` | {h['date'][:10]} | {_g(h['before'])} | {_g(h['after'])} |")
    L += ["", "Each saved artifact with a Jev calibrated number, the commit that last wrote it, and Jev's clip in each "
          "scorer it reads at that commit:", "",
          "| Artifact | Written by | Commit | Date | Jev clip read |", "|---|---|---|---|---|"]
    for a in r["a_clip_record"]["artifacts"]:
        cl = "; ".join(f"`{Path(s).name}` {_g(v)}" for s, v in (a.get("clips") or {}).items())
        L.append(f"| {a['what']} (`{a['artifact']}`) | `{a['writer']}` | `{a['commit']}` | {(a.get('date') or '')[:10]} | {cl} |")
    L += ["", "## (b) Clip sensitivity of Jev's Platt and BCTS rows", "",
          f"Every other model keeps its published value. At the published clip ({r['published_clip']}) every Jev value "
          f"below reproduces its saved source to {r['check_tol']:g} (A18, A9, S1, A2, T7, F6), checked before any other "
          "clip is reported.", "",
          "### Detection, Platt (N2's input; FlakeBench six-way P(flaky), IDoFT binary)", "",
          "| Dataset | Metric | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|---|" + "---|" * len(clips)]
    for d, label in (("flakebench", "FlakeBench"), ("idoft", "IDoFT")):
        keys = ["auprc_pooled", "auprc_fold", "brier", "brier_skill", "ece_width", "ece_mass", "aurc"] + \
               [k for k in sw[clips[0]]["rows"]["detection"][d]["platt"] if k.startswith("coverage_at_")]
        for k in keys:
            L.append(f"| {label} | {k} | " + " | ".join(f(sw[c]["rows"]["detection"][d]["platt"][k]) for c in clips) + " |")
    L += ["", "Raw P(flaky) on FlakeBench and IDoFT is the answer as returned and does not depend on the clip.", "",
          "### Categorization, FlakeBench six-way (BCTS fix-absent; the preliminary default fit beside it)", "",
          "| Method | Metric | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|---|" + "---|" * len(clips)]
    for m in ("bcts", "bcts_default"):
        for k in ("flaky_only_macro_f1", "top1", "top2"):
            L.append(f"| {m} | {k} | " + " | ".join(f(sw[c]["rows"]["flakebench"][m][k]) for c in clips) + " |")
    L += ["", "FlakeBench raw is the answer as returned (clip-free).", "",
          "### Categorization, ReproFlake four-way (raw = softmax of the clipped log-probabilities; BCTS fix-absent)", "",
          "| Method | Metric | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|---|" + "---|" * len(clips)]
    for m in ("raw", "bcts"):
        for k in ("macro_f1", "a2_idodtd", "accuracy", "brier_multiclass", "brier_skill", "ece_classwise", "top1", "top2"):
            L.append(f"| {m} | {k} | " + " | ".join(f(sw[c]["rows"]["reproflake"][m][k]) for c in clips) + " |")
        L.append(f"| {m} | NIO AUPRC | " + " | ".join(f(sw[c]["rows"]["reproflake"][m]["per_category_auprc"]["NIO"]) for c in clips) + " |")
    L += ["", "### Verdicts", "",
          "| Verdict | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|" + "---|" * len(clips)]
    v0 = sw[clips[0]]["verdicts"]
    for k in v0["a2_ranks"]:
        L.append(f"| A2 Jev rank, {k} | " + " | ".join(str(sw[c]["verdicts"]["a2_ranks"][k]["jev"]) for c in clips) + " |")
    for k in v0["s1_ranks"]:
        L.append(f"| S1 Jev rank, FlakeBench {k} | " + " | ".join(str(sw[c]["verdicts"]["s1_ranks"][k]["jev"]) for c in clips) + " |")
    for m, d in v0["kev_pairs"].items():
        for metric in d:
            L.append(f"| Kev-4B minus Jev, {m} {metric} | " + " | ".join(
                _pair_cell(sw[c]["verdicts"]["kev_pairs"][m][metric]) for c in clips) + " |")
    for k in v0["f6_vs_clef"]:
        L.append(f"| F6 {k}: Jev / Clef | " + " | ".join(
            f"{f(sw[c]['verdicts']['f6_vs_clef'][k]['jev'])} / {f(sw[c]['verdicts']['f6_vs_clef'][k]['clef'])}" for c in clips) + " |")
    for d, x in v0["a18_coverage_rank"].items():
        L.append(f"| A18 {d} Platt coverage at {x['risk']:g} error: Jev (rank of {x['of']}) | " + " | ".join(
            f"{f(sw[c]['verdicts']['a18_coverage_rank'][d]['jev'])} ({sw[c]['verdicts']['a18_coverage_rank'][d]['rank']})"
            for c in clips) + " |")
    for d in v0["platt_brier_skill_positive"]:
        L.append(f"| Jev Platt Brier skill (each fold's own share) above 0, {d} | " + " | ".join(
            f"{'yes' if sw[c]['verdicts']['platt_brier_skill_positive'][d] else 'no'} "
            f"({f(sw[c]['rows']['detection'][d]['platt']['brier_skill'], sign=True)})" for c in clips) + " |")
    L += ["", "A3's BCTS pairs with Jev (Holm within each table; every other model at its saved value) and A23's BCTS "
          "equivalence rows (90% interval against the threshold):", "",
          "| Table | Pair | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|---|" + "---|" * len(clips)]
    for t, rows in v0["a3"].items():
        for i, x in enumerate(rows):
            if "Jev" in x["pair"]:
                L.append(f"| A3 {t} | {x['pair']} | " + " | ".join(
                    f"{f(sw[c]['verdicts']['a3'][t][i]['diff']['point'], sign=True)}, {sw[c]['verdicts']['a3'][t][i]['verdict']}"
                    for c in clips) + " |")
    for i, x in enumerate(v0["a23"]):
        L.append(f"| A23 {x['id']} | {x['what']} | " + " | ".join(
            f"[{f(sw[c]['verdicts']['a23'][i]['ci90'][0], sign=True)}, {f(sw[c]['verdicts']['a23'][i]['ci90'][1], sign=True)}] "
            f"±{sw[c]['verdicts']['a23'][i]['sesoi']:g}, {sw[c]['verdicts']['a23'][i]['verdict']}" for c in clips) + " |")
    L += ["", "C1 (combined model minus the refitted surface-feature regression, fold-averaged AUPRC; the published "
          "1,000 project draws, Holm over the six rows). Jev's row, and any other row whose verdict moves through Holm:", "",
          "| Arm | Row | " + " | ".join(f"clip {c}" for c in clips) + " |", "|---|---|" + "---|" * len(clips)]
    for arm, rows in r["c1"][clips[0]].items():
        for i, x in enumerate(rows):
            vs = [r["c1"][c][arm][i] for c in clips]
            if x["model"] == "Jev" or len({y["verdict"] for y in vs}) > 1:
                L.append(f"| {arm} | {x['model']} | " + " | ".join(
                    f"{f(y['diff']['point'], sign=True)} [{f(y['diff']['lo'], sign=True)}, {f(y['diff']['hi'], sign=True)}], "
                    f"Holm {f(y['p_holm'])}, {y['verdict']}" for y in vs) + " |")
    L += ["", "**Verdicts that move with the clip:** " + (
        "none." if not r["moved"] else "; ".join(f"{m['verdict']} at clip {m['clip']} ({m['published']} → {m['here']})"
                                                for m in r["moved"]) + "."), ""]
    L += ["## (c) Ties and equal-mass bins (published clip)", "",
          "| Score | Tests | Distinct values | Largest tie block (value, share) | At 0.00 | At 1.00 | Mass-bin edges inside a block | Tests in split blocks |",
          "|---|---|---|---|---|---|---|---|"]
    for k, x in r["c_resolution"].items():
        if k.startswith("answers/"):
            continue
        L.append(f"| {k} | {x['n']} | {x['distinct']} | {x['largest_block_value']:.4f}, {x['largest_block_share']:.1%} | "
                 f"{x['at_0']} | {x['at_1']} | {x['edges_inside_a_block']} of {x['edges']} | {x['tests_in_split_blocks']} |")
    L += ["", "Option probabilities as returned (every option of every evaluated test):", "",
          "| Answers | Tests | Option values | Distinct | At 0.00 | At 1.00 |", "|---|---|---|---|---|---|"]
    for k, x in r["c_resolution"].items():
        if k.startswith("answers/"):
            L.append(f"| {k[8:]} | {x['tests']} | {x['n']} | {x['distinct']} | {x['at_0']} | {x['at_1']} |")
    L += ["", f"Flaky-class ECE, 15 equal-mass bins: as computed (a stable sort, so test-id order places tied tests), "
          f"over {r['tie_orders']} random orders within ties (seed {r['tie_seed']}), and with each tie block kept in one "
          "bin; equal-width beside it.", "",
          "| Score | As computed | Random orders (min to max) | Blocks whole | Equal-width |", "|---|---|---|---|---|"]
    for k, x in r["c_resolution"].items():
        if "ece" in x:
            e = x["ece"]
            L.append(f"| {k} | {f(e['as_computed'])} | {f(e['random_min'])} to {f(e['random_max'])} | "
                     f"{f(e['blocks_whole'])} | {f(e['width'])} |")
    L += ["", "## (d) Top-k under three tie rules (published clip)", "",
          "Published rule: a true category tied with others at the cut gets its expected share (F6, "
          "`scripts/usefulness.py::topk_stats`). Beside it: ties counted as hits, as misses, and broken by category "
          "order (what a plain argsort gives).", "",
          "| Dataset / model / method | Top-1 expected | hit | miss | column order | Top-2 expected | hit | miss | column order | Flaky tests straddling top-2 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k, x in r["d_tie_rules"].items():
        t1, t2 = x["top1"], x["top2"]
        L.append(f"| {k} | {f(t1['expected'])} | {f(t1['ties_hit'])} | {f(t1['ties_miss'])} | {f(t1['column_order'])} | "
                 f"{f(t2['expected'])} | {f(t2['ties_hit'])} | {f(t2['ties_miss'])} | {f(t2['column_order'])} | "
                 f"{t2['straddling']:.1%} |")
    L.append("")
    return "\n".join(L)


def _g(x):
    return "—" if x is None else f"{x:g}"


def _pair_cell(x):
    d = x["diff"]
    return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] {x['k_ahead']}/3 ahead, {x['k_behind']}/3 behind"


if __name__ == "__main__":
    main()
