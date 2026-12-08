"""Write-up W step 5a: every binary Brier skill figure numbers.tex cites, under A17's rule (project decision, 2026-11-11: "recompute
under the rule"). The rule's reference is a constant forecast at each test fold's own flaky share; the figures below
were published against the pooled share of the tests they score. A17 bounds the move under 0.002 with no sign change.

* A13's and A23's Jev IDoFT context cell (Platt, with context minus test only): A17 already scored it under the rule
  (`results/metric_definitions/brier.json`, key F7/idoft/Jev/platt/brier_skill_rule/context), so its rule row is read: the
  two-level interval for A13's macros, the project-only one for A23's. A17's published-reference row must equal
  A13's and A23's saved cells to 1e-9 (the same cell).
* A25's Kev-4B (binary head) Platt Brier skill per arm (all, without the noisy tests, relabelled): rescored from T9's
  sources as A25 scores them, against each fold's own share among the arm's tests.
* A14's Jev repeat noise on IDoFT Platt Brier skill (largest |run 2 - run 1| over the three arms): rescored from J's
  two runs as J scores them.
* The ledger's D78-6 and P-A-26 (share of Kev-4B's IDoFT Platt Brier skill gain that comes from the 44 both-label pairs'
  tests): rescored from F7's Kev-4B runs, all tests and without the pairs' tests.
Each part first reproduces its published (pooled-share) value to 1e-9 and stops otherwise. A26's Brier skill already
uses the rule (`jev_resolution.py::brier_skill_own_share`) and is left as it is.

    python scripts/final_brier_rule.py      # -> results/final/brier_rule.json
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from src.eval.metrics import brier_skill_score

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
TOL = 1e-9
BOUND = 0.002                      # A17: the rule moves a binary pooled skill by less than this, with no sign change
CELL = ["context", "idoft", "Jev", "platt"]


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def J(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def enforce(bad, what):
    if bad:
        raise SystemExit(f"{what}: {len(bad)} mismatches, first {bad[:5]}")


def skill_rule(p, y, fold):
    """Binary Brier skill against each test fold's own flaky share among these tests (A17's rule)."""
    p, y, fold = np.asarray(p, float), np.asarray(y, float), np.asarray(fold)
    r = np.zeros(len(y))
    for g in np.unique(fold):
        r[fold == g] = y[fold == g].mean()
    ref = float(np.mean((r - y) ** 2))
    return None if ref == 0 else 1.0 - float(np.mean((p - y) ** 2)) / ref


# ---------------------------------------------------------------- A13, A23: A17's rule row

def a17_cell(brier, a13, a23):
    rows = {tuple(r["key"]): r for r in brier["rows"]}
    pub, rule = rows[tuple(CELL + ["brier_skill", "context"])], rows[tuple(CELL + ["brier_skill_rule", "context"])]
    c13 = next(r for r in a13["changed"] if r["key"] == CELL + ["brier_skill", "context"])
    c23 = next(r for r in a23["rows"] if r["what"] == "Jev: with context − test only, IDoFT Brier skill (platt)")
    bad = []
    for got, want, what in ((pub["point"], c13["point"], "A13 point"), (pub["new"]["lo"], c13["new"]["lo"], "A13 lo"),
                            (pub["new"]["hi"], c13["new"]["hi"], "A13 hi"), (pub["point"], c23["point"], "A23 point"),
                            (pub["old"]["lo"], c23["ci95"][0], "A23 lo"), (pub["old"]["hi"], c23["ci95"][1], "A23 hi")):
        if abs(got - want) > TOL:
            bad.append((what, got, want))
    enforce(bad, "A17's published-reference row against A13 and A23")
    return {"two_level": {"pooled": {k: pub["new"][k] if k != "point" else pub["point"] for k in ("point", "lo", "hi")},
                          "rule": {k: rule["new"][k] if k != "point" else rule["point"] for k in ("point", "lo", "hi")}},
            "project": {"pooled": {k: pub["old"][k] if k != "point" else pub["point"] for k in ("point", "lo", "hi")},
                        "rule": {k: rule["old"][k] if k != "point" else rule["point"] for k in ("point", "lo", "hi")}}}


# ---------------------------------------------------------------- A25

def a25(saved):
    """{model | arm: {pooled, rule}}: mean over seeds of the Platt Brier skill on the arm's tests.

    The arms' test sets list individual dataset rows and are not published, so without `scripts/label_noise.py` the
    values are carried from the committed output."""
    if not (ROOT / "scripts" / "label_noise.py").exists():
        return J("results/final/brier_rule.json")["a25"]
    A25 = _module("label_noise")
    F6, T9 = A25._module("usefulness"), A25._module("decisions")
    from src.pipeline import LOADERS
    sets = A25.noise_sets()
    ids, y, _, fold = F6.detection_panel("flakebench")
    pos = {t: i for i, t in enumerate(ids)}
    n = len(ids)
    member = {s: np.array([t in v for t in ids]) for s, v in sets.items()}
    union = member["idoft_flaky"] | member["both_label"] | member["reproflake"]
    arm_y = {"all": y, "without": y, "relabelled": np.where(member["idoft_flaky"], 1, y)}
    arm_mask = {"all": np.ones(n), "without": (~union).astype(float), "relabelled": np.ones(n)}
    by_id = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    runs, _ = T9.run_sources(by_id)
    srcs = {**runs, **T9.hosted_sources(by_id)}
    out, bad = {}, []
    fold = np.asarray(fold)
    for key, per in srcs.items():
        for a in A25.ARMS:
            pooled, rule = [], []
            for s, (tids, probs, primary) in per.items():
                ix = np.array([pos[t] for t in tids])
                m = arm_mask[a][ix] > 0
                p, yy, ff = np.asarray(probs[primary], float)[m], arm_y[a][ix][m], fold[ix][m]
                pooled.append(brier_skill_score(p, yy))
                rule.append(skill_rule(p, yy, ff))
            name = f"{A25.T9_NAMES[key]} | {a}"
            out[name] = {"pooled": float(np.mean(pooled)), "rule": float(np.mean(rule))}
            if abs(out[name]["pooled"] - saved["brier_skill_platt"][name]) > TOL:
                bad.append((name, out[name]["pooled"], saved["brier_skill_platt"][name]))
    enforce(bad, "A25's Platt Brier skill")
    return out


# ---------------------------------------------------------------- A14 (J's repeat)

def j_repeat(saved_j, saved_a14):
    """Jev's IDoFT Platt Brier skill per arm and run, pooled and under the rule; the largest |run 2 - run 1|."""
    Jm = _module("jev_repeat")
    from src.data.folds import load_folds
    from src.pipeline import LOADERS
    paths = {f"{a}@1": Jm.RUN1["idoft"][a] for a in Jm.ARMS}
    paths.update({f"{a}@2": Jm.run2_path("idoft", a) for a in Jm.ARMS})
    _, _, P, _ = Jm.idoft_arms(paths)
    folds = load_folds("idoft")
    order = sorted(folds["fold_of"])                       # J's row order
    by_id = {r["test_id"]: r for r in LOADERS["idoft"]()}
    y = np.array([by_id[t]["label_binary"] for t in order], float)
    fold = np.array([folds["fold_of"][t] for t in order])
    pts = saved_j["datasets"]["idoft"]["methods"]["platt"]["points"]
    out, bad = {"points": {}}, []
    for k, p in P["platt"].items():
        out["points"][k] = {"pooled": brier_skill_score(p, y), "rule": skill_rule(p, y, fold)}
        if abs(out["points"][k]["pooled"] - pts[k]["brier_skill"]) > TOL:
            bad.append((k, out["points"][k]["pooled"], pts[k]["brier_skill"]))
    for which in ("pooled", "rule"):
        out[f"max_abs_{which}"] = max(abs(out["points"][f"{a}@2"][which] - out["points"][f"{a}@1"][which])
                                      for a in Jm.ARMS)
    if abs(out["max_abs_pooled"] - saved_a14["keys"]["brier_skill"]["jev"]["max_abs"]) > TOL:
        bad.append(("max_abs", out["max_abs_pooled"], saved_a14["keys"]["brier_skill"]["jev"]["max_abs"]))
    enforce(bad, "J's IDoFT Platt Brier skill and A14's Jev noise")
    return out


