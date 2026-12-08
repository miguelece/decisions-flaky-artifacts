"""Worked examples picked by rule from saved predictions, with a tally of visible cues.

Four tasks: FlakeBench detection, FlakeBench categorization (flaky tests), ReproFlake categorization, IDoFT detection.
Models: the "strong" set is Kev-4B and the three hosted models (Clef, Clef-flash, Jev); "every model" adds the other
fine-tuned models (CodeBERT CE, RLCD and CE-only Laya-512, and FlakyLens focal where it exists); baselines never
count. Fine-tuned models use the mean of their three seeds' probabilities. Predictions are the ones the usefulness and
per-category scripts load (`scripts/usefulness.py` for detection scores, `scripts/per_category.py` for category
probabilities), raw.

What "right" means:
* detection: each model spends a review budget on the side of the dataset's minority class, over the four test folds
  pooled, applied to its seed-mean P(flaky) (ties at the cut broken by a hash of the test id, since ids follow the
  label). On FlakeBench (3% flaky) it flags its top 5% as flaky, a rule fixed in advance. On IDoFT (85% flaky) it
  flags its lowest P(flaky) as non-flaky, the usefulness analysis's least-suspicious view, with a budget equal to
  the non-flaky share (565 of 3,693, 15.3%; 2026-10-26), because a top-5% rule is degenerate there (4 tests caught
  by every strong model, 2,325 flaky "misses" that are only the budget). A minority-class test is right when
  flagged, a majority-class test when not. Kev-4B is its binary head on FlakeBench; scores are
  `scripts/usefulness.py`'s (Clef binary, Clef-flash and Jev six-way P(flaky) on FlakeBench; binary on IDoFT);
* categorization: a model's own top category (argmax over the flaky categories, raw probabilities), on flaky tests.

Selection, per task, 3 examples each, drawn with a fixed seed from the qualifying tests in test-id order:
* right: tests every strong model gets right (detection: minority-class tests every strong model flags;
  categorization: flaky tests);
* wrong: tests every model gets wrong. Detection: two misses on the minority class and one false alarm on the majority
  (FlakeBench: two flaky tests no model flags and one non-flaky test every model flags; IDoFT: two non-flaky tests
  no model puts in its lowest 5% and one flaky test every model puts there);
* contrast: tests Kev-4B or a hosted model gets right and CodeBERT CE gets wrong (detection: minority-class tests).
Each example shows the model input (`src/data/inputs.py::model_input`, at most 30 lines), the label, every model's
score or top category, and the visible cues. Cues come from a fixed pattern catalogue (`CUES`) over the model input,
so they are reproducible: sleep or wait, clock or date, hash-based or unordered iteration, shared static state,
threads, network or file I/O, and "nothing visible in the test" when no pattern matches. A cue is a pattern in the
code, not a diagnosis of the cause.
Tally: the same cues over up to 50 right and 50 wrong tests per task (same rules, same seed).

    python scripts/examples.py           # -> results/examples/examples.{json,md}
"""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.inputs import model_input
from src.pipeline import LOADERS

OUT = ROOT / "results" / "examples"
SEED = 20261027
N_EXAMPLES, N_TALLY, MAX_LINES, BUDGET, TALLY_WHOLE = 3, 50, 30, 0.05, 200
STRONG = ("Kev-4B", "Clef", "Clef-flash", "Jev")

