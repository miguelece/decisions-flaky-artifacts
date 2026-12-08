"""Category transfer without the FlakeBench-ReproFlake overlap.

The category transfer (`scripts/category_transfer_score.py`) scores FlakeBench models on ReproFlake and back. The
datasets share tests and repositories, so this script reruns the transfer's own scoring (`score_direction`, main
mapping, raw and BCTS) with the target's test set reduced:
  (a) overlap: tests whose model input is identical to a test of the other dataset (45 ReproFlake tests, 38 of them
      OD; 65 FlakeBench rows), removed from the target in both directions;
  (b) shared repositories: every test of a repository both datasets hold, matched on the repository name so that
      forks count (30 repositories; for example hwang-pku/ormlite-core in FlakeBench and j256/ormlite-core, which
      holds most of ReproFlake's OD tests), removed from the target in both directions.
Only scoring changes: the models were trained with these tests and cannot be retrained here, so in-dataset rows also
lose them from their test folds. Training shares (the floor) stay the transfer's. Per-class F1 is added beside the
transfer's metrics.
    python scripts/transfer_overlap.py      # -> results/transfer_overlap/transfer_overlap.{json,md}
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import load_folds
from src.data.inputs import model_input

OUT = ROOT / "results" / "transfer_overlap"
ARMS = ("overlap", "shared_repositories")


def _module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


transfer = _module("category_transfer_score")


def repo_name(project):
    """The repository part of a project name, lower case: FlakeBench writes owner_repo, ReproFlake owner/repo."""
    p = project.lower()
    return p.split("/", 1)[1] if "/" in p else p.split("_", 1)[1] if "_" in p else p


def exclusions():
    """{arm: {dataset: set of test ids}} over the frozen folds, and counts."""
    recs = {n: [r for r in transfer.LOADERS[n]() if r["test_id"] in set(load_folds(n)["fold_of"])] for n in transfer.LOADERS}
    code = {n: defaultdict(list) for n in recs}
    for n, rs in recs.items():
        for r in rs:
            code[n][model_input(r)].append(r["test_id"])
    shared_code = set(code["flakebench"]) & set(code["reproflake"])
    overlap = {n: {t for c in shared_code for t in code[n][c]} for n in recs}
    repos = {n: {repo_name(r["project"]) for r in rs} for n, rs in recs.items()}
    shared = repos["flakebench"] & repos["reproflake"]
    in_shared = {n: {r["test_id"] for r in rs if repo_name(r["project"]) in shared} for n, rs in recs.items()}
    cat = {n: {r["test_id"]: r["category"] for r in rs} for n, rs in recs.items()}
    counts = {"overlap": {n: {"tests": len(v), "by_category": _count(cat[n], v)} for n, v in overlap.items()},
              "shared_repositories": {"repositories": sorted(shared),
                                      **{n: {"tests": len(v), "by_category": _count(cat[n], v)} for n, v in in_shared.items()}}}
    return {"overlap": overlap, "shared_repositories": in_shared}, counts


def _count(cat, ids):
    """Tests per category, keyed in sorted order: ids is a set, whose order follows the hash seed."""
    out = defaultdict(int)
    for t in ids:
        out[cat[t]] += 1
    return dict(sorted(out.items()))


def filtered_target(exclude):
    base = transfer.Target

    class Filtered(base):
        def __init__(self, ds, variant):
            super().__init__(ds, variant)
            keep = np.array([t not in exclude.get(ds.name, set()) for t in self.ids])
            self.ids = [t for t, k in zip(self.ids, keep) if k]
            self.pos = {t: i for i, t in enumerate(self.ids)}
            self.y, self.f, self.groups = self.y[keep], self.f[keep], self.groups[keep]
    return Filtered


def with_f1(metrics):
    """The transfer's metrics plus per-class F1 of the argmax prediction."""
    def f(P, target):
        out = metrics(P, target)
        y, pred = target.y, P.argmax(1)
        out["per_class_f1"] = {}
        for j, c in enumerate(transfer.MAPPED):
            tp, npred, npos = int(np.sum((pred == j) & (y == j))), int(np.sum(pred == j)), int(np.sum(y == j))
            out["per_class_f1"][c] = 2 * tp / (npred + npos) if npred + npos else None
        return out
    return f


