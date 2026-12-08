"""The frozen fold files obey every fold rule (skipped when the files or data/raw are absent)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import FLAKEBENCH_CSV, IDOFT_CSV, load_flakebench, load_idoft
from src.data.folds import (FOLDS_DIR, TOLERANCE, assign_test_folds, build_folds, choose_validation, deduplicate,
                            idoft_twins, load_folds, project_clusters, project_key, split_groups, write_frozen)
from src.data.inputs import model_input

SOURCES = {"flakebench": (FLAKEBENCH_CSV, load_flakebench), "idoft": (IDOFT_CSV, load_idoft)}
ROOT = Path(__file__).resolve().parents[1]


# ---- unit behaviour

def _rec(tid, project, label):
    return {"test_id": tid, "project": project, "label_binary": label}


def test_deduplicate_keeps_smallest_id_and_every_conflicting_row():
    recs = [_rec("t3", "a", 0), _rec("t1", "b", 0), _rec("t2", "a", 1), _rec("t4", "c", 0), _rec("t5", "c", 1)]
    texts = {"t1": "x", "t3": "x", "t2": "y", "t4": "z", "t5": "z"}
    kept, dropped, conflicting = deduplicate(recs, texts)
    assert [r["test_id"] for r in kept] == ["t1", "t2", "t4", "t5"]
    assert dropped == {"t3": "t1"} and conflicting == [["t4", "t5"]]


def test_projects_sharing_a_text_are_linked_case_insensitively():
    recs = [_rec("t1", "Struts", 1), _rec("t2", "struts", 0), _rec("t3", "b", 0), _rec("t4", "c", 1)]
    clusters = project_clusters(recs, {"t1": "p", "t2": "q", "t3": "r", "t4": "r"})
    assert clusters["struts"] == "struts" and clusters["b"] == clusters["c"] == "b+c"


def test_assign_test_folds_balances_counts_and_flaky():
    sizes = {f"p{i}": (10 + i % 7, i % 3) for i in range(40)}
    fold = assign_test_folds(sizes, seed=1)
    n = [sum(sizes[c][0] for c in fold if fold[c] == k) for k in range(1, 5)]
    f = [sum(sizes[c][1] for c in fold if fold[c] == k) for k in range(1, 5)]
    assert max(n) - min(n) <= 7 and max(f) - min(f) <= 2 and assign_test_folds(sizes, seed=1) == fold


def test_frozen_files_are_never_overwritten(tmp_path):
    write_frozen({"a": 1}, "toy", tmp_path)
    assert load_folds("toy", tmp_path) == {"a": 1}
    with pytest.raises(FileExistsError, match=r"toy\.json is frozen; later tasks read it, never regenerate it$"):
        write_frozen({"a": 2}, "toy", tmp_path)
    (tmp_path / "toy.json").write_text('{"a": 3}\n', encoding="utf-8")
    with pytest.raises(ValueError, match=r"toy\.json: SHA-256 [0-9a-f]{64} does not match the frozen [0-9a-f]{64}$"):
        load_folds("toy", tmp_path)


def test_frozen_file_bytes_and_a_new_nested_directory(tmp_path):
    """The exact bytes (1-space indent, UTF-8 kept) the frozen files' SHA-256 digests cover."""
    digest = write_frozen({"p": "café"}, "toy", tmp_path / "a" / "b")
    data = (tmp_path / "a" / "b" / "toy.json").read_bytes()
    assert data == '{\n "p": "café"\n}\n'.encode("utf-8")
    assert digest == __import__("hashlib").sha256(data).hexdigest()


def test_split_groups_reports_a_group_across_two_folds():
    fold_of = {"a": 1, "b": 2, "c": 1, "d": 1}
    assert split_groups([["a", "b"], ["c", "d"]], fold_of) == [["a", "b"]]


def test_build_folds_links_projects_that_share_a_conflicting_input():
    """FlakeBench and IDoFT have no linked cluster, so the frozen files leave `clusters` empty."""
    rng = np.random.default_rng(0)
    recs, texts = [], {}
    for p in range(16):
        for j in range(int(rng.integers(6, 14))):
            recs.append({"test_id": f"t{p:02d}{j:02d}", "project": f"p{p:02d}", "label_binary": int(rng.random() < 0.3)})
            texts[recs[-1]["test_id"]] = f"void m{p}_{j}() {{}}"
    recs += [{"test_id": "x1", "project": "p00", "label_binary": 1}, {"test_id": "x2", "project": "p01", "label_binary": 0}]
    texts.update(x1="void shared() {}", x2="void shared() {}")
    content = build_folds(recs, texts, "idoft")
    assert content["clusters"] == {"p00+p01": ["p00", "p01"]} and content["counts"]["clusters"] == 15
    assert content["conflicting_groups"] == [["x1", "x2"]] and content["fold_of"]["x1"] == content["fold_of"]["x2"]


