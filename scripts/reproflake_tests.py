"""ReproFlake's labels and each test method's code. Changes nothing in data/raw.

ReproFlake ships project source in 300 ZIPs (45 GB on Zenodo), not test snippets. Each test file is fetched
from GitHub at the recorded flaky commit instead (the default) and the method is cut out with one
extractor for every test: `src/data/java.py::method_spans` on `tokenize`, text from the start of the
declaration's first line (annotations included) to its closing brace, inner comments kept (`model_input`
drops them), nothing from the enclosing class. The developer fix (`Fixed.patch`, `FixedCodeChange.patch`)
is never read.

  manifest  Join `test_config.csv` (category, module, `Class#method`) with the iDoFT and Jira info files
            (repository, flaky commit SHA, source). `britle` counts as OD (the iDoFT info file types it OD;
            2026-10-20); the 9 unclassified tests are excluded. A missing SHA is resolved from the
            short SHA in the ZIP name through the GitHub API. -> results/reproflake/tests/manifest.csv
  extract   Per (repository, commit): `git fetch --depth 1 --filter=blob:none`, then only the blobs needed.
            The class file is `<module>/.../<package path>/<Class>.java`; a method the class does not declare
            is looked up in the classes it extends, one level at a time. Parameterized names
            (`method[ARRAY]`) are looked up without the brackets. -> data/processed/reproflake/tests.jsonl
            (code; git-ignored) and results/reproflake/tests/extract.csv (per test, no code)
  report    Counts per category: in the CSV, class file found, extracted, `model_input` ok; failures by
            reason. -> results/reproflake/tests/summary.{json,md}
  zipcheck  For each ZIP downloaded to data/raw/reproflake/zips/, the GitHub extraction of its tests against
            the same extractor on the ZIP's Flaky/ copy. -> results/reproflake/tests/zipcheck.json

The info files' slips (`REPO_FIX`, `REPO_FIX_BY_ZIP`, `SHA_FIX`, `FROM_ZIP`) are corrected in the manifest;
the one test whose recorded commit is in no repository is read from its ZIP.

    python scripts/reproflake_tests.py manifest | extract | report | zipcheck
"""
import csv
import json
import re
import subprocess
import sys
import time
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.inputs import model_input
from src.data.java import method_spans, token_offsets, tokenize

META = ROOT / "data/raw/reproflake/meta"
CLONES = ROOT / "data/external/reproflake"
TESTS = ROOT / "data/processed/reproflake/tests.jsonl"
OUT = ROOT / "results/reproflake/tests"
ZIPS = ROOT / "data/raw/reproflake/zips"
CATEGORY = {"id": "ID", "od": "OD", "britle": "OD", "nio": "NIO", "td": "TD"}
# Slips in ReproFlake's info files, each checked against GitHub (listed in `results/reproflake/tests/manifest.csv`). data/raw is
# unchanged; the manifest records which correction each row got.
REPO_FIX = {"apache/apache/curator": "apache/curator", "apache/apache/apex-core": "apache/apex-core",
            "apache/apache/storm": "apache/storm"}                      # owner written twice
REPO_FIX_BY_ZIP = {"COLLECTIONS-850": "apache/commons-collections"}     # info file says `apache/commons`
# The second test of a ZIP whose SHA is the first one's plus one (spreadsheet fill); not on GitHub. The ZIP
# name's short SHA resolves to the first.
SHA_FIX = {"marineapi0a1f309": "0a1f3085a69b4b0d6b7c827f679a1a59b70277d0",
           "dubbodubborpcdubborpcdubbo628ad771": "628ad777b963fb450873a5fd38eebf99002bbc68"}
# Recorded commit absent from the repository (it is APEXCORE-617's SHA; the ZIP's flaky_info.txt repeats it):
# read the ZIP's Flaky/ copy instead.
FROM_ZIP = {"CURATOR-671"}
CATEGORIES = ("ID", "OD", "NIO", "TD")
MAX_SUPER = 3                                       # levels of `extends` followed for an inherited test


def _read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def _write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- manifest

