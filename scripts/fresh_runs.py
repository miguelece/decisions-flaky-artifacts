"""Write-up A30: a fresh model per fold, asserted (the working notes). No GPU: the saved run manifests, git
history, the training code and the local model cache only.

For every saved run (`results/runs/<set>/fold<k>_seed<s>/train_info.json`):

  start      the starting checkpoint is the pinned pretrained revision.
             Kev       the manifest's `--init_from` and `--base_revision` equal `kev_run_4bit.py`'s INIT_FROM and
                       BASE_REVISION (v7-base on Qwen3.5-4B-Base).
             Laya      not in the manifest. `src/models/laya_rlcd.py::LAYA_REVISION` is 7b928d8 at every commit of that
                       file, loading is offline (`HF_HUB_OFFLINE`, `run_model.py:16`), and the local cache holds only
                       that snapshot.
             CodeBERT  not in the manifest and not pinned in code (`codebert.py::train` calls
                       `from_pretrained(MODEL_ID)`): offline, that is the cache's `refs/main`. Listed as not verifiable
                       from the manifest.
  own        no fold-seed reads another's run directory or optimizer state.
             Kev       `--out` and `weights_dir` are the fold-seed's own; the two transfer arms score their source
                       run's same fold-seed, by design. `--data` is the same fold's training file.
             CodeBERT, Laya  the manifest's fold and seed are its own; each call builds the model from the pretrained
                       weights and a new AdamW inside the call (`codebert.py::train`, `pipeline.py::run_laya`, checked
                       on the code); no resume or checkpoint-load path ever existed in `src/` or `run_model.py` (git).
  start loss CodeBERT and Laya: the first epoch's training loss is above the set's median last-epoch training loss. A
             model carried over from a finished fold would start near the level training ends at.
  process    Kev: one runner call per fold-seed (`kev_run_4bit.py --fold --seed`; training and scoring as separate
             processes since 2026-10-27). CodeBERT and Laya: one `run_model.py` process trains the folds it is given
             one after another (`run_model.py:36`), so they did not run in separate processes; their fresh start
             rests on "own" and "start loss".

    python scripts/fresh_runs.py      # -> results/fresh_runs/a30.{json,md}
"""
import ast
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results" / "fresh_runs"
RUNS = ROOT / "results" / "runs"
# FL's runs are held (project decision, 2026-11-12, "Run now, hold numbers"; the working notes): their names stay out of this
# shared output until the hold was lifted, when they leave this list and A30 is rerun.
HELD_RUNS = ()          # FL's two runs were held until they were released on 2026-11-24
LAYA_SRC, CODEBERT_SRC, PIPELINE_SRC, KEV_SRC = ("src/models/laya_rlcd.py", "src/models/codebert.py", "src/pipeline.py",
                                                 "scripts/kev_run_4bit.py")
LAYA_PIN = "7b928d828b7b0e022f929d9bd2e44165aa270148"
HUB = Path.home() / ".cache" / "huggingface" / "hub"
CACHE = {"laya": "models--convaiinnovations--laya", "codebert": "models--microsoft--codebert-base",
         "kev": "models--jaredpalmer--kev-4b", "kev_base": "models--Qwen--Qwen3.5-4B-Base"}
# Kev transfer arms score the model another run set trained on the same fold and seed.
TRANSFER = {"kev4b_reproflake_on_flakebench": "kev4b_reproflake", "kev4b_sixway_on_reproflake": "kev4b_sixway"}
RESUME = r"resume|torch\.load\(|load_checkpoint|warm_start|init_from_run"


def family(run):
    return "Kev" if run.startswith("kev") else "Laya" if run.startswith("laya") else "CodeBERT"


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


# ---------------------------------------------------------------- per run

