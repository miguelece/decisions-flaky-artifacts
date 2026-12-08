"""The context experiment: resolve each test's callees and setup, then build the model inputs with context.

  resolve reproflake   Every kept ReproFlake test (frozen folds) at its flaky commit, in the ReproFlake clones
                       (`data/external/reproflake/`, blobless depth-1 fetches; the one ZIP-read test from its ZIP).
                       `src/data/callees.py` resolves the test method's calls one level deep and collects its
                       setup. The test class is the one the test is named after; an inherited test method is
                       read from the class that declares it (as `reproflake_tests` does). The method is the declaration
                       the test-only input shows (`pick_method`: same code, same tokens, or its tokens located
                       in the file). Files are read with lazy fetching off;
                       each pass fetches the blobs it was missing in one `git fetch --stdin`, until a pass needs
                       no new file. -> data/processed/reproflake/context.jsonl (code, git-ignored) and
                       results/context/resolution_reproflake.{json,md} (statistics per category, no code)

  inputs reproflake    Per kept test, its test-only model input and its model input with context
                       (`model_input(..., context=context_pieces(...))`: setup, inherited setup, field initializers
                       and initializer blocks, then callees in call order), before any token budget.
                       -> data/processed/reproflake/context_inputs.jsonl (text, git-ignored). Kev's budget and the
                       token lengths: `scripts/context_kev_inputs.py` (kev venv).

  resolve idoft        Every kept IDoFT row in the depth-1 fetches of `scripts/context_idoft.py`
                       (`data/external/idoft/`; its `map` outputs give the repository, module and commit): a fixed
                       twin whose fix commit was recovered at that commit, every other row at its detection commit,
                       a row whose repository is gone with no context (`idoft_tests`). Each fetched commit first
                       gets a ref (`pin`). -> data/processed/idoft/context.jsonl, results/context/resolution_idoft.*
  inputs idoft         As for ReproFlake -> data/processed/idoft/context_inputs.jsonl
  both-label idoft     How many of the both-label pairs differ once context is added -> both_label_idoft.json

    python scripts/context.py resolve reproflake
    python scripts/context.py inputs reproflake
    python scripts/context.py resolve idoft          # after scripts/context_idoft.py map and fetch
    python scripts/context.py inputs idoft
    python scripts/context.py both-label idoft
"""
import argparse
import csv
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.callees import CAP, MAX_SUPER, Method, Resolver, calls_in, declared_types, enclosing_type, parse_class
from src.data.datasets import load_idoft, read_jsonl
from src.data.inputs import model_input
from src.data.java import tokenize

_spec = importlib.util.spec_from_file_location("reproflake_tests", ROOT / "scripts" / "reproflake_tests.py")
reproflake_tests = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reproflake_tests)
_spec = importlib.util.spec_from_file_location("context_idoft", ROOT / "scripts" / "context_idoft.py")
context_idoft = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(context_idoft)

OUT = ROOT / "results" / "context"
CATEGORIES = {"reproflake": ["ID", "OD", "NIO", "TD"], "idoft": ["flaky", "non-flaky"]}
CONTEXT = {"reproflake": ROOT / "data/processed/reproflake/context.jsonl",
           "idoft": ROOT / "data/processed/idoft/context.jsonl"}
INPUTS = {"reproflake": ROOT / "data/processed/reproflake/context_inputs.jsonl",          # text; git-ignored
          "idoft": ROOT / "data/processed/idoft/context_inputs.jsonl"}
MAX_PASSES = 2 + MAX_SUPER + 2          # test file, referenced classes, their superclass chains, margin
NO_LAZY = {**os.environ, "GIT_NO_LAZY_FETCH": "1"}