# ---------------------------------------------------------------- D78-6 / P-A-26 (F7)

def pairs_share(saved_f7):
    """Kev-4B's IDoFT Platt Brier skill gain (context minus test only, mean over seeds), all tests and without the
    44 pairs' tests, pooled and under the rule; the share of the gain the pairs carry = 1 - without / all."""
    F7 = _module("context_score")
    by_id = {r["test_id"]: r for r in F7.LOADERS["idoft"]()}
    folds = F7.load_folds("idoft")
    kev, order = {}, None
    for arm, run in zip(("test_only", "context"), F7.KEV["idoft"]):
        for s in F7.SEEDS:
            ids, probs, _, _ = F7.laya_sweeps.pooled_probs(run, by_id, s, "platt")
            order = order or ids
            at = {t: i for i, t in enumerate(ids)}
            kev[arm, s] = probs["platt"][[at[t] for t in order], 1]
    y = np.array([by_id[t]["label_binary"] for t in order], float)
    fold = np.array([folds["fold_of"][t] for t in order])
    pair_tests = {t for r in json.loads(F7.BOTH_LABEL.read_text(encoding="utf-8"))["rows"] for t in r["tests"]}
    subs = {"all": np.arange(len(order)), "without": np.array([i for i, t in enumerate(order) if t not in pair_tests])}
    out, bad = {}, []
    f = {"pooled": lambda p, i: brier_skill_score(p[i], y[i]), "rule": lambda p, i: skill_rule(p[i], y[i], fold[i])}
    for sub, idx in subs.items():
        for which, fn in f.items():
            for arm in ("test_only", "context"):
                out[f"{sub}|{which}|{arm}"] = float(np.mean([fn(kev[arm, s], idx) for s in F7.SEEDS]))
            out[f"{sub}|{which}|gain"] = out[f"{sub}|{which}|context"] - out[f"{sub}|{which}|test_only"]
    pub = {"all": "kev/methods/platt/summary", "without": "sensitivity/without_both_label_pairs/kev/platt/summary"}
    for sub, path in pub.items():
        o = saved_f7
        for k in path.split("/"):
            o = o[k]
        for arm in ("test_only", "context"):
            if abs(out[f"{sub}|pooled|{arm}"] - o[arm]["brier_skill"]["mean"]) > TOL:
                bad.append((sub, arm, out[f"{sub}|pooled|{arm}"], o[arm]["brier_skill"]["mean"]))
    enforce(bad, "F7's Kev-4B IDoFT Platt Brier skill")
    for which in ("pooled", "rule"):
        out[f"share|{which}"] = 1 - out[f"without|{which}|gain"] / out[f"all|{which}|gain"]
    out["pairs_tests_removed"] = int(len(order) - len(subs["without"]))
    return out