def run(exclude):
    ds = {n: transfer.Dataset(n) for n in transfer.LOADERS}
    saved = transfer.Target, transfer.metrics
    transfer.Target, transfer.metrics = filtered_target(exclude), with_f1(saved[1])
    try:
        return {f"{s}_to_{transfer.OTHER[s]}": transfer.score_direction(ds[s], ds[transfer.OTHER[s]], "main") for s in ds}
    finally:
        transfer.Target, transfer.metrics = saved


def main(out=OUT):
    ex, counts = exclusions()
    res = {"counts": counts, "arms": {}}
    res["arms"]["all"] = run({})                      # the transfer's main result, with per-class F1 added
    for arm in ARMS:
        print(f"  {arm}", flush=True)
        res["arms"][arm] = run(ex[arm])
    out.mkdir(parents=True, exist_ok=True)
    slim = json.loads(json.dumps(res, default=float))
    for arm in slim["arms"].values():
        for d in arm.values():
            for m in d["models"].values():
                m.pop("per_seed", None)
    (out / "transfer_overlap.json").write_text(json.dumps(slim, indent=1) + "\n", encoding="utf-8")
    (out / "transfer_overlap.md").write_text(render(res), encoding="utf-8")
    return res


def _od_f1(per_seed, method, arm):
    v = [s[method][arm]["per_class_f1"]["OD"] for s in per_seed.values() if s[method][arm]["per_class_f1"]["OD"] is not None]
    return f"{np.mean(v):.3f}" if v else "—"


def render(r):
    c = r["counts"]
    L = ["# Category transfer without the FlakeBench–ReproFlake overlap", "",
         "`python scripts/transfer_overlap.py`. The category transfer's scoring (main mapping: ID, OD, TD), with the "
         "target's test set reduced; the models are the transfer's (trained with these tests). Mean ± SD over seeds; "
         "k/3 = seeds whose paired project-clustered interval excludes zero (above / below).", "",
         f"- **Overlap** (identical model input): ReproFlake {c['overlap']['reproflake']['tests']} tests "
         f"{c['overlap']['reproflake']['by_category']}, FlakeBench {c['overlap']['flakebench']['tests']} rows "
         f"{c['overlap']['flakebench']['by_category']}.",
         f"- **Shared repositories** (by repository name, forks included): {len(c['shared_repositories']['repositories'])}; "
         f"ReproFlake {c['shared_repositories']['reproflake']['tests']} tests, FlakeBench "
         f"{c['shared_repositories']['flakebench']['tests']} tests.", ""]
    names = {"all": "All tests (as in the category transfer)", "overlap": "Without the overlap", "shared_repositories": "Without the shared repositories"}
    for direction in ("flakebench_to_reproflake", "reproflake_to_flakebench"):
        L += [f"## {direction.replace('_to_', ' → ').replace('flakebench', 'FlakeBench').replace('reproflake', 'ReproFlake')}", "",
              "| Target set | n | Model | Method | Transfer macro-F1 | In-dataset macro-F1 | Transfer − floor | "
              "Transfer − in-dataset | OD F1 transfer / in-dataset |", "|---|---|---|---|---|---|---|---|---|"]
        for arm in ("all",) + ARMS:
            d = r["arms"][arm][direction]
            for model, m in d["models"].items():
                if m["transfer_only"]:
                    continue
                for meth in ("raw", "bcts"):
                    s = m["summary"][meth]
                    L.append(f"| {names[arm]} | {d['n']} | {model} | {'raw' if meth == 'raw' else 'BCTS (flagged)'} | "
                             f"{transfer._ms(s['transfer']['macro_f1'])} | {transfer._ms(s['in_dataset']['macro_f1'])} | "
                             f"{transfer._k(s['transfer_minus_floor'])} | {transfer._k(s['transfer_minus_in_dataset'])} | "
                             f"{_od_f1(m['per_seed'], meth, 'transfer')} / {_od_f1(m['per_seed'], meth, 'in_dataset')} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
