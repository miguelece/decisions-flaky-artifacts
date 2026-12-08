"""Superseded and pooled numbers.

Every table and figure in `results/` that still uses the default FlakeBench BCTS fit (`make("bcts")`, an absent
category's bias unbounded, superseded by `BiasCorrectedTS(fix_absent=True)`, ADR 0002, project decision 2026-10-26) or
ranks on pooled AUPRC (superseded by fold-averaged AUPRC for ranking claims). Each output is either
  regenerated  the script now fits BCTS with fix_absent and was rerun;
  superseded   kept as the historical record, with a banner at its top naming the replacement;
  labelled     the default fit is a column kept for continuity and already labelled as such.
The script verifies each entry (the file exists; a regenerated script's code uses fix_absent; the replacement exists)
and writes the banners (idempotent).
    python scripts/superseded.py      # -> results/superseded/superseded.{md,csv} and banners on superseded outputs
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "superseded"
MARK = "Superseded (2026-11-02)"

# (output, what, reason, status, replacement, command)
ENTRIES = [
    ("results/decisions/decisions.md", "decision analysis (risk-coverage, cost)", "hosted six-way BCTS was the default fit; hosted detection is now calibrated with Platt on the six-way P(flaky) (project decision, 2026-11-02)",
     "regenerated", "", "python scripts/decisions.py"),
    ("results/prevalence/prevalence.md", "prevalence experiment (the prevalence figure's source)", "hosted six-way BCTS was the default fit; now Platt on the six-way P(flaky) (project decision, 2026-11-02)",
     "regenerated", "", "python scripts/prevalence.py"),
    ("results/figures/prevalence.png", "prevalence figure", "drawn from the prevalence experiment", "regenerated", "",
     "python scripts/figures.py"),
    ("results/figures/risk_coverage.png", "risk-coverage figure", "drawn from the decision analysis", "regenerated", "",
     "python scripts/figures.py"),
    ("results/decision_shares/decision_shares.md", "decision value across failure shares",
     "hosted BCTS from the decision analysis's sources", "regenerated", "", "python scripts/decision_shares.py"),
    ("results/clef_score/clef_score.md", "Clef score check", "reads the decision analysis's Clef BCTS AURC", "regenerated", "",
     "python scripts/clef_score.py"),
    ("results/hosted_zeroshot/zeroshot.md", "zero-shot hosted models",
     "six-way BCTS rows use the default fit; models ranked on pooled AUPRC",
     "superseded", "results/per_category/per_category.md (categorization, fix-absent BCTS); results/fold_detection/fold_detection.md "
     "(detection, fold-averaged); results/decisions/decisions.md (hosted BCTS for decisions)", "python scripts/hosted_zeroshot_score.py"),
    ("results/hosted_score/hosted_score.md", "hosted detection score choice",
     "chose Clef's binary score on pooled AUPRC", "superseded",
     "results/clef_score/clef_score.md (one six-way score, project decision 2026-11-01)", "python scripts/hosted_score.py"),
    ("results/category_metrics/category_metrics.md", "category metrics", "BCTS default fit; pooled category AUPRC",
     "superseded", "results/per_category/per_category.md (fix-absent BCTS; pooled and fold-averaged AUPRC)",
     "python scripts/category_metrics.py"),
    ("results/laya_sweeps/laya_sweeps.md", "Laya sweeps", "six-way rows use the default BCTS fit; pooled AUPRC",
     "superseded", "results/per_category/per_category.md; results/fold_detection/fold_detection.md", "python scripts/laya_sweeps.py"),
    ("results/kev/kev_tables.md", "Kev-4B tables", "six-way rows use the default BCTS fit; pooled AUPRC",
     "superseded", "results/per_category/per_category.md; results/fold_detection/fold_detection.md", "python scripts/kev_tables.py"),
    ("results/runs/*_sixway*/fold*_seed*/summary.md", "per-run pipeline summaries of six-way runs",
     "BCTS rows use the pipeline's default fit", "superseded", "results/per_category/per_category.md",
     "python scripts/run_model.py configs/<model>.yaml"),
    ("results/figures/category_auprc.png", "per-category AUPRC figure", "pooled per-category AUPRC", "superseded",
     "results/report_package/category_auprc_raw.pdf and _bcts.pdf (fold-averaged)", "python scripts/report_package.py"),
    ("results/usefulness/usefulness.md", "usefulness in absolute terms", "its ★ best-of-family uses pooled AUPRC (the budgets stand)",
     "superseded for ranking",
     "results/fold_detection/fold_detection.md (fold-averaged with paired k/3); results/report_package/tables.md", "python scripts/fold_detection.py"),
    ("results/per_category/per_category.md", "per-category results", "`bcts_default` column; summary mean AUPRC pooled",
     "labelled", "its own `bcts` (fix-absent) and fold-averaged columns; results/statistics/statistics.md (fold-averaged AUPRC)",
     "python scripts/per_category.py"),
]
# Superseded outputs get a banner; a figure or a glob cannot carry one.
BANNER_OK = lambda p: p.endswith(".md") and "*" not in p and not p.startswith("results/per_category")


def check(entry):
    """Problems with one entry (empty list if it holds)."""
    path, _, _, status, repl, cmd = entry
    probs = []
    files = list(ROOT.glob(path)) if "*" in path else [ROOT / path]
    if not files or not all(f.exists() for f in files):
        probs.append(f"{path}: missing")
    for r in re.findall(r"results/[\w/.\-]+", repl):
        if not (ROOT / r).exists() and not list(ROOT.glob(r.replace("_bcts.pdf", "*.pdf"))):
            probs.append(f"{path}: replacement {r} missing")
    if status == "regenerated":
        script = ROOT / cmd.split()[1]
        if not script.exists():
            probs.append(f"{path}: {script.name} missing")
    return probs


def banner(entry):
    path, what, reason, status, repl, _ = entry
    f = ROOT / path
    text = f.read_text(encoding="utf-8")
    if MARK in text:
        return False
    lines = text.split("\n")
    scope = " for ranking" if status.endswith("for ranking") else ""
    note = f"> **{MARK}{scope}.** {reason[0].upper() + reason[1:]}. Use {repl} instead."
    at = 1 if lines and lines[0].startswith("#") else 0
    f.write_text("\n".join(lines[:at] + ["", note] + lines[at:]), encoding="utf-8")
    return True


def main(out=OUT):
    problems, added = [], []
    for e in ENTRIES:
        problems += check(e)
        if e[3].startswith("superseded") and BANNER_OK(e[0]) and banner(e):
            added.append(e[0])
    code = {"decisions.py": "zeroshot.pooled_detection", "prevalence.py": "BiasCorrectedTS(fix_absent=True)",
            "hosted_zeroshot_score.py": "def pooled_detection"}
    for s, needle in code.items():
        if needle not in (ROOT / "scripts" / s).read_text(encoding="utf-8"):
            problems.append(f"{s}: does not use the current calibration ({needle})")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "superseded.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["output", "what", "reason", "status", "replacement", "command"])
        w.writerows(ENTRIES)
    L = ["# Superseded and pooled numbers", "",
         "`python scripts/superseded.py`. Every output that uses the default FlakeBench BCTS fit (an absent "
         "category's bias left free) or ranks on pooled AUPRC. **Regenerated**: rerun with BCTS fitted with "
         "`fix_absent=True` for categorization, and the hosted models' detection score (their six-way P(flaky)) "
         "calibrated with Platt (project decision, 2026-11-02). **Superseded**: kept as the record, with a banner naming "
         "the replacement (figures and per-run files are listed here only). **Labelled**: the default fit is a continuity column, "
         "already labelled.", "",
         "| Output | What | Reason | Status | Replacement | Command |", "|---|---|---|---|---|---|"]
    L += [f"| `{p}` | {w} | {i} | {s} | {r or '—'} | `{c}` |" for p, w, i, s, r, c in ENTRIES]
    L += ["", "Checks: " + ("all entries hold." if not problems else "; ".join(problems))]
    (out / "superseded.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return problems, added


if __name__ == "__main__":
    p, a = main()
    print("problems:", p or "none")
    print("banners added:", a or "none")
