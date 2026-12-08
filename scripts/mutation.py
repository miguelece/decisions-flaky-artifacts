"""Mutation score of the analysis library with mutmut 2.5.1, per module, and every survivor.

Targets (metrics, bootstrap, calibration, folds; never training code): `MODULES`. Each module is mutated in
its own throwaway copy of the working tree under ~/mut_runs/<slug> (tracked and untracked-not-ignored files, the
ignored `data/processed/` copied, `data/raw` and `data/external` linked; nothing writes to them; ~/mut_runs also
links `flaky-calibration`, which the FlakeBench fold rebuild test reads beside the repository), so the repository
itself is never mutated and the five runs go in parallel. `--shards` splits a module over several copies.

Test selection per mutant. `map` runs every test file once under a profiler that records which functions of the
target modules it calls (`results/mutation/test_map.json`, with each file's time). mutmut's `pre_mutation` hook then
runs, for a mutant inside function F (the outermost function or method around the mutated line, decorators
included), only the test files that call F, fastest first, with `-x`. A test file that never calls F never runs F's
body or uses F's defaults, so this loses no kill. A mutant outside every function (a constant, a class attribute)
runs every test file that calls anything in the module, which is also mutmut's default command and baseline. A
mutant in a function no selected test calls is checked by importing the module, the only way such a test could see
it. Test files over `SLOW` seconds in the map (end-to-end runs on stand-in models) are left out of every selection:
each takes one to eight minutes, and every surviving mutant would run them all. pytest's exit code 2 (a mutant that
stops the module importing) counts as killed: mutmut 2 alone would count it as survived.

Score = detected / tested, detected = killed + suspicious (killed, but slower than mutmut's limit) + timed out.
Every survivor of the first run is listed in `mutation.md` with what happened to it: killed by a test added for it
(`NEW_TESTS`), or explained as equivalent (no input can tell it apart) or unimportant (`EXPLAINED`).

    python scripts/mutation.py map               # results/mutation/test_map.json (~10 min, 6 workers)
    python scripts/mutation.py run [slug ...]    # mutmut, one copy per module, in parallel (~1 h)
    python scripts/mutation.py report --initial  # results/mutation/mutation_initial.json and mutation.md
    python scripts/mutation.py run --refresh     # after adding tests: re-test the survivors only
    python scripts/mutation.py report            # results/mutation/mutation.{json,md}, first run against now
"""
import argparse
import ast
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "mutation"
WORK = Path.home() / "mut_runs"
MODULES = {"metrics": "src/eval/metrics.py", "bootstrap": "src/eval/bootstrap.py",
           "posthoc": "src/calibration/posthoc.py", "temperature": "src/calibration/temperature.py",
           "folds": "src/data/folds.py"}