class GitTree:
    """The files of one commit of a blobless clone, read with lazy fetching off. `load(paths)` reads them into a
    cache, fetching the missing blobs first in one `git fetch --stdin`; `read(path)` answers from the cache and
    notes a path it does not hold (the caller loads it and resolves again)."""

    def __init__(self, d, commit):
        self.d, self.commit = d, commit
        self.oid = {}
        listing = subprocess.run(["git", "-C", str(d), "ls-tree", "-r", commit], capture_output=True, text=True,
                                 env=NO_LAZY, timeout=900, check=True)       # a missing tree is an error, not a fetch
        for line in listing.stdout.splitlines():
            meta, path = line.split("\t", 1)
            _, kind, oid = meta.split()
            if kind == "blob":
                self.oid[path] = oid
        self.paths = list(self.oid)
        self.text, self.missing, self.used, self.unreadable, self.fetched = {}, set(), set(), set(), 0

    def read(self, path):
        self.used.add(path)
        if path not in self.text:
            self.missing.add(path)
            return ""
        return self.text[path]

    def load(self, paths):
        need = sorted({p for p in paths if p not in self.text and p in self.oid})
        if not need:
            return
        got = self._cat(need)
        absent = [p for p in need if p not in got]
        if absent:
            self._fetch(sorted({self.oid[p] for p in absent}))
            self.fetched += len(absent)
            got.update(self._cat(absent))
        self.text.update(got)
        for p in need:
            if p not in self.text:                      # still unreadable: an empty file, flagged
                self.text[p] = ""
                self.unreadable.add(p)

    def _cat(self, paths):
        """{path: text} of the blobs present locally (no fetch)."""
        by_oid = {}
        for p in paths:
            by_oid.setdefault(self.oid[p], []).append(p)
        oids = list(by_oid)
        r = subprocess.run(["git", "-C", str(self.d), "cat-file", "--batch"], input="".join(o + "\n" for o in oids).encode(),
                           capture_output=True, env=NO_LAZY, timeout=900)
        out, buf, i = {}, r.stdout, 0
        for oid in oids:
            nl = buf.index(b"\n", i)
            head = buf[i:nl].decode().split()
            i = nl + 1
            if len(head) < 3 or head[1] == "missing":
                continue
            size = int(head[2])
            text = buf[i:i + size].decode("utf-8", errors="replace")
            i += size + 1
            for p in by_oid[oid]:
                out[p] = text
        return out

    def _fetch(self, oids, tries=4):
        if not oids:
            return
        cmd = ["git", "-C", str(self.d), "-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags",
               "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none", "--stdin"]
        for attempt in range(tries):
            r = subprocess.run(cmd, input="".join(o + "\n" for o in oids), capture_output=True, text=True, timeout=1800)
            if r.returncode == 0 or attempt == tries - 1 or not any(m in r.stderr for m in reproflake_tests.NETWORK_ERRORS):
                break
            time.sleep(30 * 2 ** attempt)


class ZipTree:
    """A ReproFlake ZIP's Flaky/ copy, for the test whose recorded commit is in no repository."""

    def __init__(self, zip_name):
        self.paths, self._read = reproflake_tests.zip_tree(zip_name)
        self.text, self.missing, self.used, self.fetched = {}, set(), set(), 0

    def read(self, path):
        self.used.add(path)
        if path not in self.text:
            self.text[path] = self._read(path) if path in self.paths else ""
        return self.text[path]

    def load(self, paths):
        pass


def file_index(paths):
    """{file name: [paths]} for `class_files`."""
    index = {}
    for p in paths:
        index.setdefault(p.rsplit("/", 1)[-1], []).append(p)
    return index


def class_files(index, module, class_fq):
    """`reproflake_tests.class_files` (inside `module` first; outside it only when the module has none) on a file-name
    index of the tree instead of the whole path list."""
    rel = class_fq.replace(".", "/") + ".java"
    hits = [p for p in index.get(rel.rsplit("/", 1)[-1], ()) if p == rel or p.endswith("/" + rel)]
    if module not in ("", "."):
        inside = [p for p in hits if p.startswith(module.rstrip("/") + "/")]
        hits = inside or hits
    return sorted(hits)