# Visible cues: (name, pattern on model input). Order is the order they are listed in.
CUES = [   # broadened after a hand read of 74 tests in review
    ("sleep or wait", r"\bThread\.sleep\b|\bsleep\s*\(|\b(wait|await)\w*\s*\(|\.join\s*\(\s*\d|\btimeout\s*\(|"
                      r"\buntil\w*\s*\(|\bblockUntil\w*|\bAwaitility\b|\bTimeUnit\.\w+\.sleep\b"),
    ("clock or date", r"\bSystem\.(currentTimeMillis|nanoTime)\b|\b\w*[Nn]anoTime\s*\(|\bnow\s*\(|\bnew Date\s*\(|"
                      r"\b(LocalDate|LocalDateTime|LocalTime|Instant|Clock|Calendar|GregorianCalendar|ZonedDateTime|"
                      r"OffsetDateTime|TimeZone|ZoneId|SimpleDateFormat|DateFormat|DateTimeFormatter)\b"),
    ("hash-based or unordered iteration", r"(?:\b|new)(Hash(Map|Set)|Hashtable|IdentityHashMap|WeakHashMap)\b|"
                                          r"\.(keySet|entrySet)\s*\(\s*\)|\b[a-z]\w*\.values\s*\(\s*\)|\.hashCode\s*\(|"
                                          r"\bidentityHashCode\b|\bgetDeclared\w*|\bget(Methods|Fields|Annotations|"
                                          r"Parameters)\s*\(|\bReflection\w*|(?i:objectmapper|jackson|\bgson\b|"
                                          r"writeValueAsString|tojson|tojsonstring|jsonobject|jsonassert)"),
    ("shared static state", r"\bstatic\b|\bSystem\.(setProperty|clearProperty|getProperty)\b|\bgetInstance\s*\(|"
                            r"\b(setUp|tearDown)Class\b|@(BeforeClass|AfterClass|BeforeAll|AfterAll)\b|"
                            r"\b[A-Z][A-Z0-9_]{2,}\s*\.\s*(set|put|add|clear|reset|remove)\w*\s*\("),
    ("threads", r"\bThread\b(?!\s*\.\s*sleep)|\b(Executor|ExecutorService|Executors|Runnable|Callable|CompletableFuture|"
                r"Future|ForkJoinPool|CountDownLatch|CyclicBarrier|Semaphore|ConcurrentHashMap|synchronized|volatile|"
                r"Atomic(Integer|Long|Boolean|Reference))\b|\.parallel(Stream)?\s*\("),
    ("network or file I/O", r"\b(Socket|ServerSocket|URL|URI|HttpClient|HttpURLConnection|InetAddress|"
                            r"InetSocketAddress|localhost|File|Files|Path|Paths|FileInputStream|FileOutputStream|"
                            r"RandomAccessFile|TemporaryFolder|TempDir)\b|\bgetPort\s*\(|\b127\.0\.0\.1\b"),
]
NOTHING = "nothing visible in the test"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cues(text, with_line=False):
    """[(cue, first matching token)] in CUES order, or [(NOTHING, "")]; with `with_line`, (cue, token, line number)."""
    out = []
    for name, pat in CUES:
        m = re.search(pat, text)
        if m:
            out.append((name, m.group(0).strip(), text.count("\n", 0, m.start()) + 1) if with_line
                       else (name, m.group(0).strip()))
    return out or [(NOTHING, "", 0) if with_line else (NOTHING, "")]


def cue_line(found):
    """The cues as one line; a cue first matched beyond the excerpt's MAX_LINES lines is marked."""
    if found[0][0] == NOTHING:
        return NOTHING
    return "; ".join(f"{f[0]} (`{f[1]}`{', after the excerpt' if len(f) > 2 and f[2] > MAX_LINES else ''})" for f in found)


def excerpt(text, max_lines=MAX_LINES):
    lines = text.split("\n")
    return "\n".join(lines[:max_lines]) + (f"\n    … ({len(lines) - max_lines} more lines)" if len(lines) > max_lines else "")


def draw(ids, k, rng):
    """`k` ids drawn without replacement from `ids` in sorted order (all of them if fewer)."""
    ids = sorted(ids)
    if len(ids) <= k:
        return ids
    return sorted(ids[i] for i in rng.choice(len(ids), k, replace=False))


# ---------------------------------------------------------------- detection

def flags(score, ids, budget=BUDGET, side="top"):
    """{test_id: flagged} for the top (or, `side="bottom"`, lowest) `budget` share of `score` ({test_id: P(flaky)}),
    ties at the cut by test id."""
    # Ties at the cut by a hash of the test id: ids are row positions, and row order follows the label.
    sign = -1 if side == "top" else 1
    order = sorted(ids, key=lambda t: (sign * score[t], hashlib.sha256(t.encode()).hexdigest()))
    top = set(order[:int(round(budget * len(ids)))])
    return {t: t in top for t in ids}