PYTEST = ["-q", "-x", "-p", "no:cacheprovider", "-W", "ignore"]
SLOW = 60.0                     # seconds in the map: end-to-end files left out of every selection
ENV = {"USE_TF": "0", "HF_HUB_OFFLINE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
DETECTED = ("ok_killed", "ok_suspicious", "bad_timeout")
STATUSES = ("ok_killed", "ok_suspicious", "bad_timeout", "bad_survived", "skipped", "untested")

# Tests added for the first run's survivors: module path -> {function (unit; "" = module level): [tests]}.
# mutmut does not record which test kills a mutant, so the report names these beside each survivor killed later.
_M, _C, _MC = "tests/test_metrics.py::", "tests/test_calibration.py::", "tests/test_metrics_calibration.py::"
_F, _R = "tests/test_folds.py::", "tests/test_reproflake_folds.py::"
_FB_REBUILD = [_F + "test_rebuilding_from_the_raw_data_reproduces_the_frozen_file"]
_RF_REBUILD = [_R + "test_rebuilding_from_the_extracted_tests_reproduces_the_frozen_file"]
_PARAMS = [_C + "test_params_name_every_fitted_value"]
_RAISES = [_C + "test_apply_before_fit_and_mismatched_lengths_raise"]
NEW_TESTS = {
    "src/eval/bootstrap.py": {
        "": [_M + "test_defaults_are_the_docs_1000_resamples_and_the_project_seed"],
        "project_resamples": [_M + "test_every_resample_draws_as_many_whole_projects_as_there_are"],
        "_summary": [_M + "test_summary_is_the_central_interval_with_the_drop_count"],
        "paired_bootstrap": [_M + "test_paired_bootstrap_default_is_a_95_percent_interval"]},
    "src/calibration/temperature.py": {
        "fit_temperature": [_MC + "test_fit_temperature_recovers_a_temperature_below_one_and_clips_at_twenty"],
        "p_flaky": [_MC + "test_p_flaky_divides_by_the_temperature_and_survives_large_logits"],
        "fit_platt": [_MC + "test_platt_uses_the_logit_difference_and_the_bias_sign"],
        "platt_p": [_MC + "test_platt_uses_the_logit_difference_and_the_bias_sign"]},
    "src/eval/metrics.py": {
        "": [_M + "test_constants_the_doc_fixes", _M + "test_nll_by_hand_on_both_classes_and_the_default_clip"],
        "bin_ids": [_M + "test_width_bins_put_one_in_the_last_bin_and_unknown_schemes_are_refused"],
        "ece": [_M + "test_ece_of_no_prediction_is_none_and_of_one_is_its_gap"],
        "reliability_table": [_M + "test_reliability_rows_and_the_small_bin_boundary"],
        "brier_decomposition": [_M + "test_brier_decomposition_by_hand_with_three_bins"],
        "macro_f1": [_M + "test_a_label_neither_seen_nor_predicted_scores_zero"],
        "nll": [_M + "test_nll_by_hand_on_both_classes_and_the_default_clip"],
        "binary_metrics": [_M + "test_binary_metrics_threshold_clip_and_nonflaky_mean",
                           _M + "test_binary_metrics_keys_and_width_and_mass_values",
                           _M + "test_a_label_neither_seen_nor_predicted_scores_zero"],
        "report": [_M + "test_binary_metrics_keys_and_width_and_mass_values"],
        "per_category_auprc": [_M + "test_per_category_auprc_is_none_for_a_category_with_no_test_or_every_test"],
        "category_prior_baselines": [_M + "test_category_prior_baselines_defaults_labels_and_plain_fold_keys"],
        "multiclass_metrics": [_M + "test_multiclass_metrics_keys_values_and_flaky_only_without_nonflaky_tests",
                               _M + "test_a_label_neither_seen_nor_predicted_scores_zero"]},
    "src/calibration/posthoc.py": {
        "": _PARAMS + [_C + "test_make_names"],
        "check_disjoint": _RAISES, "Calibrator.fit": _RAISES, "Calibrator.apply": _RAISES,
        "_logits": [_C + "test_logits_must_be_two_dimensional_with_two_columns"],
        "_nll_fit": [_C + "test_a_fit_warns_only_when_the_optimizer_fails"],
        "TemperatureScaling.params": _PARAMS, "BiasCorrectedTS.params": _PARAMS, "PlattScaling.params": _PARAMS,
        "KnownPrior.params": _PARAMS, "EMPriorAdaptation.params": _PARAMS,
        "BiasCorrectedTS._fit": [_C + "test_bcts_fix_absent_frees_a_class_seen_once_and_fixes_class_one"],
        "BiasCorrectedTS._apply": [_C + "test_class_count_and_platt_are_checked"],
        "PlattScaling._fit": [_C + "test_class_count_and_platt_are_checked"],
        "saerens_em": [_C + "test_em_stops_at_the_first_step_under_tolerance", _C + "test_em_reports_non_convergence"],
        "make": [_C + "test_make_names"]},
    "src/data/folds.py": {
        "": _FB_REBUILD, "_cost": _FB_REBUILD, "assign_test_folds": _FB_REBUILD, "choose_validation": _FB_REBUILD,
        "build_folds": _FB_REBUILD,
        "split_groups": [_F + "test_split_groups_reports_a_group_across_two_folds"],
        "_category_cost": _RF_REBUILD, "assign_category_folds": _RF_REBUILD, "choose_category_validation": _RF_REBUILD,
        "write_frozen": [_F + "test_frozen_file_bytes_and_a_new_nested_directory",
                         _F + "test_frozen_files_are_never_overwritten"],
        "load_folds": [_F + "test_frozen_files_are_never_overwritten"]},
}
# Survivors kept: "path:line:index" -> (kind, reason). "equivalent": no input changes the result (beyond the case
# named); "unimportant": the result moves only below a tolerance the code already accepts.
_CLIP = ("unimportant", "moves a probability clip of about 1e-12 from 0 or 1; nothing changes for probabilities "
                        "farther than that from 0 and 1")
_START = ("unimportant", "moves the optimizer's starting point; L-BFGS-B reaches the same optimum")
_EQ_STEP = ("equivalent", "`<=` for `<` on a floating-point step: differs only when the step equals the tolerance")
_SAME_FOLDS = ("rebuilding the frozen fold files with the mutant gives them exactly (`test_rebuilding_*`), and the "
               "files are never rebuilt, so no fold the study uses can change")
_FOLDS = {
    ("unimportant", "replaces (x - 1)^2 in the fold cost by (x + 1)^2 or (x - 2)^2; the two differ by a term linear in "
                    "the fold shares, whose sum is the same for every candidate move, so moves rank the same except "
                    "where rounding splits an exact tie (as for the killed sibling `n / n_target - 2`); "
                    + _SAME_FOLDS): ["109:1", "109:7", "109:8"],
    ("equivalent", "the floor on the flaky target only matters with no flaky test, where every flaky share is 0 "
                   "either way"): ["116:2"],
    ("unimportant", "one more seeded local move or search trial; " + _SAME_FOLDS): ["112:0", "141:0", "244:0", "274:0"],
    ("unimportant", "changes a bound, a tie-break or a stop rule of the seeded search for a validation set; the "
                    "synthetic contract (share, size within 15% of the goal, tolerance flag) still holds and "
                    + _SAME_FOLDS): ["154:0", "154:1", "154:2", "154:3", "155:0", "157:0", "159:0", "159:2", "160:0",
                                     "162:1", "162:4", "163:1", "165:3"],
    ("equivalent", "changes only columns of categories with no test, which the cost then masks out"): ["240:0",
                                                                                                         "240:2"],
    ("unimportant", "treats a category with at most one test per fold as empty; ReproFlake has none, and "
                    + _SAME_FOLDS): ["240:1", "241:6"],
    ("unimportant", "scales every category target by the same factor (16), which ranks moves the same except where "
                    "rounding splits an exact tie; " + _SAME_FOLDS): ["250:0"],
    ("unimportant", "changes the seeded local moves after the greedy assignment; on ReproFlake and in the unit test "
                    "no move ever improves on the greedy assignment, so the loop never changes a fold; "
                    + _SAME_FOLDS): ["262:0", "263:0", "264:0", "269:0", "270:0"],
    ("equivalent", "`pool >= 0` also checks categories no candidate has, where no cluster can hold more than half of "
                   "zero tests"): ["283:2"],
    ("unimportant", "changes the guard's boundary or a bound, a tie-break or a stop rule of the seeded search for a "
                    "ReproFlake validation set; the guard test still passes and " + _SAME_FOLDS):
        ["283:3", "283:6", "291:2", "291:3", "294:1", "296:1", "296:3", "297:0", "299:0", "299:1", "299:2", "299:3"],
}
EXPLAINED = {
    **{f"src/data/folds.py:{k}": why for why, keys in _FOLDS.items() for k in keys},
    "src/eval/metrics.py:36:1": ("equivalent", "`/` for `//`: the integer array truncates the non-negative quotient on "
                                               "assignment, which is floor division"),
    "src/eval/metrics.py:36:2": ("equivalent", "`max(len, 2)` for `max(len, 1)`: differs only for one prediction, "
                                               "which lands in bin 0 either way"),
    "src/eval/metrics.py:155:0": ("equivalent", "`<` for `<=` against `max_risk + 1e-12`: differs only when a risk "
                                                "equals that sum exactly"),
    "src/eval/metrics.py:155:2": ("unimportant", "the rounding guard 1e-12 becomes 2e-12; risks are ratios of small "
                                                 "integers"),
    "src/eval/metrics.py:174:2": ("equivalent", "the flaky F1's `zero_division` applies only with no flaky test and no "
                                                "flaky prediction, which the `flaky.any()` guard excludes"),
    "src/eval/metrics.py:186:1": ("equivalent", "`int(101 * e)` gives the same key names (1, 5, 10) for the error "
                                                "levels 0.01, 0.05 and 0.10"),
    "src/eval/metrics.py:199:0": ("equivalent", "the default of `report`'s `nonflaky` argument: `report` never reads "
                                                "it"),
    "src/calibration/posthoc.py:55:0": ("equivalent", "the base class's `name`: every calibrator sets its own and the "
                                                      "base class is never used directly"),
    "src/calibration/posthoc.py:55:1": ("equivalent", "the base class's `name`: every calibrator sets its own and the "
                                                      "base class is never used directly"),
    "src/calibration/posthoc.py:106:3": _START,
    "src/calibration/posthoc.py:167:0": _START,
    "src/calibration/posthoc.py:167:1": _START,
    "src/calibration/posthoc.py:222:0": _CLIP,
    "src/calibration/posthoc.py:223:0": ("equivalent", "multiplies instead of divides by the row sums before EM; "
                                                       "`reweight` renormalizes every row, so a row's scale never "
                                                       "matters"),
    "src/calibration/posthoc.py:225:1": ("equivalent", "`it` starts at 1: read only if the loop never runs "
                                                       "(max_iter < 1), where both versions fail on the unset `step`"),
    "src/calibration/posthoc.py:230:0": _EQ_STEP,
    "src/calibration/posthoc.py:254:0": ("unimportant", "`diagnostics` before the first `apply` is \"\" instead of "
                                                        "None: both are falsy and nothing reads it before `apply`"),
    "src/calibration/temperature.py:11:0": ("unimportant", "L-BFGS step size 0.1 becomes 1.1; the strong-Wolfe line "
                                                           "search reaches the same optimum"),
    "src/calibration/temperature.py:11:1": ("unimportant", "L-BFGS iteration cap 200 becomes 201; the fit converges "
                                                           "first"),
    "src/calibration/temperature.py:34:4": ("equivalent", "`reshape(-2, 1)`: NumPy reads a negative size as "
                                                          "\"infer\", like -1"),
    "src/calibration/temperature.py:35:0": ("unimportant", "C 1e6 becomes 2e6; both leave the logistic fit "
                                                           "effectively unregularized"),
    "src/calibration/temperature.py:35:1": ("unimportant", "iteration cap 1000 becomes 1001; the solver converges "
                                                           "first"),
    "src/calibration/temperature.py:44:0": ("unimportant", "EM iteration cap 200 becomes 201; EM stops at its "
                                                           "tolerance first"),
    "src/calibration/temperature.py:44:1": ("unimportant", "EM tolerance 1e-8 becomes 2e-8; the estimate moves by "
                                                           "less than the tolerance"),
    "src/calibration/temperature.py:47:0": _CLIP,
    "src/calibration/temperature.py:47:1": _CLIP,
    "src/calibration/temperature.py:47:2": _CLIP,
    "src/calibration/temperature.py:47:3": _CLIP,
    "src/calibration/temperature.py:53:0": ("unimportant", "`abs(new + pi_t) < tol` never holds, so EM runs all 200 "
                                                           "iterations from its fixed point; the estimate is unchanged"),
    "src/calibration/temperature.py:53:1": _EQ_STEP,
    "src/calibration/temperature.py:55:0": ("unimportant", "`continue` for `break` after convergence: the remaining "
                                                           "iterations stay at the fixed point"),
}


# ---------------------------------------------------------------- test map

class _Calls:
    """Profiler recording the qualified names of target-module functions called during a pytest session."""

    def __init__(self, paths):
        self.paths = {str(Path(p).resolve()): p for p in paths}
        self.called = defaultdict(set)

    def __call__(self, frame, event, arg):
        if event == "call" and frame.f_code.co_filename in self.paths and frame.f_code.co_name != "<module>":
            self.called[self.paths[frame.f_code.co_filename]].add(frame.f_code.co_qualname)


class MapPlugin:
    """pytest plugin for `map`: prints {module path: [called qualnames]} after the session."""

    def __init__(self):
        self.calls = _Calls(MODULES.values())

    def pytest_configure(self, config):
        sys.setprofile(self.calls)
        threading.setprofile(self.calls)

    def pytest_unconfigure(self, config):
        sys.setprofile(None)
        print("\nMUTCALLS " + json.dumps({k: sorted(v) for k, v in self.calls.called.items()}))


def _map_one(test):
    t0 = time.time()
    code = ("import sys, pytest; sys.path.insert(0, 'scripts'); import mutation; "
            f"sys.exit(pytest.main({['-q', '-p', 'no:cacheprovider', '-W', 'ignore', test]!r}, plugins=[mutation.MapPlugin()]))")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True,
                         env={**os.environ, **ENV})
    calls = [l.split("MUTCALLS ", 1)[1] for l in out.stdout.splitlines() if l.startswith("MUTCALLS ")]
    if out.returncode != 0 or not calls:
        raise RuntimeError(f"{test}: exit {out.returncode}\n{out.stdout[-2000:]}")
    return test, round(time.time() - t0, 1), json.loads(calls[-1])