def resolve_test(tree, t):
    """{status, method_match, calls, callees, setup, ...} for record `t` (a ReproFlake test) in `tree`."""
    if not hasattr(tree, "index"):
        tree.index = file_index(tree.paths)
    memo = {}

    def files(fq):
        if fq not in memo:
            memo[fq] = class_files(tree.index, t["module"], fq)
        return memo[fq]

    r = Resolver(files, tree.read)
    class_fq = t["test_name"].split("#", 1)[0]
    test_cls = r.load(class_fq)
    if test_cls is None:
        return {"status": "test class not parsed"}
    owner = test_cls
    if t.get("path") is None:                           # IDoFT: no declaring file; an inherited test method is
        owner = next((c for c in r.chain(test_cls)[0]   # read from the nearest repository type declaring it
                      if any(m.name == t["method_name"] for m in c.methods)), test_cls)
    elif t["class_name"] != test_cls.name:              # inherited: declared in a superclass (as `reproflake_tests`)
        owner = parse_class(tree.read(t["path"]), t["class_name"], t["path"])
        if owner is None:
            return {"status": "declaring class not parsed"}
    method, match = pick_method(owner, t)
    if method is None:
        return {"status": "method not found"}
    if match == "name":                                 # the commit's method differs from the shown code
        placed = place_shown_code(tree, files, class_fq, test_cls, owner, method, t)
        if placed is not None:
            r, test_cls, owner, method, match = placed
    if match == "located in file":                      # in a nested class: resolve it as that class's method
        inner = enclosing_type(owner.toks, method.body[0])
        nested = parse_class(tree.read(owner.path), inner, owner.path) if inner and inner != owner.name else None
        if nested is not None:
            nested.toks = owner.toks
            test_cls = owner = nested
    return {"status": "resolved", "method_match": match, **r.resolve(test_cls, method, owner)}


def place_shown_code(tree, files, class_fq, test_cls, owner, method, t):
    """The context must belong to the method the input shows. When the commit's method of that name has
    other code (IDoFT: a row can carry the method as it is at another commit), the shown code takes the method's
    place in its file, and the calls are resolved there: (resolver, test class, owner, method, "shown code
    placed"), or None when the placed file does not parse to it."""
    src = tree.read(owner.path)
    at = src.find(method.code) if method.code else -1
    if at < 0:
        return None
    patched = src[:at] + t["raw_code"].strip("\n") + src[at + len(method.code):]
    r = Resolver(files, lambda p: patched if p == owner.path else tree.read(p))
    cls = r.load(class_fq)
    if cls is None:
        return None
    own = cls if owner.path == cls.path and owner.name == cls.name else parse_class(patched, owner.name, owner.path)
    placed, rule = pick_method(own, t) if own is not None else (None, None)
    if rule not in ("code", "tokens"):
        return None
    return r, cls, own, placed, "shown code placed"


def pick_method(owner, t):
    """The declaration of the extracted test in `owner`'s file, and how it was found: same code; same tokens; the
    extracted tokens located in the file (`reproflake_tests` sometimes took a nested class's method of the same name, and
    the context must belong to the method the test-only input shows); else the class's method of that name, in
    whose place `resolve_test` then puts the shown code (`place_shown_code`)."""
    cands = [m for m in owner.methods if m.name == t["method_name"]]
    for rule, same in (("code", lambda m: m.code == t["raw_code"]),
                       ("tokens", lambda m: tokenize(m.code) == tokenize(t["raw_code"]))):
        hit = next((m for m in cands if same(m)), None)
        if hit is not None:
            return hit, rule
    located = locate(owner, t["method_name"], tokenize(t["raw_code"]))
    if located is not None:
        return located, "located in file"
    tests = [m for m in cands if "Test" in m.annotations or "ParameterizedTest" in m.annotations]
    return ((tests or cands)[0], "name") if cands else (None, None)      # as `reproflake_tests`: annotated first