# ---------------------------------------------------------------- the macros

def macros(cell, a25r, jr, pr):
    """{macro: {pooled, rule, fmt, source}}; fmt as final_numbers.fmt writes the macro."""
    tl, pj = cell["two_level"], cell["project"]
    m = {}
    for suffix, part in (("", "point"), ("Lo", "lo"), ("Hi", "hi")):
        m[f"AThirteenJevContextBrierSkill{suffix}"] = {"pooled": tl["pooled"][part], "rule": tl["rule"][part],
                                                     "fmt": "+3", "source": "A17 rule row, two-level interval"}
        m[f"ATwentyThreeJevContextBrierSkill{suffix}"] = {"pooled": pj["pooled"][part], "rule": pj["rule"][part],
                                                        "fmt": "+3", "source": "A17 rule row, project interval"}
    for arm, name in (("all", "All"), ("without", "Without"), ("relabelled", "Relabelled")):
        v = a25r[f"Kev-4B (binary head) | {arm}"]
        m[f"ATwentyFiveBrierSkill{name}"] = {**v, "fmt": "3", "source": "rescored here (A25's arms)"}
    m["AFourteenJevRepeatBrierSkill"] = {"pooled": jr["max_abs_pooled"], "rule": jr["max_abs_rule"], "fmt": "3",
                                         "source": "rescored here (J's two runs)"}
    for name in ("LedgerDSeventyEightSix", "LedgerPATwentySix"):
        m[name] = {"pooled": pr["share|pooled"], "rule": pr["share|rule"], "fmt": "%0",
                   "source": "rescored here (F7's Kev-4B runs)"}
    return m


