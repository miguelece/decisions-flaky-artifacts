"""The prevalence experiment: 200 prevalence-resampled test sets per FlakeBench fold and target flaky share.

Reads the frozen folds (`load_folds("flakebench")`) and labels (`load_flakebench`), draws with
`src/data/resample.py`, writes the draws to data/processed/resamples/flakebench.npz (git-ignored; indices
into each fold's sorted test ids) and a summary with realized shares and a content SHA-256 of the draws to
results/resample_sets/resample_summary.json.

    python scripts/resample_sets.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import load_flakebench
from src.data.folds import load_folds
from src.data.resample import N_DRAWS, RESAMPLE_DIR, SEED, SHARES, resample_fold, save

OUT = ROOT / "results" / "resample_sets"


def main():
    folds = load_folds("flakebench")
    labels = {r["test_id"]: r["label_binary"] for r in load_flakebench()}
    fold_of = folds["fold_of"]
    drawn, rows = {}, []
    for k in range(1, folds["n_folds"] + 1):
        test_ids = [t for t, f in fold_of.items() if f == k]
        ids, draws = resample_fold(test_ids, labels, fold=k)
        drawn[k] = (ids, draws)
        y = np.array([labels[t] for t in ids])
        for i, share in enumerate(SHARES):
            realized = y[draws[i]].mean(axis=1)
            n_flaky = int(round(share * len(ids)))
            uniq_f = [len(np.unique(d[:n_flaky])) for d in draws[i]]
            uniq_n = [len(np.unique(d[n_flaky:])) for d in draws[i]]
            rows.append({
                "fold": k, "target_share": share, "n": len(ids), "fold_flaky": int(y.sum()),
                "fold_share": float(y.mean()), "n_flaky_per_draw": n_flaky,
                "realized_share_min": float(realized.min()), "realized_share_max": float(realized.max()),
                "realized_share_mean": float(realized.mean()),
                "unique_flaky_mean": float(np.mean(uniq_f)), "unique_nonflaky_mean": float(np.mean(uniq_n)),
            })
    path = ROOT / RESAMPLE_DIR / "flakebench.npz"
    digest = save(path, drawn)
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {"dataset": "flakebench", "shares": SHARES, "n_draws": N_DRAWS, "seed": SEED,
               "draw_size": "the fold's own test count", "file": str(path.relative_to(ROOT)), "content_sha256": digest,
               "rows": rows}
    (OUT / "resample_summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"{path} content sha256 {digest}")
    print("fold share  n   flaky/draw realized(min..max) unique flaky  unique non-flaky")
    for r in rows:
        print(f"{r['fold']:>4} {r['target_share']:.3f} {r['n']} {r['n_flaky_per_draw']:>5} "
              f"{r['realized_share_min']:.4f}..{r['realized_share_max']:.4f} "
              f"{r['unique_flaky_mean']:6.1f}/{r['fold_flaky']} {r['unique_nonflaky_mean']:7.1f}")


if __name__ == "__main__":
    main()