def _arg(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


def kev_checks(run, fold, seed, info, init_from, base_revision):
    """[(check, ok, detail)] for one Kev manifest."""
    argv = info.get("train_argv") or []
    out, data, wdir = _arg(argv, "--out"), _arg(argv, "--data"), info.get("weights_dir")
    src = TRANSFER.get(run, run)
    own = f"/{src}/fold{fold}_seed{seed}"
    data_ok = data is not None and Path(data).name in (f"fold{fold}_train.jsonl", f"fold{fold}_seed{seed}_train.jsonl")
    return [("start", _arg(argv, "--init_from") == init_from and _arg(argv, "--base_revision") == base_revision,
             f"--init_from {_arg(argv, '--init_from')}, --base_revision {_arg(argv, '--base_revision')}"),
            ("own", bool(out) and out.endswith(own) and wdir == out and data_ok
             and info.get("fold") == fold and info.get("seed") == seed,
             f"--out .../{'/'.join(Path(out).parts[-2:]) if out else None}; --data {data and Path(data).name}"
             + (f"; transfer arm of {src}" if src != run else ""))]


def trained_checks(fold, seed, info, last_median):
    """[(check, ok, detail)] for one CodeBERT or Laya manifest, `last_median` the set's median last-epoch loss."""
    cfg = info.get("config") or {}
    h = info.get("history") or []
    first = h[0]["train_loss"] if h else None
    return [("own", info.get("fold") == fold and cfg.get("seed") == seed, f"fold {info.get('fold')}, seed {cfg.get('seed')}"),
            ("start loss", first is not None and first > last_median,
             f"first-epoch training loss {first if first is None else round(first, 4)} vs set's median last {last_median:.4f}")]


def runs(root=RUNS, held=HELD_RUNS):
    """{set: [(fold, seed, manifest)]} for every saved fold-seed, the held sets left out."""
    out = defaultdict(list)
    for ti in sorted(Path(root).glob("*/fold*_seed*/train_info.json")):
        if ti.parent.parent.name in held:
            continue
        k, s = map(int, re.fullmatch(r"fold(\d+)_seed(\d+)", ti.parent.name).groups())
        out[ti.parent.parent.name].append((k, s, json.loads(ti.read_text(encoding="utf-8"))))
    return dict(out)


def check_runs(saved, init_from, base_revision):
    """Per set: its family, fold-seeds and every check per fold-seed."""
    res = {}
    for run, items in saved.items():
        fam = family(run)
        if fam == "Kev":
            rows = {f"fold{k}_seed{s}": kev_checks(run, k, s, info, init_from, base_revision) for k, s, info in items}
        else:
            lasts = [info["history"][-1]["train_loss"] for _, _, info in items if info.get("history")]
            med = float(np.median(lasts))
            rows = {f"fold{k}_seed{s}": trained_checks(k, s, info, med) for k, s, info in items}
        res[run] = {"family": fam, "fold_seeds": len(items),
                    "checks": {fs: [{"check": c, "ok": bool(ok), "detail": d} for c, ok, d in r] for fs, r in rows.items()}}
    return res


# ---------------------------------------------------------------- code and history

def calls_in(source, func):
    """Dotted names of every call inside function `func` of a module's source."""
    tree = ast.parse(source)
    fn = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == func), None)
    if fn is None:
        return set()
    names = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            parts, f = [], n.func
            while isinstance(f, ast.Attribute):
                parts.append(f.attr)
                f = f.value
            if isinstance(f, ast.Name):
                parts.append(f.id)
            names.add(".".join(reversed(parts)))
    return names


FRESH_CALLS = {  # (file, function): calls that build the model and the optimizer inside one training call
    (CODEBERT_SRC, "train"): {"AutoModelForSequenceClassification.from_pretrained", "torch.optim.AdamW"},
    (PIPELINE_SRC, "run_laya"): {"L.laya_model_dir", "L.load_model", "L.make_optimizer"},
    (LAYA_SRC, "make_optimizer"): {"torch.optim.AdamW"},
}