def detection_task(dataset, usefulness, hosted_zeroshot, budget=BUDGET):
    """{models: {name: {test_id: P(flaky)}}, flagged, y} for one detection dataset (seed means for trained models)."""
    ids, y, _, _ = usefulness.detection_panel(dataset)
    y = dict(zip(ids, y.astype(int)))
    names = {"flakebench": {"Kev-4B (binary head)": "Kev-4B", "Clef (six-way P(flaky))": "Clef",
                            "Clef-flash (six-way P(flaky))": "Clef-flash", "Jev (six-way P(flaky))": "Jev",
                            "CodeBERT CE": "CodeBERT CE", "RLCD Laya-512": "RLCD Laya-512",
                            "CE-only Laya-512": "CE-only Laya-512"},
             "idoft": {"Kev-4B": "Kev-4B", "Clef": "Clef", "Clef-flash": "Clef-flash", "Jev": "Jev",
                       "CodeBERT CE (seed 42)": "CodeBERT CE", "FlakyLens focal": "FlakyLens focal",
                       "RLCD Laya-512": "RLCD Laya-512", "CE-only Laya-512": "CE-only Laya-512"}}[dataset]
    models = {}
    for family, name, src in usefulness.DETECTION[dataset]:
        if name not in names:
            continue
        if src[0] == "run":
            per = [usefulness.run_scores(src[1], src[2], s) for s in src[3]]
            models[names[name]] = {t: float(np.mean([p[t] for p in per])) for t in ids}
        else:
            s = usefulness.hosted_scores(src[1], src[2], hosted_zeroshot)
            models[names[name]] = {t: s[t] for t in ids}
    minority = 1 if sum(y.values()) < len(ids) / 2 else 0
    side = "top" if minority == 1 else "bottom"
    if budget is None:                           # the minority class's share (IDoFT: project decision, 2026-10-26)
        budget = sum(v == minority for v in y.values()) / len(ids)
    flagged = {m: flags(sc, ids, budget, side) for m, sc in models.items()}
    return {"ids": ids, "y": y, "models": models, "flagged": flagged, "minority": minority, "side": side,
            "budget": budget}


def detection_right(task, model, t):
    """A minority-class test is right when flagged (the model's 5% budget on that side), a majority one when not."""
    return task["flagged"][model][t] == (task["y"][t] == task.get("minority", 1))


def select_detection(task, rng, k, exclude=frozenset()):
    ids, y, models = [t for t in task["ids"] if t not in exclude], task["y"], list(task["models"])
    minority = task.get("minority", 1)
    target = [t for t in ids if y[t] == minority]
    right = [t for t in target if all(task["flagged"][m][t] for m in STRONG)]
    wrong_min = [t for t in ids if y[t] == minority and not any(detection_right(task, m, t) for m in models)]
    wrong_maj = [t for t in ids if y[t] != minority and not any(detection_right(task, m, t) for m in models)]
    contrast = [t for t in target if any(task["flagged"][m][t] for m in STRONG) and not task["flagged"]["CodeBERT CE"][t]]
    pools = {"right": right, "wrong": (wrong_min, wrong_maj), "contrast": contrast}
    return {"right": draw(right, k, rng), "wrong": mixed(wrong_min, wrong_maj, k, rng),
            "contrast": draw(contrast, k, rng)}, pools


