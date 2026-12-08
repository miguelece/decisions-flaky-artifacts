"""Final report H: the mutation score with only the tests the public repository ships (project decision, 2026-11-12, "91.7%,
public suite": the report quotes it, and says the two fold-rebuild tests raise it to the full suite's figure).

Inputs, both saved as their script wrote them:
* `results/mutation_public/mutation_public.json`: `scripts/mutation.py report` in a clone of the curated repository's `main`
  @796b2c7 with the README's data only (FlakyLens @ec87cc2, FlakyXbert @f7b7b27): no hosted answers, no pilot fold,
  no ReproFlake extraction, no CUDA; the shipped test map, so the same mutants and test selection as F3 (2026-11-12).
* `results/mutation/mutation.json`: F3's final run with the working repository's suite.

Writes `results/mutation_public/summary.json` and `summary.md`: each module's detected of tested in both runs; the mutants only the full
suite detects, each attributed to the F3 test written for its function (`mutation.NEW_TESTS`); the score with the
ReproFlake extraction present, inferred from those attributions (not measured); and the macros `numbers.tex` reads.
It stops unless both runs hold the same mutants, each module's counts equal its record's own score block, nothing is
detected by the public suite alone, and every full-only mutant has exactly one of the two rebuild tests.
"""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "results/mutation_public/mutation_public.json"
FULL = ROOT / "results/mutation/mutation.json"
OUT = ROOT / "results/mutation_public"
_spec = importlib.util.spec_from_file_location("mutation", ROOT / "scripts/mutation.py")
F3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F3)
DETECTED = set(F3.DETECTED)
REBUILD = {"pilot": F3._FB_REBUILD, "reproflake": F3._RF_REBUILD}
REASON = {"pilot": "needs the unpublished pilot fold",
          "reproflake": "needs ReproFlake's extracted tests (the README's metadata download and `reproflake_tests.py "
                        "extract`, 2.3 GB)"}


def counts(module):
    """(detected, tested) from the mutants, checked against the record's own score block."""
    ms = module["mutants"]
    detected = sum(m["status"] in DETECTED for m in ms)
    tested = sum(m["status"] not in ("skipped", "untested") for m in ms)
    s = module["score"]
    if (detected, tested) != (s["detected"], s["tested"]):
        raise SystemExit(f"{module['path']}: {detected}/{tested} against its score block {s['detected']}/{s['tested']}")
    return detected, tested


def full_only(public, full):
    """[(key, path, line)] detected with the full suite and not with the public one; stops on the reverse."""
    out = []
    for slug, f in full.items():
        p = {m["key"]: m["status"] for m in public[slug]["mutants"]}
        if set(p) != {m["key"] for m in f["mutants"]}:
            raise SystemExit(f"{slug}: the two runs hold different mutants")
        for m in f["mutants"]:
            a, b = m["status"] in DETECTED, p[m["key"]] in DETECTED
            if b and not a:
                raise SystemExit(f"{m['key']}: detected by the public suite alone")
            if a and not b:
                out.append((m["key"], f["path"], m["line"]))
    return out


def attribute(path, line, root=ROOT):
    """'pilot' or 'reproflake': the rebuild test F3 added for the function holding `line`."""
    spans = F3.units((root / path).read_text(encoding="utf-8"))
    unit = F3.unit_at(spans, line) or ""
    tests = F3.NEW_TESTS.get(path, {}).get(unit)
    hit = [k for k, t in REBUILD.items() if tests == t]
    if len(hit) != 1:
        raise SystemExit(f"{path}:{line} ({unit or 'module level'}): tests {tests} are not one rebuild test")
    return hit[0]


def pct(d, t):
    return f"{100 * d / t:.1f}"


def build(public, full):
    if set(public) != set(full):
        raise SystemExit("the two runs cover different modules")
    modules = {}
    for slug in full:
        (pd, pt), (fd, ft) = counts(public[slug]), counts(full[slug])
        if pt != ft:
            raise SystemExit(f"{slug}: {pt} tested in public, {ft} in full")
        modules[slug] = {"path": full[slug]["path"], "tested": ft, "public": pd, "full": fd}
    extra = [{"key": k, "line": line, "test": attribute(path, line)} for k, path, line in full_only(public, full)]
    by_test = Counter(e["test"] for e in extra)
    n = sum(m["tested"] for m in modules.values())
    pub, ful = sum(m["public"] for m in modules.values()), sum(m["full"] for m in modules.values())
    with_extraction = ful - by_test["pilot"]
    folds = modules["folds"]
    macros = {
        "HMutationMutants": f"{n:,}",
        "HMutationPublicDetected": f"{pub:,}", "HMutationPublicScore": pct(pub, n),
        "HMutationFullDetected": f"{ful:,}", "HMutationFullScore": pct(ful, n),
        "HMutationFoldsPublicScore": pct(folds["public"], folds["tested"]),
        "HMutationFoldsFullScore": pct(folds["full"], folds["tested"]),
        "HMutationFullOnly": str(len(extra)), "HMutationPilotOnly": str(by_test["pilot"]),
        "HMutationReproFlakeOnly": str(by_test["reproflake"]),
        "HMutationWithExtractionDetected": f"{with_extraction:,}",
        "HMutationWithExtractionScore": pct(with_extraction, n),
    }
    return {"modules": modules, "full_only": extra, "full_only_by_test": dict(sorted(by_test.items())),
            "with_extraction": {"detected": with_extraction, "inferred": True}, "macros": macros}


def md(r):
    m = r["macros"]
    L = ["# The public mutation score (H)", "",
         "`python scripts/mutation_public.py`. The same mutants and test selection, run twice:",
         "- **Full suite:** the working repository's tests (F3's final run, `results/mutation/mutation.json`).",
         "- **Public suite:** a clone of the curated repository with the README's data only: no hosted answers, no "
         "pilot fold, no ReproFlake extraction, no CUDA (`results/mutation_public/mutation_public.json`).", "",
         "| Module | Mutants tested | Full suite: detected | Score | Public suite: detected | Score |",
         "|---|---:|---:|---:|---:|---:|"]
    for s in r["modules"].values():
        L.append(f"| `{s['path']}` | {s['tested']:,} | {s['full']:,} | {pct(s['full'], s['tested'])}% | "
                 f"{s['public']:,} | {pct(s['public'], s['tested'])}% |")
    L += [f"| **All five** | {m['HMutationMutants']} | {m['HMutationFullDetected']} | {m['HMutationFullScore']}% | "
          f"{m['HMutationPublicDetected']} | {m['HMutationPublicScore']}% |", "",
          f"The {m['HMutationFullOnly']} mutants only the full suite detects, by the test F3 wrote for their function:"]
    for k, n in r["full_only_by_test"].items():
        L.append(f"- {n}: `{REBUILD[k][0]}`, which {REASON[k]}.")
    L += ["", f"With ReproFlake's extraction present, these attributions imply {m['HMutationWithExtractionDetected']} "
          f"of {m['HMutationMutants']} ({m['HMutationWithExtractionScore']}%); inferred, not measured."]
    return "\n".join(L) + "\n"


def main(out=OUT):
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    r = build(load(PUBLIC), load(FULL))
    (out / "summary.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(md(r), encoding="utf-8")
    return r


if __name__ == "__main__":
    print(main()["macros"])
    sys.exit(0)