def code_checks(read=lambda p: (ROOT / p).read_text(encoding="utf-8")):
    """Each training call builds its model and optimizer itself: the calls FRESH_CALLS names are present."""
    out = []
    for (path, func), want in FRESH_CALLS.items():
        have = calls_in(read(path), func)
        out.append({"where": f"{path}::{func}", "needs": sorted(want), "missing": sorted(want - have),
                    "ok": want <= have})
    return out


def pin_of(source):
    m = re.search(r'^LAYA_REVISION = "([0-9a-f]{40})"', source or "", re.M)
    return m.group(1) if m else None


def history_checks(git=_git):
    """Laya's pin at every commit of its loader, and any resume or checkpoint-load path ever added to the training code."""
    commits = [c for c in git("log", "--format=%h", "--", LAYA_SRC).split() if c]
    pins = {c: pin_of(git("show", f"{c}:{LAYA_SRC}")) for c in commits}
    resume = [c for c in git("log", "--format=%h %s", "-G", RESUME, "--", "src", "scripts/run_model.py").split("\n") if c]
    return {"laya_pins": pins, "laya_pin_constant": set(pins.values()) == {LAYA_PIN},
            "resume_commits": resume, "never_resumed": not resume}


def cache_snapshots(hub=HUB):
    """{model: {snapshots, refs}} in the local Hugging Face cache (offline loading reads only these)."""
    out = {}
    for key, d in CACHE.items():
        p = Path(hub) / d
        out[key] = {"snapshots": sorted(x.name for x in (p / "snapshots").iterdir()) if (p / "snapshots").exists() else [],
                    "refs": {str(r.relative_to(p / "refs")): r.read_text().strip() for r in (p / "refs").rglob("*")
                             if r.is_file()} if (p / "refs").exists() else {}}
    return out


# ---------------------------------------------------------------- summary

def summarize(res, code, hist, cache, kev_pins):
    """Per set: counts of fold-seeds passing each check, and the start and process verdicts per family."""
    laya_ok = hist["laya_pin_constant"] and cache["laya"]["snapshots"] == [LAYA_PIN]
    cb = cache["codebert"]
    rows, unverified = [], []
    for run, r in sorted(res.items()):
        fam = r["family"]
        counts = defaultdict(lambda: [0, 0])
        for fs, checks in r["checks"].items():
            for c in checks:
                counts[c["check"]][0] += c["ok"]
                counts[c["check"]][1] += 1
                if not c["ok"]:
                    unverified.append({"run": run, "fold_seed": fs, "check": c["check"], "detail": c["detail"]})
        if fam == "Laya":
            counts["start"] = [r["fold_seeds"] if laya_ok else 0, r["fold_seeds"]]
            if not laya_ok:
                unverified += [{"run": run, "fold_seed": fs, "check": "start", "detail": "Laya pin or cache differs"}
                               for fs in r["checks"]]
        if fam == "CodeBERT":
            counts["start"] = [0, r["fold_seeds"]]
            unverified.append({"run": run, "fold_seed": f"all {r['fold_seeds']}", "check": "start",
                               "detail": "revision neither recorded nor pinned in code; offline loading reads only the "
                                         "cache, which holds " + ", ".join(f"{name} {h[:7]}" for name, h in
                                                                           sorted(cb["refs"].items()))})
        separate = fam == "Kev"
        if not separate:
            unverified.append({"run": run, "fold_seed": f"all {r['fold_seeds']}", "check": "process",
                               "detail": "folds trained one after another in one run_model.py process"})
        rows.append({"run": run, "family": fam, "fold_seeds": r["fold_seeds"],
                     **{c: {"ok": v[0], "of": v[1]} for c, v in counts.items()}, "separate_processes": separate})
    fresh_code = all(c["ok"] for c in code) and hist["never_resumed"]
    return {"rows": rows, "unverified": unverified, "fresh_code": fresh_code, "laya_start_verified": laya_ok,
            "kev_pins": kev_pins}


