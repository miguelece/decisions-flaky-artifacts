"""Do FlakeBench and IDoFT overlap?

The transfer experiment scores IDoFT-trained models (`_xfb` runs) on all 8,210 FlakeBench tests. A FlakeBench test whose code an
IDoFT model trained on is not a transfer test. Over the frozen fold files' tests (8,210 FlakeBench, 3,693 IDoFT):

* projects: `project_key` sets, and how many tests of each dataset sit in shared projects;
* test code: FlakeBench tests whose `model_input` text equals an IDoFT test's (ADR 0003's duplicate rule: what
  the models see), with the label on each side;
* test names: FlakeBench tests whose (project, class, method) matches an IDoFT test, whatever the code.

The exclusion decision is a project decision; this script only counts.

    python scripts/overlap.py              # writes results/idoft_transfer/overlap.{json,md}
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.folds import project_key
from src.data.inputs import model_input
from src.pipeline import extra_test_rows

OUT = ROOT / "results" / "idoft_transfer"


def repo_key(r):
    """Repository name, lower case. FlakeBench names projects `owner_repo` (`apache_hadoop`), IDoFT `repo`
    (`hadoop`); GitHub owner names cannot contain `_`, so the repository starts after the first one."""
    p = project_key(r["project"])
    return p.split("_", 1)[1] if r["dataset"] == "flakebench" and "_" in p else p


def name_key(r):
    return repo_key(r), r["class_name"], r["method_name"]


def overlap(fb, idoft):
    """Counts of shared projects, identical model inputs and matching test names between two record lists."""
    fb_proj, id_proj = Counter(repo_key(r) for r in fb), Counter(repo_key(r) for r in idoft)
    shared = sorted(set(fb_proj) & set(id_proj))
    id_text = defaultdict(list)
    for r in idoft:
        id_text[str(model_input(r))].append(r)
    id_names = defaultdict(list)
    for r in idoft:
        id_names[name_key(r)].append(r)
    text_hits, name_hits = [], []
    for r in fb:
        hits = id_text.get(str(model_input(r)), [])
        if hits:
            text_hits.append({"test_id": r["test_id"], "project": r["project"], "fb_label": r["category"],
                              "idoft": [{"test_id": h["test_id"], "project": h["project"], "flaky": h["label_binary"]}
                                        for h in hits]})
        hits = id_names.get(name_key(r), []) if r["class_name"] else []
        if hits:
            name_hits.append({"test_id": r["test_id"], "fb_label": r["category"],
                              "idoft_flaky": sorted({h["label_binary"] for h in hits}),
                              "same_code": any(str(model_input(h)) == str(model_input(r)) for h in hits)})
    in_shared = [r for r in fb if repo_key(r) in shared]
    return {
        "n_flakebench": len(fb), "n_idoft": len(idoft),
        "projects": {"flakebench": len(fb_proj), "idoft": len(id_proj), "shared": shared,
                     "flakebench_tests_in_shared": len(in_shared),
                     "flakebench_flaky_in_shared": sum(r["label_binary"] for r in in_shared),
                     "idoft_tests_in_shared": sum(id_proj[p] for p in shared),
                     "per_shared_project": {p: {"flakebench": fb_proj[p], "idoft": id_proj[p]} for p in shared}},
        "identical_code": {"n_flakebench_tests": len(text_hits),
                           "n_flaky": sum(h["fb_label"] != "non-flaky" for h in text_hits),
                           "label_agrees": sum((h["fb_label"] != "non-flaky") == bool(h["idoft"][0]["flaky"])
                                               for h in text_hits),
                           # "<FlakeBench category> / IDoFT flaky|non-flaky" -> tests
                           "by_label": dict(Counter(f"{h['fb_label']} / IDoFT "
                                                    f"{'flaky' if h['idoft'][0]['flaky'] else 'non-flaky'}"
                                                    for h in text_hits).most_common()),
                           "same_repo": sum(repo_key({"dataset": "flakebench", "project": h["project"]})
                                            == repo_key({"dataset": "idoft", "project": h["idoft"][0]["project"]})
                                            for h in text_hits),
                           "tests": text_hits},
        "matching_names": {"n_flakebench_tests": len(name_hits),
                           "n_flaky": sum(h["fb_label"] != "non-flaky" for h in name_hits),
                           "n_same_code": sum(h["same_code"] for h in name_hits)},
    }


def main(out=OUT):
    res = overlap(extra_test_rows("flakebench"), extra_test_rows("idoft"))
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "overlap.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    p, t, n = res["projects"], res["identical_code"], res["matching_names"]
    lines = ["# FlakeBench / IDoFT overlap", "",
             f"Frozen fold files: {res['n_flakebench']} FlakeBench tests, {res['n_idoft']} IDoFT tests.", "",
             "| Check | FlakeBench tests | of which flaky | Note |", "|---|---|---|---|",
             f"| In a project IDoFT also has ({len(p['shared'])} of {p['flakebench']} FlakeBench projects; "
             f"IDoFT has {p['idoft']}) | {p['flakebench_tests_in_shared']} | {p['flakebench_flaky_in_shared']} | "
             f"{p['idoft_tests_in_shared']} IDoFT tests in those projects |",
             f"| Same (project, class, method) as an IDoFT test | {n['n_flakebench_tests']} | {n['n_flaky']} | "
             f"{n['n_same_code']} also have identical model input |",
             f"| Identical model input to an IDoFT test | {t['n_flakebench_tests']} | {t['n_flaky']} | "
             f"binary label agrees with IDoFT on {t['label_agrees']}; same repository for {t['same_repo']} |",
             "", "Identical model input, by label (FlakeBench / IDoFT):", "", "| Labels | Tests |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in t["by_label"].items()]
    if p["shared"]:
        lines += ["", "| Shared project | FlakeBench tests | IDoFT tests |", "|---|---|---|"]
        lines += [f"| {k} | {v['flakebench']} | {v['idoft']} |" for k, v in p["per_shared_project"].items()]
    (Path(out) / "overlap.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return res


if __name__ == "__main__":
    main()