def build_map(workers=6):
    """{seconds: {test file: s}, calls: {test file: {module path: [called units and functions nested in them]}}}.
    Class bodies (run at import) are not calls and are dropped."""
    tests = sorted(f"tests/{p.name}" for p in (ROOT / "tests").glob("test_*.py"))
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(_map_one, tests))
    names = {p: [u for _, _, u in units((ROOT / p).read_text(encoding="utf-8"))] for p in MODULES.values()}
    calls = {t: function_calls(c, names) for t, _, c in rows}
    return {"note": f"seconds with {workers} files running at once; calls = target-module functions each file calls",
            "seconds": {t: s for t, s, _ in rows}, "calls": {t: c for t, c in calls.items() if c}}


def function_calls(calls, names):
    """{module path: called names} keeping only units (`names[path]`) and functions nested in them."""
    kept = {p: [q for q in qs if any(calls_unit([q], u) for u in names.get(p, []))] for p, qs in calls.items()}
    return {p: qs for p, qs in kept.items() if qs}


# ---------------------------------------------------------------- selection

def units(source):
    """[(first line, last line, qualified name)] of top-level functions and class methods, decorators included."""
    out = []

    def span(node):
        return min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno

    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append((*span(node), node.name))
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append((*span(item), f"{node.name}.{item.name}"))
    return out


