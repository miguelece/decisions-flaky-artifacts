"""Choose each hosted model's detection score.

Compares, on identical tests, AUPRC of the six-way question's P(flaky) = 1 - P(non-flaky) against the binary
question's P(true), by project-clustered paired bootstrap (1,000 resamples, 95% interval), for Clef,
Clef-flash and Jev. Input: the saved zero-shot answers, results/hosted_zeroshot/<model>/<model>.jsonl (no API calls).

Rule (project decision, 2026-10-15): the six-way score becomes the model's detection score if its AUPRC is
higher with an interval excluding zero; otherwise the binary answer stays. Raw probabilities are compared:
AUPRC is a ranking metric, and per-fold calibration maps change the pooled ranking.

Only FlakeBench was asked the six-way question (the zero-shot runs asked IDoFT the binary question only; IDoFT records no
category), so on IDoFT there is nothing to compare and the binary answer stays.

    python scripts/hosted_score.py         # -> results/hosted_score/hosted_score.{json,md}
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import MODELS
from src.data.folds import load_folds, project_key
from src.eval.bootstrap import paired_bootstrap
from src.pipeline import LOADERS, _lean

OUT = ROOT / "results" / "hosted_score"

_spec = importlib.util.spec_from_file_location("hosted_zeroshot_score", ROOT / "scripts" / "hosted_zeroshot_score.py")
zeroshot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(zeroshot)


def choose(diff):
    """The detection-score rule on a paired_bootstrap result of six-way minus binary AUPRC."""
    return "six-way" if diff["point"] > 0 and diff["lo"] > 0 else "binary"


def compare(p_binary, p_sixway, y, groups):
    """AUPRC of both scores and their paired difference (six-way minus binary)."""
    auprc = lambda p: (lambda i: _lean(p[i], y[i])["auprc"])
    diff = paired_bootstrap(auprc(p_sixway), auprc(p_binary), groups)
    return {"auprc_binary": _lean(p_binary, y)["auprc"], "auprc_sixway": _lean(p_sixway, y)["auprc"],
            "difference_sixway_minus_binary": diff, "chosen": choose(diff)}


def main(out=OUT, models=tuple(MODELS)):
    records = {r["test_id"]: r for r in LOADERS["flakebench"]()}
    ids = sorted(load_folds("flakebench")["fold_of"])
    y = np.array([records[t]["label_binary"] for t in ids])
    groups = np.array([project_key(records[t]["project"]) for t in ids])
    result = {"n_test": len(ids), "n_flaky": int(y.sum()), "models": {}}
    lines = ["# Hosted models' detection score", "",
             f"FlakeBench, {len(ids)} tests ({int(y.sum())} flaky), raw probabilities; difference = six-way "
             "P(flaky) minus binary P(flaky) AUPRC, project-clustered paired bootstrap, 1,000 resamples, 95% CI.", "",
             "| Model | Dataset | AUPRC binary | AUPRC six-way P(flaky) | Difference [95% CI] | Score chosen |",
             "|---|---|---|---|---|---|"]
    for model in models:
        ans, _ = zeroshot.answers(model, zeroshot.OUT)
        p_bin = np.array([ans[t, "flaky"][1] for t in ids])
        p_six = np.array([1.0 - ans[t, "category"][0] for t in ids])
        r = compare(p_bin, p_six, y, groups)
        d = r["difference_sixway_minus_binary"]
        result["models"][model] = {"flakebench": r, "idoft": {"chosen": "binary", "reason": "six-way not asked"}}
        lines.append(f"| {model} | FlakeBench | {r['auprc_binary']:.3f} | {r['auprc_sixway']:.3f} | "
                     f"{d['point']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] | {r['chosen']} |")
        lines.append(f"| {model} | IDoFT | — | not asked | — | binary |")
        print(f"compared {model}", flush=True)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "hosted_score.json").write_text(json.dumps(result, indent=1, default=float) + "\n", encoding="utf-8")
    (Path(out) / "hosted_score.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
