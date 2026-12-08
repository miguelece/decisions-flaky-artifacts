"""Leading Javadoc kept vs stripped on canonical IDoFT.

For each model, the comments-kept run (`<name>_idoft_comments`) is compared with its comments-dropped run
(`<name>_idoft`, the detection-on-IDoFT runs) on identical tests: folds 1-4, seed 42, test predictions pooled as in
`scripts/detection_stage1.py::pooled` (Platt refitted per fold on that fold's validation ids only). Differences are
kept minus stripped, by project-clustered paired bootstrap (1,000 resamples, 95% intervals):

* raw AUPRC and Platt Brier skill, pooled over all 3,693 tests;
* the same restricted to the tests whose kept input opens with a Javadoc (325 on the folds).

Also: the Javadoc tests whose Javadoc mentions flakiness (whole words, any case: flaky, flakiness,
intermittent(ly), timing, race, sleep), by class. The third arm runs only if such Javadoc exists and the
project approves it.

    python scripts/javadoc_compare.py      # writes results/javadoc/kept_vs_stripped.{json,md}
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src.data.datasets import load_idoft
from src.data.folds import project_key
from src.data.inputs import model_input
from src.eval.bootstrap import cluster_bootstrap, paired_bootstrap
from src.pipeline import _lean
from detection_stage1 import pooled
from javadoc_truncation import javadoc_line

OUT = ROOT / "results" / "javadoc"
MODELS = ("codebert_ce", "laya512_rlcd_advnone")
FLAKY_WORDS = re.compile(r"\b(flaky|flakiness|intermittent|intermittently|timing|race|sleep)\b", re.IGNORECASE)
STATS = (("auprc", "raw"), ("brier_skill", "platt"))


def compare(p_kept, p_dropped, y, groups, key):
    d = paired_bootstrap(lambda i: _lean(p_kept[i], y[i])[key], lambda i: _lean(p_dropped[i], y[i])[key], groups)
    return {k: d[k] for k in ("point", "lo", "hi", "dropped")}


def main():
    by_id = {r["test_id"]: r for r in load_idoft()}
    out = {"models": {}}
    javadoc = None
    for name in MODELS:
        ids_d, raw_d, platt_d, _, _ = pooled(f"{name}_idoft", by_id)
        ids_k, raw_k, platt_k, _, _ = pooled(f"{name}_idoft_comments", by_id)
        assert ids_d == ids_k, "the two arms must score identical tests in the same order"
        y = np.array([by_id[t]["label_binary"] for t in ids_k])
        groups = np.array([project_key(by_id[t]["project"]) for t in ids_k])
        if javadoc is None:
            lines = {t: javadoc_line(model_input(by_id[t], keep_comments=True)) for t in ids_k}
            javadoc = np.array([lines[t] is not None for t in ids_k])
            hits = [t for t in ids_k if lines[t] and FLAKY_WORDS.search(lines[t])]
            out["javadoc"] = {"tests": int(javadoc.sum()), "flaky": int(y[javadoc].sum()),
                              "non_flaky": int((1 - y[javadoc]).sum()),
                              "flakiness_mentioning": {"tests": len(hits),
                                                       "flaky": sum(by_id[t]["label_binary"] for t in hits),
                                                       "words": sorted({w.lower() for t in hits
                                                                        for w in FLAKY_WORDS.findall(lines[t])}),
                                                       "test_ids": hits}}
        p = {"raw": (raw_k, raw_d), "platt": (platt_k, platt_d)}
        m = {}
        for scope, sel in (("all", np.ones(len(y), bool)), ("javadoc", javadoc)):
            m[scope] = {"n": int(sel.sum()), "n_flaky": int(y[sel].sum())}
            for key, method in STATS:
                pk, pd_ = p[method][0][sel], p[method][1][sel]
                m[scope][f"{key}_{method}"] = {"kept": _lean(pk, y[sel])[key], "dropped": _lean(pd_, y[sel])[key],
                                               "difference": compare(pk, pd_, y[sel], groups[sel], key)}
            m[scope]["auprc_raw"]["kept_ci"] = [cluster_bootstrap(lambda i: _lean(raw_k[sel][i], y[sel][i])["auprc"],
                                                                  groups[sel])[k] for k in ("lo", "hi")]
        out["models"][name] = m
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "kept_vs_stripped.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")

    def ci(d):
        return f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}]"

    lines = ["| Model | Tests | n (flaky) | AUPRC stripped / kept | Difference kept − stripped [95% CI] | "
             "Brier skill (Platt) stripped / kept | Difference [95% CI] |", "|---|---|---|---|---|---|---|"]
    for name, m in out["models"].items():
        for scope, s in m.items():
            a, b = s["auprc_raw"], s["brier_skill_platt"]
            lines.append(f"| {name} | {scope} | {s['n']} ({s['n_flaky']}) | {a['dropped']:.3f} / {a['kept']:.3f} | "
                         f"{ci(a['difference'])} | {b['dropped']:.3f} / {b['kept']:.3f} | {ci(b['difference'])} |")
    j = out["javadoc"]
    f = j["flakiness_mentioning"]
    lines += ["", f"Javadoc tests on the folds: {j['tests']} ({j['flaky']} flaky, {j['non_flaky']} non-flaky). "
                  f"Javadoc mentioning flakiness ({', '.join(f['words']) or 'none'}): {f['tests']} tests, "
                  f"{f['flaky']} flaky.",
              "A test of IDoFT's leading Javadoc only; IDoFT's code has no other comments. FlakeBench is a confound "
              "only: no flaky FlakeBench test has a comment."]
    (OUT / "kept_vs_stripped.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