def locate(owner, name, toks):
    """A Method for the declaration whose tokens `toks` occur in `owner`'s file (a nested class's included)."""
    ft, n = owner.toks, len(toks)
    for i in range(len(ft) - n + 1):
        if ft[i] == toks[0] and ft[i:i + n] == toks:
            p = next((j for j in range(i, i + n - 1) if ft[j] == name and ft[j + 1] == "("), None)
            if p is None:
                return None
            params = ft[p + 2:_close_paren(ft, p + 1) - 1]
            body = next((j for j in range(_close_paren(ft, p + 1), i + n) if ft[j] == "{"), None)
            if body is None:
                return None
            return Method(name=name, arity=len(params) and params.count(",") + 1, varargs="..." in params,
                          annotations=[], cls=owner.fq, path=owner.path, code="", params=declared_types(params + [")"]),
                          body=(body, i + n))
    return None


def _close_paren(toks, i):
    depth = 0
    while i < len(toks):
        depth += toks[i] == "("
        depth -= toks[i] == ")"
        i += 1
        if depth == 0:
            return i
    return i


def resolve_group(tree, tests):
    """Resolve every test of one tree, loading the files each pass asks for, until a pass asks for none. A test
    whose last pass still needed files, or read a file that could not be fetched, says so in `status`."""
    for passes in range(1, MAX_PASSES + 1):
        tree.missing, tree.used = set(), set()
        out = {t["test_id"]: resolve_test(tree, t) for t in tests}
        new = tree.missing - set(tree.text)
        if not new:
            break
        if passes < MAX_PASSES:
            tree.load(new)
    unreadable = getattr(tree, "unreadable", set())
    for res in out.values():
        if res.get("status") == "resolved" and new:
            res["status"] = "resolved, pass cap reached"
        elif res.get("status") == "resolved" and unreadable & tree.used:
            res["status"] = "resolved, some files unreadable"
    return out, passes


def summarize(rows, categories):
    """Per category (and "all"): tests, calls by kind, resolved shares, multi-match calls, cap hits, setup."""
    out = {}
    for cat in [*categories, "all"]:
        rs = [r for r in rows if cat == "all" or r["category"] == cat]
        ok = [r for r in rs if r["status"].startswith("resolved")]
        calls = [c for r in ok for c in r["calls"]]
        k = Counter(c["kind"] for c in calls)
        non_library = k["resolved"] + k["unresolved"]
        resolved = [c for c in calls if c["kind"] == "resolved"]
        out[cat] = {
            "tests": len(rs), "tests_resolved": len(ok), "calls": len(calls), "resolved": k["resolved"],
            "library": k["library"], "unresolved": k["unresolved"],
            "abstract": sum(c["kind"] == "unresolved" and c["rule"].startswith("abstract") for c in calls),
            "resolved_share_of_non_library": k["resolved"] / non_library if non_library else None,
            "resolved_share_of_all": k["resolved"] / len(calls) if calls else None,
            "multi_match": sum(c["n_matches"] > 1 for c in resolved),
            "multi_match_share_of_resolved": sum(c["n_matches"] > 1 for c in resolved) / len(resolved) if resolved else None,
            "cap_hits": sum(c["cap_hit"] for c in calls),
            "tests_with_a_callee": sum(bool(r["callees"]) for r in ok),
            "callees_per_test_mean": mean(len(r["callees"]) for r in ok) if ok else None,
            "callees_per_test_median": median(len(r["callees"]) for r in ok) if ok else None,
            "tests_with_setup": sum(bool(r["setup"]) for r in ok), "setup_methods": sum(len(r["setup"]) for r in ok),
            "tests_with_field_inits": sum(bool(r["field_inits"]) for r in ok),
            "field_inits": sum(len(r["field_inits"]) for r in ok), "init_blocks": sum(len(r["init_blocks"]) for r in ok),
            "tests_with_setup_inherited": sum(r["setup_in_superclasses"] > 0 for r in ok),
            "tests_with_setup_in_superclasses_only": sum(r["setup_in_superclasses"] > 0 and not r["setup"] for r in ok),
            "by_rule": dict(sorted(Counter(f"{c['kind']}: {c['rule']}" for c in calls).items())),
            "status": dict(Counter(r["status"] for r in rs)),
        }
    return out