def unit_at(spans, line):
    """Qualified name of the function or method holding 1-based `line`, or None (module or class level)."""
    return next((name for lo, hi, name in spans if lo <= line <= hi), None)


def calls_unit(qualnames, unit):
    return any(q == unit or q.startswith(unit + ".<locals>.") for q in qualnames)


def select(test_map, path, unit, slow=SLOW):
    """Test files for a mutant in `unit` of `path` (None: every file calling into `path`), fastest first. Files
    over `slow` seconds in the map are left out (`SLOW`)."""
    files = [t for t, c in test_map["calls"].items() if path in c and test_map["seconds"][t] <= slow
             and (unit is None or calls_unit(c[path], unit))]
    return sorted(files, key=lambda t: (test_map["seconds"][t], t))


def runner(files):
    return " ".join([sys.executable, "scripts/mutation.py", "pytest", *files])


def command_for(test_map, path, unit):
    """mutmut's test command for one mutant: the unit's callers; module level: every caller of the module; a unit
    no selected test calls: only the import of the mutated module, the one thing such a test could detect."""
    if unit is None:
        return runner(select(test_map, path, None))
    files = select(test_map, path, unit)
    return runner(files) if files else " ".join([sys.executable, "scripts/mutation.py", "importcheck", path])


def import_module(path):
    """0 if the module at `path` imports, else 1."""
    name = path[:-3].replace("/", ".")
    sys.path.insert(0, str(ROOT))
    try:
        __import__(name)
    except Exception:
        return 1
    return 0


