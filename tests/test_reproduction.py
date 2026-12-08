"""Write-up R: the reproduction entry point. The timestamp-only comparison (`volatile_outputs.py`), the steps and check of
the final layer in `reproduce_final.sh`, and `docs/reproduction.md` against its sources."""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


V = _load("volatile_outputs")
D = _load("reproduction_doc")
STEPS = ["brier_rule", "rq2", "mutation_public", "figures", "tables", "numbers"]
FINAL = (ROOT / "scripts/reproduce_final.sh").read_text(encoding="utf-8")


def _j(o):
    return json.dumps(o, indent=1).encode()


def test_json_differing_only_in_timestamps():
    old = {"generated": "2026-10-27T10:00", "n": 941, "rows": [{"runtime_s": 12.0, "x": 0.5}]}
    assert V.same_but_volatile("a.json", _j(old), _j({**old, "generated": "2026-11-11T18:00"}))
    assert V.same_but_volatile("a.json", _j(old), _j({**old, "rows": [{"runtime_s": 99.0, "x": 0.5}]}))
    assert not V.same_but_volatile("a.json", _j(old), _j({**old, "n": 940}))
    assert not V.same_but_volatile("a.json", _j(old), _j({**old, "rows": [{"runtime_s": 12.0, "x": 0.6}]}))
    assert not V.same_but_volatile("a.json", b"{", b"{}")


def test_markdown_differing_only_in_timestamps():
    old = "# F7\n\nScored 2026-10-27 10:41.\n\n| a | 0.5 |\n- Runtime 5.4 min on 8 processes.\n"
    assert V.same_but_volatile("c.md", old.encode(), old.replace("2026-10-27 10:41", "2026-11-11 18:02")
                               .replace("5.4 min", "6.1 min").encode())
    assert not V.same_but_volatile("c.md", old.encode(), old.replace("0.5", "0.6").encode())
    assert not V.same_but_volatile("c.md", old.encode(), (old + "extra\n").encode())


def test_other_files_must_match_exactly():
    assert V.same_but_volatile("p.png", b"\x89PNG", b"\x89PNG")
    assert not V.same_but_volatile("p.csv", b"a,b\n2026-10-27 10:41\n", b"a,b\n2026-11-11 18:02\n")


def test_final_layer_order_and_check():
    steps = re.findall(r"^step (\S+)\s+(python \S+)", FINAL, flags=re.M)
    assert [n for n, _ in steps] == STEPS
    assert all((ROOT / c.split()[1]).exists() for _, c in steps)
    assert "--full" not in FINAL and "reproduce_chain" not in FINAL and "--untracked-files=all -- results" in FINAL
    assert "exit 1" in FINAL.split("# ---- the check")[1]


def _committed_timing(tmp_path):
    """The committed timing file the doc was written from: every run of reproduce_final.sh rewrites the working copy.
    Outside a git clone, the working copy."""
    rel = D.TIMING.relative_to(ROOT).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True)
    if r.returncode:
        return D.TIMING
    (tmp_path / "timing.tsv").write_bytes(r.stdout)
    return tmp_path / "timing.tsv"


def test_doc_matches_its_sources(tmp_path):
    a24 = json.loads(D.A24.read_text(encoding="utf-8"))
    a29 = json.loads(D.A29.read_text(encoding="utf-8"))
    timing = D.timing_rows(_committed_timing(tmp_path))
    doc = D.OUT.read_text(encoding="utf-8")
    assert doc == D.render(timing, a24, a29)
    assert [r["step"] for r in timing] == STEPS
    gpu = D.gpu_rows(a24)
    assert f"| total | | | | | {sum(r['train_gpu_hours'] for r in gpu):.1f} | |" in doc
    hosted = D.hosted_runs(a24)
    assert len(hosted) == len({r["source"] for r in a24 if r["train_gpu_hours"] == 0})      # one row per answer file
    assert sum(v[3] for v in hosted.values()) < a29["totals"]["requests"]
    assert f"{a29['totals']['requests']:,} requests" in doc and "--full" not in doc
    assert D.barred_words(doc) == [] and D.barred_words("an A22") == ["A22"]