def _pct(x):
    return "" if x is None else f"{x:.1%}"


def md_lines(dataset, stats, info):
    cats = [c for c in stats if c != "all"] + ["all"]
    lines = [f"# Callee resolution, {dataset}", "",
             "Calls in each test method, resolved one level deep (`src/data/callees.py`; rules in its docstring). "
             f"A call matches on name and arity; up to {CAP} matches are kept and a call with more "
             "is a cap hit. Library calls (the JDK, test frameworks, other dependencies) are skipped. The resolved "
             "share is over the calls that are not library calls; \"of them abstract\" counts the unresolved calls "
             "whose receiver type declares the method without a body (an interface), so there is no code to add.", "",
             "| Category | Tests | Calls | Resolved | Library | Unresolved | of them abstract | Resolved share | Multi-match "
             "(of resolved) | Cap hits | Tests with a callee | Callees per test, mean (median) | Tests with setup | Tests "
             "with field initializers |", "|---|" + "---:|" * 13]
    for c in cats:
        s = stats[c]
        mm = f"{s['multi_match']} ({_pct(s['multi_match_share_of_resolved'])})"
        cpt = "" if s["callees_per_test_mean"] is None else f"{s['callees_per_test_mean']:.1f} ({s['callees_per_test_median']:g})"
        lines.append(f"| {c} | {s['tests']} | {s['calls']} | {s['resolved']} | {s['library']} | {s['unresolved']} | "
                     f"{s['abstract']} | {_pct(s['resolved_share_of_non_library'])} | {mm} | {s['cap_hits']} | "
                     f"{s['tests_with_a_callee']} | {cpt} | {s['tests_with_setup']} | {s['tests_with_field_inits']} |")
    a = stats["all"]
    lines += ["", f"Tests not resolved, or resolved with a flag: {sum(n for k, n in a['status'].items() if k != 'resolved')} "
                  f"({', '.join(f'{k}: {n}' for k, n in a['status'].items() if k != 'resolved') or 'none'}). "
                  f"Tests with setup inherited from a superclass (included after the class's own; project decision, 2026-10-27): "
                  f"{a['tests_with_setup_inherited']} ({a['tests_with_setup_in_superclasses_only']} with no setup of their own). "
                  f"Initializer blocks: {a['init_blocks']}.", "", "Calls by rule (all categories):", ""]
    lines += [f"- {rule}: {n}" for rule, n in a["by_rule"].items()]
    lines += ["", f"Files: {info['trees']} commit trees, {info['files_read']} files read, {info['blobs_fetched']} "
                  f"blobs fetched; clones {info['clones_mb_before']:.0f} MB before, {info['clones_mb_after']:.0f} MB "
                  f"after. Test method found by " + ", ".join(f"{k} {n}" for k, n in sorted(info["method_match"].items()))
              + " (`pick_method`)."]
    return lines


def _du_mb(path):
    r = subprocess.run(["du", "-sk", str(path)], capture_output=True, text=True)
    return int(r.stdout.split()[0]) / 1024 if r.returncode == 0 and r.stdout else float("nan")