def main(out=OUT):
    sys.path.insert(0, str(ROOT / "scripts"))
    src = (ROOT / KEV_SRC).read_text(encoding="utf-8")
    init_from = re.search(r'^INIT_FROM = "([^"]+)"', src, re.M).group(1)
    base_revision = re.search(r'^BASE, BASE_REVISION = "[^"]+", "([0-9a-f]{40})"', src, re.M).group(1)
    saved = runs()
    res = check_runs(saved, init_from, base_revision)
    code, hist, cache = code_checks(), history_checks(), cache_snapshots()
    s = summarize(res, code, hist, cache, {"init_from": init_from, "base_revision": base_revision})
    result = {"n_sets": len(res), "n_fold_seeds": sum(r["fold_seeds"] for r in res.values()),
              "by_family": {f: sum(r["fold_seeds"] for r in res.values() if r["family"] == f)
                            for f in ("CodeBERT", "Laya", "Kev")},
              "code": code, "history": hist, "cache": cache, **s, "runs": res}
    out.mkdir(parents=True, exist_ok=True)
    (out / "fresh_runs.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    (out / "fresh_runs.md").write_text(render(result), encoding="utf-8")
    return result


def render(r):
    L = ["# A30: a fresh model per fold", "",
         f"{r['n_fold_seeds']} saved fold-seeds in {r['n_sets']} run sets (" +
         ", ".join(f"{f} {n}" for f, n in r["by_family"].items()) + "). No GPU: manifests, git history, the training "
         "code and the local model cache.", "",
         "## Training code", "",
         "| Where | Builds inside the call | Present |", "|---|---|---|"]
    for c in r["code"]:
        L.append(f"| `{c['where']}` | {', '.join(f'`{x}`' for x in c['needs'])} | {'yes' if c['ok'] else 'missing: ' + ', '.join(c['missing'])} |")
    h = r["history"]
    L += ["", f"- Laya's pin (`LAYA_REVISION`) at each of the {len(h['laya_pins'])} commits of its loader: "
          f"{', '.join(sorted({v[:7] for v in h['laya_pins'].values() if v}))}" +
          (" (constant)." if h["laya_pin_constant"] else " (changes)."),
          f"- Commits that ever added a resume or checkpoint-load path to `src/` or `scripts/run_model.py`: "
          f"{len(h['resume_commits'])}.",
          "- Local cache (offline loading reads only these): " + "; ".join(
              f"{k} {', '.join(s[:7] for s in v['snapshots'])}" + (f" (refs/main {v['refs']['main'][:7]})" if "main" in v["refs"] else "")
              for k, v in r["cache"].items()) + ".", "",
          "## Per run set", "",
          "| Run set | Family | Fold-seeds | Start pinned | Own paths, fold and seed | First-epoch loss at a fresh start | Separate processes |",
          "|---|---|---|---|---|---|---|"]
    for row in r["rows"]:
        cell = lambda k: f"{row[k]['ok']}/{row[k]['of']}" if k in row else "—"
        L.append(f"| {row['run']} | {row['family']} | {row['fold_seeds']} | {cell('start')} | {cell('own')} | "
                 f"{cell('start loss')} | {'yes' if row['separate_processes'] else 'no'} |")
    L += ["", "## Not verifiable from the saved records", ""]
    grouped = defaultdict(list)
    for u in r["unverified"]:
        grouped[u["check"], u["detail"] if u["fold_seed"].startswith("all") else "per fold-seed"].append(u)
    for (check, detail), us in sorted(grouped.items()):
        n = sum(int(u["fold_seed"].split()[1]) if u["fold_seed"].startswith("all") else 1 for u in us)
        sets = sorted({u["run"] for u in us})
        L.append(f"- **{check}**, {n} fold-seeds in {len(sets)} sets: {detail}" +
                 ("" if detail != "per fold-seed" else ": " + "; ".join(f"{u['run']} {u['fold_seed']} ({u['detail']})" for u in us[:10])))
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