def split_test(name):
    """`pkg.Class#method[params]` -> (`pkg.Class`, `method`, `[params]`)."""
    cls, method = name.split("#", 1)
    m = re.match(r"([\w$]+)(.*)$", method)
    return cls, m.group(1), m.group(2)


def repo_of(url):
    """`https://github.com/Owner/Name(.git)` -> `Owner/Name`."""
    return re.sub(r"\.git$", "", url.rstrip("/")).split("github.com/", 1)[1]


def category(test_type):
    """ReproFlake's `test_type` -> ID / OD / NIO / TD, or None for unclassified tests."""
    return CATEGORY.get(test_type.lower())


def resolve_short_sha(repo, short):
    with urllib.request.urlopen(f"https://api.github.com/repos/{repo}/commits/{short}", timeout=60) as r:
        return json.load(r)["sha"]


def manifest():
    info = {}
    for name, source in (("Reproducible_iDoFT_info.csv", "iDoFT"), ("Reproducible_JIRA_info.csv", "Jira")):
        for r in _read_csv(META / "research-data" / name):
            info[r["Container Name"]] = {**r, "source": source}
    resolved, rows = {}, []
    for i, c in enumerate(_read_csv(META / "test_config.csv")):
        inf = info[c["result_container"]]
        repo = repo_of(inf["Project (Github Link)"])
        commit, sha_from, fixes = inf["Flaky commit SHA"], "info file", []
        if repo in REPO_FIX or c["zip"] in REPO_FIX_BY_ZIP:
            fixes.append(f"repository {repo}")
            repo = REPO_FIX.get(repo) or REPO_FIX_BY_ZIP[c["zip"]]
        if c["result_container"] in SHA_FIX:
            fixes.append(f"SHA {commit[:7]}…{commit[-2:]}")
            commit, sha_from = SHA_FIX[c["result_container"]], "sibling row of the same ZIP"
        if c["result_container"] in FROM_ZIP:
            fixes.append("commit not in repository")
            sha_from = "ZIP Flaky/"
        if len(commit) != 40:
            short = c["zip"].rsplit("=", 1)[-1]
            if (repo, short) not in resolved:
                resolved[repo, short] = resolve_short_sha(repo, short)
            commit, sha_from = resolved[repo, short], f"GitHub API from ZIP name ({short})"
        cls, method, params = split_test(c["flaky_test"])
        rows.append({
            "test_id": f"reproflake-{i:04d}", "upstream_id": c["result_container"], "test_type": c["test_type"],
            "category": category(c["test_type"]) or "", "source": inf["source"], "project": repo, "repo": repo,
            "commit": commit, "sha_from": sha_from, "module": c["module"], "class_fq": cls, "method": method,
            "params": params, "zip": c["zip"], "java": c["java"], "corrected": "; ".join(fixes)})
    _write_csv(OUT / "manifest.csv", rows)
    c = Counter((r["category"] or "excluded", r["source"]) for r in rows)
    print(f"{len(rows)} tests; {dict(sorted(c.items()))}; SHAs resolved from ZIP names: {len(resolved)}")


# ---------------------------------------------------------------- extract

NETWORK_ERRORS = ("Could not resolve host", "unable to access", "Connection reset", "Connection timed out",
                  "early EOF", "the remote end hung up")


def git(repo_dir, *args, check=True, tries=4):
    """`git -C repo_dir args`; a network failure (WSL's DNS drops out for minutes; blobs are fetched lazily,
    so `cat-file` needs the network too) is retried after 30, 60 and 120 s."""
    for attempt in range(tries):
        r = subprocess.run(["git", "-C", str(repo_dir), *args], capture_output=True, text=True, timeout=900)
        if r.returncode == 0 or attempt == tries - 1 or not any(m in r.stderr for m in NETWORK_ERRORS):
            break
        time.sleep(30 * 2 ** attempt)
    if check and r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
    return r