def mixed(minority, majority, k, rng):
    """Two thirds of `k` from the minority-class misses, the rest from the majority-class false alarms, either side filling in for the
    other when it runs short."""
    n_maj = min(len(majority), k - min(len(minority), (2 * k + 2) // 3))
    n_min = min(len(minority), k - n_maj)
    return sorted(draw(minority, n_min, rng) + draw(majority, n_maj, rng))


# ---------------------------------------------------------------- categorization

def category_task(panel, models):
    """{models: {name: {test_id: top category}}, probs, y} on flaky tests, raw seed-mean probabilities."""
    fl = [i for i in range(len(panel.ids)) if panel.flaky[i]]
    out = {"ids": [panel.ids[i] for i in fl], "y": {panel.ids[i]: panel.labels[panel.y[i]] for i in fl},
           "top": {}, "p": {}}
    for name, m in models.items():
        if m["kind"] == "baseline":
            continue
        P = np.mean([d["raw"] for d in m["per_seed"].values()], axis=0)
        sub = P[:, panel.cats]
        for i in fl:
            j = int(np.argmax(sub[i]))
            out["top"].setdefault(name, {})[panel.ids[i]] = panel.labels[panel.cats[j]]
            out["p"].setdefault(name, {})[panel.ids[i]] = float(sub[i, j])
    return out


def select_categorization(task, rng, k, exclude=frozenset()):
    ids, y, top = [t for t in task["ids"] if t not in exclude], task["y"], task["top"]
    right = [t for t in ids if all(top[m][t] == y[t] for m in STRONG)]
    wrong = [t for t in ids if all(top[m][t] != y[t] for m in top)]
    contrast = [t for t in ids if any(top[m][t] == y[t] for m in STRONG) and top["CodeBERT CE"][t] != y[t]]
    pools = {"right": right, "wrong": wrong, "contrast": contrast}
    return {name: draw(pool, k, rng) for name, pool in pools.items()}, pools


# ---------------------------------------------------------------- assembling

def excluded(recs_by_dataset, labels_by_dataset):
    """{test_id: reason} for tests no example or tally uses: the test's own name could not be removed from its model
    input (no `testMethod`), or its model input also appears with the other label in some dataset (the both-label
    pairs). Matched across datasets, so a ReproFlake test with a FlakeBench pair's code is out too."""
    texts = {t: str(model_input(r)) for recs in recs_by_dataset.values() for t, r in recs.items()}
    labels = {}
    for ds, lab in labels_by_dataset.items():
        for t, v in lab.items():
            labels.setdefault((ds, texts[t]), set()).add(v)
    both = {text for (ds, text), v in labels.items() if len(v) > 1 and text}
    out = {}
    for t, text in texts.items():
        if "testMethod" not in text:
            out[t] = "name not removed"
        elif text in both:
            out[t] = "code also appears with the other label"
    return out


def example(t, rec, task, kind):
    text = str(model_input(rec))
    found = cues(text, with_line=True)
    if kind == "detection":
        scores = {m: {"p_flaky": round(task["models"][m][t], 4), "flagged": task["flagged"][m][t]} for m in task["models"]}
        label = "flaky" if task["y"][t] else "non-flaky"
        if rec.get("category") and rec["dataset"] == "flakebench":
            label += f" ({rec['category']})" if task["y"][t] else ""
    else:
        scores = {m: {"top": task["top"][m][t], "p": round(task["p"][m][t], 4)} for m in task["top"]}
        label = task["y"][t]
    return {"test_id": t, "project": rec["project"], "label": label, "scores": scores,
            "cues": [f[0] for f in found], "cue_line": cue_line(found), "excerpt": excerpt(text),
            "lines": text.count("\n") + 1}


def tally(ids, recs):
    c = Counter()
    for t in ids:
        for name, _ in cues(str(model_input(recs[t]))):
            c[name] += 1
    return {"n": len(ids), "counts": {name: c[name] for name, _ in CUES + [(NOTHING, "")]}}


def tally_sample(pool, rng, whole=TALLY_WHOLE):
    """The whole pool when it holds at most `whole` tests, else N_TALLY drawn from it."""
    return sorted(pool) if len(pool) <= whole else draw(pool, N_TALLY, rng)


def category_breakdown(task):
    """Per true category: tests, each strong model's and CodeBERT CE's accuracy and most common answer."""
    out = {}
    for c in sorted(set(task["y"].values())):
        ts = [t for t in task["ids"] if task["y"][t] == c]
        out[c] = {"n": len(ts)}
        for m in list(STRONG) + ["CodeBERT CE"]:
            answers = Counter(task["top"][m][t] for t in ts)
            out[c][m] = {"accuracy": answers[c] / len(ts), "most_common": answers.most_common(1)[0][0],
                         "most_common_share": answers.most_common(1)[0][1] / len(ts)}
    return out


def run_task(kind, task, recs, rng, exclude=frozenset()):
    """Examples and cue tallies of one task, `exclude` left out of every pool. Detection tallies three groups (caught,
    missed minority-class tests, false alarms on the majority class) and the base rate of each class; categorization
    tallies right and wrong, with cues and answers per category over all its flaky tests."""
    select = select_detection if kind == "detection" else select_categorization
    sel, pools = select(task, rng, N_EXAMPLES, exclude)
    tally_rng = np.random.default_rng(rng.integers(1 << 31))
    kept = [t for t in task["ids"] if t not in exclude]
    out = {"kind": kind, "side": task.get("side"), "budget": task.get("budget"), "n_excluded": len(task["ids"]) - len(kept),
           "examples": {k: [example(t, recs[t], task, kind) for t in v] for k, v in sel.items()}}
    if kind == "detection":
        wrong_min, wrong_maj = pools["wrong"]
        out["pool_sizes"] = {"right": len(pools["right"]), "wrong (minority class)": len(wrong_min),
                             "wrong (majority class)": len(wrong_maj), "contrast": len(pools["contrast"])}
        minority = task.get("minority", 1)
        out["tally"] = {"right": tally(tally_sample(pools["right"], tally_rng), recs),
                        "missed": tally(tally_sample(wrong_min, tally_rng), recs),
                        "false alarm": tally(tally_sample(wrong_maj, tally_rng), recs),
                        "all minority-class tests": tally([t for t in kept if task["y"][t] == minority], recs),
                        "all majority-class tests": tally([t for t in kept if task["y"][t] != minority], recs)}
    else:
        out["pool_sizes"] = {k: len(v) for k, v in pools.items()}
        out["tally"] = {"right": tally(tally_sample(pools["right"], tally_rng), recs),
                        "wrong": tally(tally_sample(pools["wrong"], tally_rng), recs)}
        out["tally"].update({f"all {c}": tally([t for t in kept if task["y"][t] == c], recs)
                             for c in sorted(set(task["y"].values()))})
        out["by_category"] = category_breakdown({**task, "ids": kept})
    return out


# ---------------------------------------------------------------- report

GROUPS = {"right": "Every strong model gets it right", "wrong": "Every model gets it wrong",
          "contrast": "Kev-4B or a hosted model right, CodeBERT CE wrong"}


def render(result):
    L = ["# Worked examples and cue tally", "",
         "Generated by `scripts/examples.py`. Examples are drawn by rule with a fixed seed (see the script's "
         "docstring). \"Strong\" models are Kev-4B (its binary head for FlakeBench detection) and the hosted Clef, "
         "Clef-flash and Jev; fine-tuned models use the mean of three seeds (CodeBERT CE on IDoFT: seed 42 only). "
         "Detection: each model flags a 5% budget on the side of the dataset's rarer class (FlakeBench: its highest "
         "P(flaky), as flaky; IDoFT, 85% flaky: its lowest, as non-flaky). Categorization: a model's own top category "
         "before calibration; the number beside it is that category's probability out of all classes (FlakeBench's "
         "include non-flaky, so a low value means the model leans to non-flaky). Code is the model input (canonical "
         "layout, comments removed, the test's own name replaced by `testMethod`), at most 30 lines. Cues are matches "
         "of a fixed pattern list, not a diagnosis; a cue in a called method is not seen.", "",
         "Left out of every example and tally: tests whose model input also appears with the other label (the label "
         "conflicts the paper describes), and tests whose own name could not be removed.", ""]
    for name, res in ((n, r) for n, r in result.items() if not n.startswith("_")):
        L += [f"## {name}", ""]
        if res["kind"] == "detection" and res.get("side") == "bottom":
            L += [f"IDoFT's non-flaky tests are mostly fixed versions of flaky ones, so here \"right\" means a non-flaky "
                  f"test in a model's lowest {res['budget']:.1%} of P(flaky), \"missed\" a non-flaky test outside it, and "
                  "a \"false alarm\" a flaky test inside it.", ""]
        L += [f"Pool sizes (tests qualifying for each group; {res['n_excluded']} left out): "
              + ", ".join(f"{k} {n}" for k, n in res["pool_sizes"].items()) + ".", ""]
        for group, exs in res["examples"].items():
            L += [f"### {GROUPS[group]}", ""]
            if not exs:
                L += ["No test qualifies.", ""]
            for e in exs:
                if res["kind"] == "detection":
                    sc = ", ".join(f"{m} {v['p_flaky']:.3f}{(' (flagged flaky)' if res.get('side', 'top') == 'top' else ' (flagged non-flaky)') if v['flagged'] else ''}" for m, v in e["scores"].items())
                else:
                    sc = ", ".join(f"{m} {v['top']} ({v['p']:.2f})" for m, v in e["scores"].items())
                L += [f"**{e['test_id']}** ({e['project']}), label **{e['label']}**. Scores: {sc}.", "",
                      f"Visible cue: {e['cue_line']}.", "", "```java", e["excerpt"], "```", ""]
        groups = list(res["tally"])
        L += [f"### Cue tally (whole pools up to {TALLY_WHOLE} tests, else {N_TALLY} drawn; same rules)", "",
              "| Cue | " + " | ".join(f"{g} (n={res['tally'][g]['n']})" for g in groups) + " |",
              "|---" * (len(groups) + 1) + "|"]
        for cue in [c for c, _ in CUES] + [NOTHING]:
            L.append(f"| {cue} | " + " | ".join(
                f"{res['tally'][g]['counts'][cue]} ({res['tally'][g]['counts'][cue] / max(res['tally'][g]['n'], 1):.0%})"
                for g in groups) + " |")
        if "by_category" in res:
            L += ["", "Answers per true category (raw top category, all flaky tests left after the exclusions):", "",
                  "| Category | Tests | " + " | ".join(f"{m}: right, most common answer" for m in list(STRONG) + ["CodeBERT CE"])
                  + " |", "|---|---|" + "---|" * (len(STRONG) + 1)]
            for c, b in res["by_category"].items():
                L.append(f"| {c} | {b['n']} | " + " | ".join(
                    f"{b[m]['accuracy']:.0%}, {b[m]['most_common']} ({b[m]['most_common_share']:.0%})"
                    for m in list(STRONG) + ["CodeBERT CE"]) + " |")
        L.append("")
    return "\n".join(L)


def main(out=OUT):
    ap = argparse.ArgumentParser()
    ap.add_argument("--idoft-budget", type=float, default=None, help="share of IDoFT tests each model flags as "
                    "non-flaky; default the non-flaky share (project decision, 2026-10-26)")
    args = ap.parse_args()
    usefulness = _module("usefulness")
    hosted_zeroshot = _module("hosted_zeroshot_score")
    per_category = usefulness.per_category
    reproflake_scores = _module("reproflake_scores")
    result = {}
    fb_recs = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    id_recs = {r["test_id"]: r for r in LOADERS["idoft"]()}
    rf_recs = {r["test_id"]: r for r in LOADERS["reproflake"]()}
    out_ids = excluded({"flakebench": fb_recs, "idoft": id_recs, "reproflake": rf_recs},
                       {"flakebench": {t: r["label_binary"] for t, r in fb_recs.items()},
                        "idoft": {t: r["label_binary"] for t, r in id_recs.items()},
                        "reproflake": {t: r["category"] for t, r in rf_recs.items()}})
    ex = frozenset(out_ids)
    rng = lambda i: np.random.default_rng(SEED + i)          # one generator per task
    result["FlakeBench detection"] = run_task("detection", detection_task("flakebench", usefulness, hosted_zeroshot),
                                              fb_recs, rng(0), ex)
    fb, by_id, folds = per_category.flakebench_panel()
    result["FlakeBench categorization"] = run_task(
        "categorization", category_task(fb, per_category.flakebench_models(fb, by_id, folds, default=False)), fb_recs,
        rng(1), ex)
    rf, data = per_category.reproflake_panel(reproflake_scores)
    result["ReproFlake categorization"] = run_task(
        "categorization", category_task(rf, per_category.reproflake_models(rf, data, reproflake_scores)), rf_recs,
        rng(2), ex)
    result["IDoFT detection"] = run_task(
        "detection", detection_task("idoft", usefulness, hosted_zeroshot, args.idoft_budget), id_recs, rng(3), ex)
    result["_excluded"] = dict(Counter(out_ids.values()))
    out.mkdir(parents=True, exist_ok=True)
    (out / "examples.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "examples.md").write_text(render(result), encoding="utf-8")
    for name, res in ((n, r) for n, r in result.items() if not n.startswith("_")):
        print(name, res["pool_sizes"])


if __name__ == "__main__":
    main()