def test_choose_validation_returns_the_chosen_clusters_share_size_and_tolerance_flag():
    sizes = {f"c{i:02d}": (8 + 5 * (i % 4), (3 * i) % 7) for i in range(30)}
    total = sum(n for n, _ in sizes.values())
    chosen, share, frac, ok = choose_validation(sizes, list(sizes), target_share=0.3, tolerance=0.02, seed=4)
    n, f = sum(sizes[c][0] for c in chosen), sum(sizes[c][1] for c in chosen)
    assert share == f / n and frac == n / total
    assert 0.85 * 0.2 * total <= n <= 1.15 * 0.2 * total
    assert ok == (abs(share - 0.3) <= 0.02)
    assert choose_validation(sizes, list(sizes), target_share=0.99, tolerance=0.01, seed=4)[3] is False


# ---- the frozen files

@pytest.fixture(scope="module", params=sorted(SOURCES))
def frozen(request):
    name = request.param
    csv, load = SOURCES[name]
    if not (FOLDS_DIR / f"{name}.json").exists() or not Path(csv).exists():
        pytest.skip(f"{name}: fold file or raw data not present")
    records = load()
    return name, load_folds(name), {r["test_id"]: r for r in records}, records


def test_test_folds_are_project_disjoint_and_cover_the_kept_tests(frozen):
    name, folds, by_id, _ = frozen
    project_fold = {}
    for t, k in folds["fold_of"].items():
        p = project_key(by_id[t]["project"])
        assert project_fold.setdefault(p, k) == k, f"{p} in two folds"
    assert len(folds["fold_of"]) == folds["counts"]["kept"]
    assert set(folds["fold_of"]).isdisjoint(folds["dropped_duplicates"]) and set(folds["fold_of"]).isdisjoint(folds["excluded_empty"])


def test_validation_is_project_disjoint_and_prevalence_matched(frozen):
    name, folds, by_id, _ = frozen
    for s in folds["splits"]:
        k = s["fold"]
        val = set(folds["validation"][str(k)])
        test = {t for t, f in folds["fold_of"].items() if f == k}
        train = {t for t, f in folds["fold_of"].items() if f != k} - val
        proj = lambda ids: {project_key(by_id[t]["project"]) for t in ids}
        assert val and val.isdisjoint(test) and proj(val).isdisjoint(proj(train)) and proj(val).isdisjoint(proj(test))
        assert abs(s["val_share"] - s["test_share"]) <= TOLERANCE[name] and s["val_within_tolerance"]


def test_no_model_input_appears_twice_except_conflicting_groups(frozen):
    _, folds, by_id, _ = frozen
    seen = {}
    for t in folds["fold_of"]:
        seen.setdefault(str(model_input(by_id[t])), []).append(t)
    repeated = sorted(sorted(g) for g in seen.values() if len(g) > 1)
    assert repeated == folds["conflicting_groups"]
    assert not split_groups(folds["conflicting_groups"], folds["fold_of"])


def test_rebuilding_from_the_raw_data_reproduces_the_frozen_file(frozen):
    """`build_folds` on today's code and raw data gives the frozen file exactly. Built in memory, as
    `scripts/build_folds.py` does before writing; nothing is written."""
    name, folds, _, records = frozen
    spec = importlib.util.spec_from_file_location("build_folds", ROOT / "scripts" / "build_folds.py")
    build_script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build_script)
    if name == "flakebench" and not build_script.PILOT_TEST.exists():
        pytest.skip("the pilot fold (flaky-calibration) is not present")
    texts = {r["test_id"]: str(model_input(r)) for r in records}
    content = build_folds(records, texts, name, pilot_test_projects=build_script.pilot_test_projects(name))
    if name == "idoft":
        fold_of = content["fold_of"]
        content["counts"]["twins_kept"] = sum(a in fold_of and b in fold_of for a, b in idoft_twins(records))
    assert content == folds


def test_idoft_twins_share_a_fold(frozen):
    name, folds, _, records = frozen
    if name != "idoft":
        pytest.skip("IDoFT only")
    twins = [(a, b) for a, b in idoft_twins(records) if a in folds["fold_of"] and b in folds["fold_of"]]
    assert len(twins) == folds["counts"]["twins_kept"] and not split_groups(twins, folds["fold_of"])