def fetch(repo, commit):
    d = CLONES / repo.replace("/", "__")
    if not (d / ".git").exists():
        d.mkdir(parents=True, exist_ok=True)
        git(d, "init", "-q")
        git(d, "remote", "add", "origin", f"https://github.com/{repo}.git")
    if git(d, "cat-file", "-e", f"{commit}^{{commit}}", check=False).returncode != 0:
        git(d, "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit)
    return d


def class_files(tree, module, class_fq):
    """Paths in `tree` for `class_fq`: inside `module` first; outside it only when the module has none."""
    rel = class_fq.replace(".", "/") + ".java"
    hits = [p for p in tree if p == rel or p.endswith("/" + rel)]
    if module not in ("", "."):
        inside = [p for p in hits if p.startswith(module.rstrip("/") + "/")]
        hits = inside or hits
    return sorted(hits)


def _imports(toks):
    """{simple name: fully qualified} from `import a.b.C;` lines, plus the package."""
    out, pkg, i = {}, "", 0
    while i < len(toks):
        if toks[i] in ("package", "import") and (i == 0 or toks[i - 1] in (";", "}")):
            j = i + 1
            if toks[i] == "import" and j < len(toks) and toks[j] == "static":
                j += 1
            k = toks.index(";", j) if ";" in toks[j:] else len(toks)
            name = "".join(toks[j:k])
            if toks[i] == "package":
                pkg = name
            elif not name.endswith("*"):
                out[name.rsplit(".", 1)[-1]] = name
            i = k
        i += 1
    return out, pkg


def superclass(toks, simple):
    """Fully qualified name of the class `simple` extends, as written (generic arguments dropped), or None."""
    for i in range(len(toks) - 3):
        if toks[i] == "class" and toks[i + 1] == simple:
            j = i + 2
            if toks[j] == "<":                          # class Foo<T> extends ...
                depth = 0
                while j < len(toks):
                    depth += toks[j] == "<"
                    depth -= toks[j] == ">"
                    depth -= 2 * (toks[j] == ">>")
                    j += 1
                    if depth <= 0:
                        break
            if j + 1 >= len(toks) or toks[j] != "extends":
                return None
            k = j + 1
            name = [toks[k]]
            while k + 2 < len(toks) and toks[k + 1] == ".":
                name += [".", toks[k + 2]]
                k += 2
            name = "".join(name)
            imports, pkg = _imports(toks)
            if "." in name:
                return name
            return imports.get(name, f"{pkg}.{name}" if pkg else name)
    return None


def choose(decls):
    """One declaration among several: the annotated ones first (a test method carries `@Test` or a runner's
    annotation; a same-named helper usually does not), then the first in file order. Same rule for every
    category."""
    annotated = [d for d in decls if "@" in d["header"]]
    return (annotated or decls)[0], ("annotated" if len(annotated) == 1 else "first")


def _ws_normalized(tok):
    """`tokenize` strips comments and collapses blank-line runs over the whole file, text blocks included;
    `token_offsets` keeps a text block as written. Compare tokens after the same normalization."""
    return re.sub(r"\n\s*\n+", "\n", "\n".join(line.rstrip() for line in tok.split("\n")))


def declarations(src, method):
    offs = token_offsets(src)
    toks = [t for t, _, _ in offs]
    if list(map(_ws_normalized, toks)) != list(map(_ws_normalized, tokenize(src))):
        raise ValueError("token offsets disagree with tokenize")
    out = []
    for s, e in method_spans(toks, method):
        start = src.rfind("\n", 0, offs[s][1]) + 1
        name_at = next(i for i in range(s, e) if toks[i] == method and toks[i + 1] == "(")
        out.append({"code": src[start:offs[e - 1][2]], "header": toks[s:name_at]})
    return out, toks


def extract_one(read, tree, t):
    """{status, path, ...} and the extracted code (or None) for manifest row `t`; `read(path)` returns a file
    of `tree` (a git blob at the commit, or a ZIP's Flaky/ entry)."""
    res = {"status": "", "path": "", "declarations": 0, "choice": "", "via_superclass": 0}
    files = class_files(tree, t["module"], t["class_fq"])
    if not files:
        groovy = t["class_fq"].replace(".", "/") + ".groovy"
        res["status"] = ("Groovy test file" if any(p.endswith("/" + groovy) for p in tree)
                         else "class file not found")
        return res, None
    cls_fq = t["class_fq"]
    for level in range(MAX_SUPER + 1):
        decls = []
        for path in files:
            src = read(path)
            found, toks = declarations(src, t["method"])
            decls += [{**x, "path": path} for x in found]
        if decls:
            best, rule = choose(decls)
            res.update(status="extracted", path=best["path"], declarations=len(decls),
                       choice=rule if len(decls) > 1 else "only", via_superclass=level)
            return {**res, "class_name": cls_fq.rsplit(".", 1)[-1]}, best["code"]
        parent = superclass(toks, cls_fq.rsplit(".", 1)[-1])
        if not parent:
            res["status"] = "method not declared in class" if level == 0 else "method not found in superclasses"
            return res, None
        cls_fq = parent
        files = class_files(tree, t["module"], parent)
        if not files:
            res["status"] = f"superclass file not found ({parent})"
            return res, None
    res["status"] = "method not found in superclasses"
    return res, None


def zip_tree(zip_name):
    """(file list relative to the ZIP's Flaky/ folder, reader) for a downloaded ReproFlake ZIP."""
    z = zipfile.ZipFile(ZIPS / f"{zip_name}.zip")
    prefix = f"{zip_name}/Flaky/"
    tree = [n[len(prefix):] for n in z.namelist() if n.startswith(prefix) and not n.endswith("/")]
    return tree, lambda path: z.read(prefix + path).decode("utf-8")


def _extract_tests(read, tree, tests, origin, results, records):
    for t in tests:
        try:
            res, code = extract_one(read, tree, t)
        except subprocess.CalledProcessError as e:
            res, code = {"status": "git error", "error": (e.stderr or "")[-200:]}, None
        except ValueError as e:
            res, code = {"status": "error", "error": str(e)[:200]}, None
        res["origin"] = origin
        if code is not None:
            rec = {"dataset": "reproflake", "test_id": t["test_id"], "upstream_id": t["upstream_id"],
                   "project": t["project"], "repo": t["repo"], "commit": t["commit"], "module": t["module"],
                   "path": res["path"], "class_name": res.pop("class_name"), "method_name": t["method"],
                   "test_name": f"{t['class_fq']}#{t['method']}{t['params']}", "category": t["category"],
                   "source": t["source"], "raw_code": code}
            try:
                res["tokens"] = len(tokenize(model_input(rec)))
                res["model_input"] = "ok"
            except ValueError as e:
                res["model_input"] = f"refused: {e}"
            records[t["test_id"]] = rec
        results[t["test_id"]] = res


def extract():
    rows = [r for r in _read_csv(OUT / "manifest.csv") if r["category"]]
    by_commit, by_zip = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["sha_from"] == "ZIP Flaky/":
            by_zip[r["zip"]].append(r)
        else:
            by_commit[r["repo"], r["commit"]].append(r)
    results, records = {}, {}
    for n, ((repo, commit), tests) in enumerate(sorted(by_commit.items()), 1):
        try:
            d = fetch(repo, commit)
            tree = git(d, "ls-tree", "-r", "--name-only", commit).stdout.split("\n")
        except subprocess.CalledProcessError as e:
            for t in tests:
                results[t["test_id"]] = {"status": "fetch failed", "error": (e.stderr or "")[-200:]}
            print(f"[{n}/{len(by_commit)}] {repo}@{commit[:7]}: fetch failed", flush=True)
            continue
        except subprocess.TimeoutExpired:
            for t in tests:
                results[t["test_id"]] = {"status": "fetch timed out"}
            continue
        _extract_tests(lambda path: git(d, "cat-file", "-p", f"{commit}:{path}").stdout, tree, tests,
                       "GitHub", results, records)
        done = Counter(results[t["test_id"]]["status"] for t in tests)
        print(f"[{n}/{len(by_commit)}] {repo}@{commit[:7]}: {dict(done)}", flush=True)
    for zip_name, tests in sorted(by_zip.items()):
        tree, read = zip_tree(zip_name)
        _extract_tests(read, tree, tests, "ZIP", results, records)
        print(f"[zip] {zip_name}: {dict(Counter(results[t['test_id']]['status'] for t in tests))}", flush=True)
    out = []
    for r in rows:
        res = results[r["test_id"]]
        out.append({k: r[k] for k in ("test_id", "upstream_id", "category", "source", "project", "commit", "module",
                                      "class_fq", "method", "params")} | res)
    _write_csv(OUT / "extract.csv", out)
    TESTS.parent.mkdir(parents=True, exist_ok=True)
    with open(TESTS, "w", encoding="utf-8") as f:
        for r in rows:
            if r["test_id"] in records:
                f.write(json.dumps(records[r["test_id"]], ensure_ascii=False) + "\n")
    git_version = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()
    (OUT / "extractor.json").write_text(json.dumps({
        "extractor": "src/data/java.py::method_spans on tokenize; text from the start of the declaration's "
                     "first line to its closing brace, inner comments kept; several declarations: annotated "
                     "first, then file order; inherited methods: `extends`, up to 3 levels",
        "fetch": "git fetch --depth 1 --filter=blob:none origin <commit>; git cat-file -p <commit>:<path>",
        "git": git_version, "clones": str(CLONES.relative_to(ROOT))}, indent=1) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- report

def report():
    man = _read_csv(OUT / "manifest.csv")
    ext = {r["test_id"]: r for r in _read_csv(OUT / "extract.csv")}
    table, reasons = [], Counter()
    for cat in CATEGORIES:
        rows = [ext[r["test_id"]] for r in man if r["category"] == cat]
        ok = [r for r in rows if r["status"] == "extracted"]
        reasons.update((cat, r["status"]) for r in rows if r["status"] != "extracted")
        table.append({"category": cat, "in_csv": len(rows),
                      "class_file_found": sum(r["status"] not in ("class file not found", "Groovy test file")
                                              and not r["status"].startswith("fetch") for r in rows),
                      "extracted": len(ok), "model_input_ok": sum(r.get("model_input") == "ok" for r in ok),
                      "via_superclass": sum(int(r["via_superclass"] or 0) > 0 for r in ok),
                      "several_declarations": sum(int(r["declarations"] or 0) > 1 for r in ok),
                      "iDoFT": sum(r["source"] == "iDoFT" for r in rows), "Jira": sum(r["source"] == "Jira" for r in rows)})
    total = {k: sum(t[k] for t in table) for k in table[0] if k != "category"}
    summary = {"excluded": Counter(r["test_type"] for r in man if not r["category"]),
               "per_category": table, "total": total,
               "failures": [{"category": c, "status": s, "n": n} for (c, s), n in sorted(reasons.items())],
               "sha_from": Counter(r["sha_from"].split(" (")[0] for r in man if r["category"]),
               "corrected": {r["test_id"]: r["corrected"] for r in man if r["corrected"]},
               "origin": Counter(r.get("origin") or "none" for r in ext.values() if r["status"] == "extracted")}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    cols = list(table[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(t[c]) for c in cols) + " |" for t in table]
    lines += ["| total | " + " | ".join(str(total[c]) for c in cols[1:]) + " |", "", "Failures:", ""]
    lines += [f"- {f['category']}: {f['status']} ({f['n']})" for f in summary["failures"]] or ["- none"]
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def zipcheck():
    """Every test of each downloaded ZIP that was extracted from GitHub, extracted again from the ZIP's Flaky/
    copy with the same extractor: is the code identical?"""
    man = {r["test_id"]: r for r in _read_csv(OUT / "manifest.csv")}
    with open(TESTS, encoding="utf-8") as f:
        recs = {r["test_id"]: r for r in map(json.loads, f)}
    out = []
    for z in sorted(ZIPS.glob("*.zip")):
        tree, read = zip_tree(z.stem)
        for tid, m in man.items():
            if m["zip"] != z.stem or tid not in recs or m["sha_from"] == "ZIP Flaky/":
                continue
            res, code = extract_one(read, tree, m)
            out.append({"test_id": tid, "zip": z.stem, "category": m["category"], "zip_status": res["status"],
                        "identical": code == recs[tid]["raw_code"],
                        "same_tokens": code is not None and tokenize(code) == tokenize(recs[tid]["raw_code"])})
    (OUT / "zipcheck.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for r in out:
        print(r)


if __name__ == "__main__":
    {"manifest": manifest, "extract": extract, "report": report, "zipcheck": zipcheck}[sys.argv[1]]()