def owns(shard, line_number, index):
    """Whether shard "k/n" tests the mutant at (0-based line, index): a fixed hash of its position, mod n."""
    k, n = map(int, shard.split("/"))
    return zlib.crc32(f"{line_number}:{index}".encode()) % n == k


def mutmut_exit(rc):
    """pytest exit code -> what mutmut 2 reads (it counts only 1 as killed): 2 (collection or import error) -> 1."""
    return 1 if rc == 2 else rc


MUTMUT_CONFIG = '''"""Written by scripts/mutation.py run: per-mutant test selection (see that script's docstring)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
import mutation

MAP = json.loads(Path("mutation_test_map.json").read_text(encoding="utf-8"))
SHARD = os.environ.get("MUTATION_SHARD")
_SPANS = {}


def pre_mutation(context):
    if SHARD and not mutation.owns(SHARD, context.mutation_id.line_number, context.mutation_id.index):
        context.skip = True
        return
    path = Path(context.filename).as_posix()
    if path not in _SPANS:
        _SPANS[path] = mutation.units(Path(path).read_text(encoding="utf-8"))
    context.config.test_command = mutation.command_for(MAP, path, mutation.unit_at(_SPANS[path], context.current_line_index + 1))
'''


# ---------------------------------------------------------------- run

def copy_tree(dst, refresh=False):
    """The working tree's tracked and untracked-not-ignored files, `data/processed/`, and links to the raw data.
    `refresh` copies over an existing copy and keeps its `.mutmut-cache`: mutmut 2 then re-tests only the mutants
    not yet killed (a killed mutant stays killed when tests are added)."""
    if dst.exists() and not refresh:
        shutil.rmtree(dst)
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT, check=True,
                           capture_output=True).stdout.decode().split("\0")
    for f in filter(None, files):
        if (ROOT / f).is_file():
            (dst / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / f, dst / f)
    shutil.copytree(ROOT / "data" / "processed", dst / "data" / "processed", dirs_exist_ok=True)
    for d in ("raw", "external"):
        if (ROOT / "data" / d).exists() and not (dst / "data" / d).is_symlink():
            (dst / "data" / d).symlink_to(ROOT / "data" / d)