def resolve_groups(groups, open_tree):
    """{test_id: result}, files read and blobs fetched, for {(repo, commit): tests}, each group in its tree."""
    results, files_read, fetched = {}, 0, 0
    for n, ((repo, commit), ts) in enumerate(sorted(groups.items()), 1):
        try:
            tree = open_tree(repo, commit)
            out, passes = resolve_group(tree, ts)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            out, passes = {t["test_id"]: {"status": f"git error: {type(e).__name__}"} for t in ts}, 0
            tree = None
        results.update(out)
        files_read += len(tree.text) if tree else 0
        fetched += tree.fetched if tree else 0
        print(f"[{n}/{len(groups)}] {repo}@{commit[:7]}: {len(ts)} tests, {passes} passes, "
              f"{len(tree.text) if tree else 0} files, {tree.fetched if tree else 0} fetched", flush=True)
    return results, files_read, fetched


def write_resolution(dataset, label, rows, info, keys=("test_id", "category", "status", "method_match"), extra=()):
    """CONTEXT[dataset] (code, git-ignored) and results/context/resolution_<dataset>.{json,md} (no code)."""
    CONTEXT[dataset].parent.mkdir(parents=True, exist_ok=True)
    with open(CONTEXT[dataset], "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    stats = summarize(rows, CATEGORIES[dataset])
    info["method_match"] = dict(Counter(r.get("method_match") for r in rows if r["status"].startswith("resolved")))
    OUT.mkdir(parents=True, exist_ok=True)
    per_test = [{k: r.get(k) for k in keys} |
                {"calls": [{k: c[k] for k in ("name", "arity", "receiver", "kind", "rule", "n_matches", "cap_hit")}
                           for c in r.get("calls", [])],
                 "n_callees": len(r.get("callees", [])), "n_setup": len(r.get("setup", [])),
                 "n_field_inits": len(r.get("field_inits", []))} for r in rows]
    (OUT / f"resolution_{dataset}.json").write_text(json.dumps({"stats": stats, "info": info, "tests": per_test},
                                                               indent=1) + "\n", encoding="utf-8")
    lines = md_lines(label, stats, info) + list(extra)
    (OUT / f"resolution_{dataset}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def resolve_reproflake():
    folds = json.loads((ROOT / "data/processed/folds/reproflake.json").read_text(encoding="utf-8"))
    tests = [t for t in read_jsonl(reproflake_tests.TESTS) if t["test_id"] in folds["fold_of"]]
    zips = {r["test_id"]: r["zip"] for r in csv.DictReader(open(reproflake_tests.OUT / "manifest.csv", encoding="utf-8"))
            if r["sha_from"] == "ZIP Flaky/"}
    groups = {}
    for t in tests:
        key = ("zip", zips[t["test_id"]]) if t["test_id"] in zips else (t["repo"], t["commit"])
        groups.setdefault(key, []).append(t)
    before = _du_mb(reproflake_tests.CLONES)
    results, files_read, fetched = resolve_groups(groups, lambda repo, commit: ZipTree(commit) if repo == "zip" else
                                                  GitTree(reproflake_tests.CLONES / repo.replace("/", "__"), commit))
    rows = [{"test_id": t["test_id"], "category": t["category"], **results[t["test_id"]]} for t in tests]
    write_resolution("reproflake", "ReproFlake", rows, {"trees": len(groups), "files_read": files_read,
                                                        "blobs_fetched": fetched, "clones_mb_before": before,
                                                        "clones_mb_after": _du_mb(reproflake_tests.CLONES)})


def idoft_tests(rows, twins, recs, plan):
    """Kept IDoFT rows (`context_idoft.py map`'s rows and twins; `load_idoft` records) as resolver records, each with
    its commit: a fixed twin whose fix commit was recovered at that commit, so that a fix outside the
    test method can show up in its context; every other row at its detection commit; a row whose repository is
    gone at none. The class is the fully qualified name's; there is no declaring path, so an inherited test
    method is looked up in the supertypes (`resolve_test`)."""
    name = {r.lower(): r for r in plan}                         # fetch_plan's spelling of each repository
    fix = {t["fixed_test_id"]: t for t in twins if context_idoft._true(t["recovered"])}
    out = []
    for row in rows:
        if not context_idoft._true(row["kept_in_folds"]):
            continue
        r = recs[row["test_id"]]
        if row["test_id"] in fix:
            repo, commit, kind = fix[row["test_id"]]["fix_repo"], fix[row["test_id"]]["fix_commit"], "fix"
        elif row["repo_status"] == "ok":
            repo, commit, kind = row["repo_github"], row["version"], "detection"
        else:
            repo, commit, kind = None, None, "none"
        out.append({"test_id": row["test_id"], "category": "flaky" if r["label_binary"] else "non-flaky",
                    "commit_kind": kind, "repo": name[repo.lower()] if repo else None, "commit": commit,
                    "module": row["module_path"], "test_name": f"{row['fq_name'].rsplit('.', 1)[0]}#{r['method_name']}",
                    "class_name": r["class_name"], "path": None, "method_name": r["method_name"],
                    "raw_code": r["raw_code"]})
    return out


def pin(d, commits):
    """A ref `refs/context/<sha>` on each fetched commit of clone `d`. The depth-1 fetches leave no ref on them, so a
    `git gc` (automatic after the blob fetches) could drop them, and a later read would fetch history."""
    subprocess.run(["git", "-C", str(d), "update-ref", "--stdin"],
                   input="".join(f"update refs/context/{c} {c}\n" for c in commits), capture_output=True, text=True,
                   env=NO_LAZY, timeout=300, check=True)


def resolve_idoft():
    rows = list(csv.DictReader(open(OUT / "idoft_rows.csv", encoding="utf-8")))
    twins = list(csv.DictReader(open(OUT / "idoft_twins.csv", encoding="utf-8")))
    plan = context_idoft.fetch_plan(rows, twins)
    tests = idoft_tests(rows, twins, {r["test_id"]: r for r in load_idoft()}, plan)
    groups = {}
    for t in tests:
        if t["repo"]:
            groups.setdefault((t["repo"], t["commit"]), []).append(t)
    for repo, commits in plan.items():
        pin(context_idoft.repo_dir(repo), commits)
    before = _du_mb(context_idoft.CLONES)
    results, files_read, fetched = resolve_groups(groups, lambda repo, commit: GitTree(context_idoft.repo_dir(repo), commit))
    rows = [{"test_id": t["test_id"], "category": t["category"], "commit_kind": t["commit_kind"],
             **results.get(t["test_id"], {"status": "repository gone"})} for t in tests]
    by_kind = {k: {"tests": sum(r["commit_kind"] == k for r in rows),
                   "status": dict(Counter(r["status"] for r in rows if r["commit_kind"] == k))}
               for k in ("detection", "fix", "none")}
    info = {"trees": len(groups), "files_read": files_read, "blobs_fetched": fetched, "clones_mb_before": before,
            "clones_mb_after": _du_mb(context_idoft.CLONES), "by_commit": by_kind}
    extra = ["", "Commits (`idoft_tests`): " + "; ".join(
        f"{k} {v['tests']} ({', '.join(f'{s}: {n}' for s, n in v['status'].items())})"
        for k, v in by_kind.items() if v["tests"]) + "."]
    write_resolution("idoft", "IDoFT", rows, info, ("test_id", "category", "commit_kind", "status", "method_match"),
                     extra)


def context_pieces(res):
    """The context of one resolved test, in input order (project decision, 2026-10-27): the class's setup methods,
    its supertypes' setup methods, its field initializers and initializer blocks, then the callees in call order.
    A piece already present (a setup method the test also calls) is kept once, at its first place."""
    out = []
    for piece in (res.get("setup", []) + res.get("setup_inherited", []) + res.get("field_inits", [])
                  + res.get("init_blocks", []) + res.get("callees", [])):
        if piece not in out:
            out.append(piece)
    return out


def inputs(dataset):
    """Per kept test: its test-only model input and its model input with context (`model_input(..., context=)`),
    before any token budget (the budget is Kev's, applied in `scripts/context_kev_inputs.py`). -> INPUTS[dataset]"""
    recs = {r["test_id"]: r for r in (read_jsonl(reproflake_tests.TESTS) if dataset == "reproflake" else load_idoft())}
    out = INPUTS[dataset]
    with open(CONTEXT[dataset], encoding="utf-8") as f, open(out, "w", encoding="utf-8", newline="\n") as g:
        for line in f:
            res = json.loads(line)
            r = recs[res["test_id"]]
            pieces = context_pieces(res) if res["status"].startswith("resolved") else []
            g.write(json.dumps({"test_id": r["test_id"], "category": res["category"], "n_pieces": len(pieces),
                                "test_text": str(model_input(r)), "context_text": str(model_input(r, context=pieces))},
                               ensure_ascii=False) + "\n")
    print(f"wrote {out}")


PARTS = ("setup", "setup_inherited", "field_inits", "init_blocks", "callees")


def both_label_pairs(ins):
    """Sorted id groups of `ins` ({test_id: inputs row}) whose non-empty test-only inputs are equal and whose labels
    differ."""
    groups = {}
    for t, r in ins.items():
        if r["test_text"]:
            groups.setdefault(r["test_text"], []).append(t)
    return sorted(sorted(g) for g in groups.values() if len({ins[t]["category"] for t in g}) > 1)


def both_label():
    """Of IDoFT's both-label pairs (kept rows), how many differ once context is added (pairs whose fix may lie
    outside the test method). Per pair: the members' commits and which context parts differ, each
    part compared as model input (`model_input(record, context=part)`). -> results/context/both_label_idoft.json"""
    ins = {r["test_id"]: r for r in read_jsonl(INPUTS["idoft"])}
    ctx = {r["test_id"]: r for r in read_jsonl(CONTEXT["idoft"])}
    recs = {r["test_id"]: r for r in load_idoft()}
    pairs = []
    for g in both_label_pairs(ins):
        text = lambda t, part: str(model_input(recs[t], context=ctx[t].get(part, [])))
        pairs.append({"tests": g, "labels": [ins[t]["category"] for t in g],
                      "commits": [ctx[t]["commit_kind"] for t in g], "status": [ctx[t]["status"] for t in g],
                      "method_match": [ctx[t].get("method_match") for t in g],      # "shown code placed": the
                      # commit's own method differs from the shown code (`place_shown_code`)
                      "pieces": [ins[t]["n_pieces"] for t in g],
                      "differ": len({ins[t]["context_text"] for t in g}) > 1,
                      "parts_differ": [p for p in PARTS if len({text(t, p) for t in g}) > 1]})
    out = {"pairs": len(pairs), "pairs_of_two": sum(len(p["tests"]) == 2 for p in pairs),
           "differ": sum(p["differ"] for p in pairs),
           "differ_with_twin_at_fix_commit": sum(p["differ"] and "fix" in p["commits"] for p in pairs),
           "twin_at_fix_commit": sum("fix" in p["commits"] for p in pairs),
           "parts_differ": {q: sum(q in p["parts_differ"] for p in pairs) for q in PARTS}, "rows": pairs}
    (OUT / "both_label_idoft.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["resolve", "inputs", "both-label"])
    ap.add_argument("dataset", choices=["reproflake", "idoft"])
    a = ap.parse_args()
    {("resolve", "reproflake"): resolve_reproflake, ("inputs", "reproflake"): lambda: inputs("reproflake"),
     ("resolve", "idoft"): resolve_idoft, ("inputs", "idoft"): lambda: inputs("idoft"),
     ("both-label", "idoft"): both_label}[(a.cmd, a.dataset)]()


if __name__ == "__main__":
    main()