def cited_points(m):
    """The cited Brier skill values: each macro's point (not its interval ends, nor the ledger's derived share)."""
    return [(k, v["pooled"], v["rule"]) for k, v in m.items()
            if not k.startswith("Ledger") and not k.endswith(("Lo", "Hi"))]


def check_bound(m):
    """A17's bound on the cited figures: each moves by under BOUND. That also keeps the sign of every value at least
    BOUND from zero (crossing zero from there is a move of at least BOUND); a value within BOUND of zero can cross it
    (J's no-sentence arm goes +0.0005 -> -0.0012, not a cited figure)."""
    pts = cited_points(m)
    bad = [(k, a, b) for k, a, b in pts if abs(a - b) >= BOUND]
    enforce(bad, f"the rule moved a cited Brier skill by {BOUND} or more, or flipped its sign")
    return len(pts)


def intermediate_moves(a25r, jr, pr):
    """Every rescored value that is not itself cited, with its move (reported, not bounded)."""
    rows = [(f"A25 {k}", v["pooled"], v["rule"]) for k, v in a25r.items()]
    rows += [(f"J {k}", v["pooled"], v["rule"]) for k, v in jr["points"].items()]
    rows += [(f"F7 {k}", pr[k], pr[k.replace("|pooled|", "|rule|")]) for k in pr if "|pooled|" in k]
    return sorted(({"what": k, "pooled": a, "rule": b, "move": b - a} for k, a, b in rows),
                  key=lambda r: -abs(r["move"]))


def main(out=OUT):
    cell = a17_cell(J("results/metric_definitions/brier.json"), J("results/two_level/two_level.json"),
                    J("results/equivalence/equivalence.json"))
    a25r = a25(J("results/label_noise/label_noise.json"))
    jr = j_repeat(J("results/jev_repeat/repeat.json"), J("results/rerun_noise/rerun_noise.json"))
    pr = pairs_share(J("results/context/score_idoft.json"))
    m = macros(cell, a25r, jr, pr)
    n = check_bound(m)
    res = {"rule": "constant forecast at each test fold's own flaky share among the scored tests (A17)",
           "bound": BOUND, "cited_within_bound": n, "macros": m, "intermediate_moves": intermediate_moves(a25r, jr, pr),
           "a17_cell": cell, "a25": a25r, "j_repeat": jr, "pairs_share": pr,
           "checks": ["A17's published-reference row equals A13's and A23's saved cell to 1e-9",
                      "A25's Platt Brier skill reproduces for every model and arm to 1e-9"
                      if (ROOT / "scripts" / "label_noise.py").exists() else
                      "A25's Platt Brier skill per model and arm is carried from the committed output (its test sets "
                      "are not published)",
                      "J's IDoFT Platt Brier skill reproduces for every arm and run, and A14's Jev noise, to 1e-9",
                      "F7's Kev-4B IDoFT Platt Brier skill reproduces, all tests and without the pairs, to 1e-9",
                      f"every cited Brier skill value moves by under {BOUND}, so none at least {BOUND} from zero "
                      f"changes sign ({n} values)"]}
    out.mkdir(parents=True, exist_ok=True)
    (out / "brier_rule.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    for k, v in r["macros"].items():
        print(f"{k}: {v['pooled']:.4f} -> {v['rule']:.4f}")