def copies(slug, n):
    return [WORK / slug] if n == 1 else [WORK / f"{slug}_s{k}" for k in range(n)]


def run(slugs, test_map, refresh=False, shards=None, survivors=False):
    """mutmut on each module, in parallel. `shards` {slug: n}: n copies `<slug>_s<k>`, each testing the mutants it
    `owns`; a new shard starts from the unsharded copy `<slug>` when one exists, cache included, so mutants that copy
    already tested keep their status. `survivors`: instead of a full `mutmut run`, re-test only each copy's surviving
    mutants, one `mutmut run <id>` at a time (a full run would also re-test timed-out mutants, for ten baselines
    each)."""
    procs = {}
    WORK.mkdir(parents=True, exist_ok=True)
    pilot = ROOT.parent / "flaky-calibration"          # the pilot fold the FlakeBench fold rebuild test reads
    if pilot.exists() and not (WORK / pilot.name).exists():
        (WORK / pilot.name).symlink_to(pilot)
    for slug in slugs:
        path, n = MODULES[slug], (shards or {}).get(slug, 1)
        for k, dst in enumerate(copies(slug, n)):
            if refresh and (dst / path).read_bytes() != (ROOT / path).read_bytes():
                raise RuntimeError(f"{dst / path} differs from the repository's; mutant ids would not match")
            if n > 1 and not refresh and (WORK / slug).exists():
                if (WORK / slug / path).read_bytes() != (ROOT / path).read_bytes():
                    raise RuntimeError(f"{WORK / slug / path} is mid-mutation; stop its mutmut first")
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(WORK / slug, dst, symlinks=True)
                shutil.copy2(ROOT / "scripts" / "mutation.py", dst / "scripts" / "mutation.py")  # not a test
            else:
                copy_tree(dst, refresh)
            (dst / "mutation_test_map.json").write_text(json.dumps(test_map), encoding="utf-8")
            (dst / "mutmut_config.py").write_text(MUTMUT_CONFIG, encoding="utf-8")
            cmd = [str(Path(sys.executable).parent / "mutmut"), "run", "--paths-to-mutate", path, "--tests-dir",
                   "tests/", "--runner", runner(select(test_map, path, None)), "--no-progress", "--simple-output"]
            env = {**os.environ, **ENV, **({"MUTATION_SHARD": f"{k}/{n}"} if n > 1 else {})}
            log = open(dst / "mutmut.out", "w", encoding="utf-8")
            p = None if survivors else subprocess.Popen(cmd, cwd=dst, stdout=log, stderr=subprocess.STDOUT, env=env)
            procs[dst.name] = (p, log, time.time(), cmd, env, path, f"{k}/{n}" if n > 1 else None)

    def finish(name):
        p, log, t0, cmd, env, path, shard = procs[name]
        if p is not None:
            p.wait()
        ids = owned(WORK / name, path, shard, stale_only=p is not None)
        for mid in ids:                                         # mutmut 2.5.1 can drop its last results on exit
            subprocess.run([*cmd[:2], str(mid), *cmd[2:]], cwd=WORK / name, stdout=log, stderr=subprocess.STDOUT,
                           env=env)
        log.close()
        info = {"exit": None if p is None else p.returncode, "seconds": round(time.time() - t0), "rerun_singly": ids,
                "still_stale": stale(WORK / name, path, shard)}
        (WORK / name / "mutation_run.json").write_text(json.dumps(info))
        return f"{name}: {info}"

    with ThreadPoolExecutor(len(procs) or 1) as ex:
        for line in ex.map(finish, list(procs)):
            print(line, flush=True)


def owned(copy, path, shard=None, stale_only=False):
    """Ids of the not-yet-detected mutants of `path` this copy owns; `stale_only`: only those the last run left
    untested or tested against older tests (mutmut 2.5.1 can lose the results of its last mutants when it exits).
    Detected mutants (killed, timed out) stay detected when tests are added."""
    con = sqlite3.connect(copy / ".mutmut-cache")
    current = con.execute("SELECT value FROM MiscData WHERE key = 'hash_of_tests'").fetchone()[0]
    rows = con.execute('SELECT m.id, l.line_number, m."index", m.status, m.tested_against_hash FROM Mutant m '
                       "JOIN Line l ON m.line = l.id JOIN SourceFile s ON l.sourcefile = s.id WHERE s.filename = ?",
                       (path,)).fetchall()
    con.close()
    return [mid for mid, n, i, s, tested in rows if s not in DETECTED and (shard is None or owns(shard, n, i))
            and (tested != current or not stale_only)]


