"""Final report H: the public mutation score. The saved run against both records, the macros in numbers.tex, the
rebuild-test attribution, and each stop."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("mutation_public", ROOT / "scripts" / "mutation_public.py")
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
load = lambda p: json.loads(p.read_text(encoding="utf-8"))


def test_saved_output_reproduces_and_matches_both_records():
    r = H.build(load(H.PUBLIC), load(H.FULL))
    assert r == load(H.OUT / "summary.json")
    assert (H.OUT / "summary.md").read_text(encoding="utf-8") == H.md(r)
    m = r["macros"]
    for name, rec in (("Public", load(H.PUBLIC)), ("Full", load(H.FULL))):
        det = sum(v["score"]["detected"] for v in rec.values())
        tested = sum(v["score"]["tested"] for v in rec.values())
        assert m[f"HMutation{name}Detected"] == f"{det:,}" and m["HMutationMutants"] == f"{tested:,}"
        assert m[f"HMutation{name}Score"] == f"{100 * det / tested:.1f}"
    assert (m["HMutationPublicScore"], m["HMutationFullScore"]) == ("91.7", "93.4")       # H's log entry
    assert int(m["HMutationFullOnly"]) == int(m["HMutationPilotOnly"]) + int(m["HMutationReproFlakeOnly"]) == 20
    full_det = int(m["HMutationFullDetected"].replace(",", ""))
    pub_det = int(m["HMutationPublicDetected"].replace(",", ""))
    assert full_det - pub_det == int(m["HMutationFullOnly"])


def test_macros_are_in_numbers_tex_with_their_source():
    tex = (ROOT / "results/final/numbers.tex").read_text(encoding="utf-8")
    rec = load(ROOT / "results/final/numbers.json")
    macros = load(H.OUT / "summary.json")["macros"]
    assert rec["counts"]["h"] == len(macros) == 12
    for k, v in macros.items():
        assert f"\\newcommand{{\\{k}}}{{{v}}}" in tex
        assert rec["macros"][k] == {"value": v, "source": "results/mutation_public/summary.json", "key": f"macros/{k}",
                                    "ledger": None}


def test_numbers_tex_regenerates_with_the_h_macros(tmp_path):
    spec = importlib.util.spec_from_file_location("final_numbers", ROOT / "scripts" / "final_numbers.py")
    fn = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fn)
    rec = fn.main(tex_path=tmp_path / "numbers.tex", out=tmp_path)
    assert (tmp_path / "numbers.tex").read_bytes() == (ROOT / "results/final/numbers.tex").read_bytes()
    assert (tmp_path / "numbers.json").read_bytes() == (ROOT / "results/final/numbers.json").read_bytes()
    assert all(k in rec["macros"] for k in load(H.OUT / "summary.json")["macros"])


def test_rebuild_attribution_by_function():
    src = (ROOT / "src/data/folds.py").read_text(encoding="utf-8")
    spans = H.F3.units(src)
    build = next(lo for lo, hi, n in spans if n == "build_folds")
    category = next(lo for lo, hi, n in spans if n == "assign_category_folds")
    assert H.attribute("src/data/folds.py", build + 1) == "pilot"
    assert H.attribute("src/data/folds.py", category + 1) == "reproflake"
    other = next(lo for lo, hi, n in spans if H.F3.NEW_TESTS["src/data/folds.py"].get(n) not in H.REBUILD.values())
    with pytest.raises(SystemExit, match="not one rebuild test"):
        H.attribute("src/data/folds.py", other)


def _pair():
    return load(H.PUBLIC), load(H.FULL)


def test_stops():
    pub, full = _pair()
    p = copy.deepcopy(pub)
    p["metrics"]["mutants"][0]["status"] = "bad_survived"                  # count no longer matches its score block
    with pytest.raises(SystemExit, match="score block"):
        H.build(p, full)
    p = copy.deepcopy(pub)
    p["bootstrap"]["mutants"][0]["key"] += "x"
    with pytest.raises(SystemExit, match="different mutants"):
        H.full_only(p, full)
    f = copy.deepcopy(full)                                               # a public-only detection
    m = next(m for m in f["metrics"]["mutants"] if m["status"] in H.DETECTED)
    m["status"] = "bad_survived"
    with pytest.raises(SystemExit, match="public suite alone"):
        H.full_only(pub, f)
    p = copy.deepcopy(pub)
    del p["folds"]
    with pytest.raises(SystemExit, match="different modules"):
        H.build(p, full)