def stale(copy, path, shard=None):
    return owned(copy, path, shard, stale_only=True)


# ---------------------------------------------------------------- report

def read_cache(db, path):
    """[{key, line, index, status, source_line}] for `path` from a mutmut 2 `.mutmut-cache` (line 1-based)."""
    con = sqlite3.connect(db)
    rows = con.execute('SELECT l.line_number, m."index", m.status, l.line FROM Mutant m JOIN Line l ON m.line = l.id '
                       "JOIN SourceFile s ON l.sourcefile = s.id WHERE s.filename = ? "
                       'ORDER BY l.line_number, m."index"', (path,)).fetchall()
    con.close()
    return [{"key": f"{path}:{n + 1}:{i}", "line": n + 1, "index": i, "status": s, "source_line": src}
            for n, i, s, src in rows]


def score(mutants):
    counts = {s: sum(m["status"] == s for m in mutants) for s in STATUSES}
    tested = sum(counts[s] for s in STATUSES if s not in ("skipped", "untested"))
    detected = sum(counts[s] for s in DETECTED)
    return {"mutants": len(mutants), **counts, "tested": tested, "detected": detected,
            "score": detected / tested if tested else None}


def outcome(m, final_status, path, unit):
    """What happened to a first-run survivor in `unit` (None: module level) of `path`."""
    if final_status in DETECTED:
        return {"outcome": "killed", "unit": unit, "tests": NEW_TESTS.get(path, {}).get(unit or "", [])}
    if m["key"] in EXPLAINED:
        kind, reason = EXPLAINED[m["key"]]
        return {"outcome": kind, "reason": reason}
    return {"outcome": "UNEXPLAINED"}


def diff_of(copy, mutant_id):
    out = subprocess.run([str(Path(sys.executable).parent / "mutmut"), "show", str(mutant_id)], cwd=copy,
                         capture_output=True, text=True)
    lines = [l for l in out.stdout.splitlines() if l.startswith(("-", "+")) and not l.startswith(("---", "+++"))]
    return "\n".join(lines)


def merge(per_copy):
    """One record per mutant key from several copies' caches: a tested status beats skipped, skipped beats untested
    (a shard marks the mutants it does not own as skipped)."""
    rank = {"untested": 0, "skipped": 1}
    best = {}
    for muts in per_copy:
        for m in muts:
            if m["key"] not in best or rank.get(best[m["key"]]["status"], 2) < rank.get(m["status"], 2):
                best[m["key"]] = m
    return sorted(best.values(), key=lambda m: (m["line"], m["index"]))


def collect(work=WORK):
    out = {}
    for slug, path in MODULES.items():
        per_copy = []
        shards = sorted(work.glob(f"{slug}_s*"))                # seeded from the base copy, so they hold its results
        for d in shards or [work / slug]:
            if not (d / ".mutmut-cache").exists():
                continue
            con = sqlite3.connect(d / ".mutmut-cache")
            ids = {(n + 1, i): mid for mid, n, i in con.execute(
                'SELECT m.id, l.line_number, m."index" FROM Mutant m JOIN Line l ON m.line = l.id')}
            con.close()
            per_copy.append([{**m, "_copy": d, "_id": ids[(m["line"], m["index"])]}
                             for m in read_cache(d / ".mutmut-cache", path)])
        if not per_copy:
            continue
        muts = merge(per_copy)
        for m in muts:
            copy, mid = m.pop("_copy"), m.pop("_id")
            if m["status"] not in DETECTED:
                m["diff"] = diff_of(copy, mid)
        out[slug] = {"path": path, "score": score(muts), "mutants": muts}
    return out


def md_lines(initial, final, slow_files=()):
    lines = ["# Mutation score of the analysis library (mutmut 2.5.1)", "",
             "A mutant is a small deliberate change to the code, such as `>=` turned into `>` or a constant changed. "
             "The tests kill it if at least one of them then fails. Score = mutants detected (killed, or timed out) "
             "over mutants tested. Each mutant ran only the test files that call the function it changes "
             "(`scripts/mutation.py`). The first run is the test suite before any test was added for it; the final run "
             "adds the tests written for the first run's survivors. The earlier hand-made mutation checks are "
             "kept as tests in `tests/mutants/` (35 mutants, all killed).", ""]
    if slow_files:
        lines += ["Left out of every selection (over a minute each, end-to-end runs on stand-in models): "
                  + ", ".join(f"`{Path(t).name}`" for t in slow_files) + ".", ""]
    lines += ["A survivor is *equivalent* when no input changes the result (beyond the case named), and *unimportant* "
              "when the result moves only below a tolerance the code already accepts, or not at all on the data the "
              "study uses.", "",
              "| Module | Mutants | First run: detected | Score | Final: detected | Score | Survivors left | Explained |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    left, totals = [], [0, 0, 0, 0, 0, 0, 0]
    for slug, path in MODULES.items():
        if slug not in initial:
            continue
        i, f = initial[slug]["score"], (final.get(slug) or initial[slug])["score"]
        status = {m["key"]: m["status"] for m in (final.get(slug) or initial[slug])["mutants"]}
        surv = [m for m in initial[slug]["mutants"] if m["status"] not in DETECTED]
        spans = units((ROOT / path).read_text(encoding="utf-8"))
        res = [(m, outcome(m, status.get(m["key"]), path, unit_at(spans, m["line"]))) for m in surv]
        left += [(path, m, o) for m, o in res]
        n_left = sum(o["outcome"] != "killed" for _, o in res)
        n_expl = sum(o["outcome"] in ("equivalent", "unimportant") for _, o in res)
        lines.append(f"| `{path}` | {i['mutants']:,} | {i['detected']:,} of {i['tested']:,} | {i['score']:.1%} | "
                     f"{f['detected']:,} of {f['tested']:,} | {f['score']:.1%} | {n_left} | {n_expl} |")
        for j, v in enumerate((i["mutants"], i["detected"], i["tested"], f["detected"], f["tested"], n_left, n_expl)):
            totals[j] += v
    m, di, ti, df, tf, n_left, n_expl = totals
    if ti and tf:
        lines.append(f"| **All five** | {m:,} | {di:,} of {ti:,} | {di / ti:.1%} | {df:,} of {tf:,} | {df / tf:.1%} | "
                     f"{n_left} | {n_expl} |")
    lines += ["", "## Survivors of the first run", ""]
    for path, m, o in left:
        tests = ", ".join(f"`{t}`" for t in o.get("tests", []))
        where = f"`{o.get('unit')}`" if o.get("unit") else "module level"
        what = {"killed": f"killed in the final run (tests added for {where}: {tests or 'none'})",
                "equivalent": f"equivalent: {o.get('reason')}", "unimportant": f"unimportant: {o.get('reason')}",
                "UNEXPLAINED": "**not yet explained**"}[o["outcome"]]
        lines += [f"- `{m['key']}` ({m['status']}): {what}", "", "  ```diff",
                  *[f"  {l}" for l in (m.get("diff") or "").splitlines()], "  ```", ""]
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["map", "run", "report", "pytest", "importcheck"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--initial", action="store_true", help="report: save this run as the first run")
    ap.add_argument("--refresh", action="store_true", help="run: update the copies in place, keep mutmut's cache")
    ap.add_argument("--shards", default="", help="run: e.g. metrics=6,posthoc=3 (copies per module, in parallel)")
    ap.add_argument("--survivors", action="store_true", help="run --refresh: re-test only the surviving mutants")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == "pytest":                                      # mutmut's test command, inside a copy
        # In this process, as `python -m pytest` would run, so mutmut's timeout kill stops the tests too (a child
        # process would outlive it and keep mutmut waiting on its output).
        import pytest
        sys.path[0] = os.getcwd()
        sys.exit(mutmut_exit(int(pytest.main([*PYTEST, *a.args]))))
    if a.cmd == "importcheck":                                 # the same, for a unit no selected test calls
        sys.exit(import_module(a.args[0]))
    if a.cmd == "map":
        (OUT / "test_map.json").write_text(json.dumps(build_map(), indent=1) + "\n", encoding="utf-8")
    elif a.cmd == "run":
        shards = {k: int(v) for k, v in (s.split("=") for s in a.shards.split(",") if s)}
        run(a.args or list(MODULES), json.loads((OUT / "test_map.json").read_text(encoding="utf-8")), a.refresh, shards,
            a.survivors)
    else:
        data = collect()
        name = "mutation_initial.json" if a.initial else "mutation.json"
        (OUT / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        initial = json.loads((OUT / "mutation_initial.json").read_text(encoding="utf-8"))
        test_map = json.loads((OUT / "test_map.json").read_text(encoding="utf-8"))
        slow = sorted((t for t, s in test_map["seconds"].items() if s > SLOW), key=lambda t: -test_map["seconds"][t])
        (OUT / "mutation.md").write_text("\n".join(md_lines(initial, {} if a.initial else data, slow)) + "\n",
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
