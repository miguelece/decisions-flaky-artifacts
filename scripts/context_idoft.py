"""The commits IDoFT's tests are resolved at for the context experiment, and their fetch.

FlakyXbert's IDoFT binary subset (3,813 rows in `load_idoft` order; the frozen folds keep 3,693) gives each
test's detection commit (`version`) but not its repository. Its 571 fixed twins (`idoft_twins`: non-flaky rows
named `...[non_flaky]`) have no fix commit. Both come from IDoFT's `pr-data.csv` at the pinned commit
`4903dc9` and from `git ls-remote`. The rules:

- **Match.** A row matches the pr-data entries whose `SHA Detected` is its `version` and whose fully qualified
  test name is its `package_name.class_name.method_name` (the `[non_flaky]` suffix removed). With none, the
  same against pr-data's name cut at its first `[` or `(`. An unmatched row gets the first fallback tier with
  entries, kept only when they are all of one repository (else "spans several repos"). Fallbacks are reported
  apart and never counted as matches: F1 same SHA, name equal ignoring case; F2 same SHA, `Class.method` equal
  (the package differs); F3 same name at another SHA.
- **Repository** of a row, the first that applies: its matched entries' (several URLs: an entry's with a PR
  link); the one repository of the matched rows of its project name; its fallback entries'; the one
  repository of its SHA in pr-data; the one pr-data repository named like its project. Then two tables of
  GitHub answers: `REPO_BY_COMMIT_SEARCH` (rows pr-data gives no repository) and `REPO_CORRECTION`. The
  clone is named after the current GitHub name (`RENAMED`); `GONE` repositories are not fetched.
- **Fixed twins.** A pair's entries are its two rows' matched entries (with none, their fallback entries).
  Its PR is the one GitHub pull link among them (several: `PR_CHOICE`). The fix commit is the PR's head,
  `refs/pull/N/head`, from one `git ls-remote` per repository (`SUCCESSOR` for a PR now under another name).
  `refs/pull/N/merge` is recorded when GitHub has one.
- **Fetch.** The (repository, commit) pairs are the kept rows' detection commits and the recovered fix
  commits. A commit already present is skipped; presence is checked with `GIT_NO_LAZY_FETCH=1 git cat-file -e
  <sha>^{commit}`. In a partial clone a plain check fetches the commit with its whole blobless history, the
  bug of `reproflake_tests.fetch`. Otherwise `git fetch -q --depth 1 --filter=blob:none origin <sha>`
  into `data/external/idoft/<owner>__<repo>` (`git init` + `remote add origin`; the first filtered fetch
  makes it a promisor partial clone), retried on network errors (`reproflake_tests.NETWORK_ERRORS`). Never a fetch without
  a refspec. The fetch stops before `data/external/idoft/` would pass 2 GB (the project's gate).

  map    pr-data.csv at 4903dc9 -> data/external/idoft_meta/pr-data.csv (SHA-256 and git blob id checked);
         ls-remote answers cached in data/external/idoft_meta/ls_remote.json (a rerun needs no network;
         --refresh asks again) -> results/context/idoft_rows.csv, idoft_twins.csv (no code) and
         idoft_map.json (counts)
  fetch  the pairs of map's outputs -> data/external/idoft/<owner>__<repo> and results/context/idoft_fetch.json
         (per repository: commits fetched, failures with stderr tails, size before and after; totals)

    python scripts/context_idoft.py map [--refresh]
    python scripts/context_idoft.py fetch [--jobs 4]
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.datasets import IDOFT_CSV, load_idoft
from src.data.folds import FOLDS_DIR, NON_FLAKY_SUFFIX, idoft_twins, load_folds, project_key

_spec = importlib.util.spec_from_file_location("reproflake_tests", ROOT / "scripts" / "reproflake_tests.py")
reproflake_tests = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reproflake_tests)

OUT = ROOT / "results" / "context"
META = ROOT / "data" / "external" / "idoft_meta"
CLONES = ROOT / "data" / "external" / "idoft"
PR_DATA = {"repository": "TestingResearchIllinois/idoft", "commit": "4903dc9233eead4e4191c66f9ed0b14eea091052",
           "path": "pr-data.csv", "git_blob": "8a587bb4611efd55dbee9dca97faddf5d2989471",
           "sha256": "4d9a8b9a0cbb597792efe328f4bf29300de585681b77d97fdaa98c90d96f93fb", "entries": 8075}
PR_DATA_URL = "https://raw.githubusercontent.com/{repository}/{commit}/{path}".format(**PR_DATA)
PR_COLUMNS = ["Project URL", "SHA Detected", "Module Path", None, "Category", "Status", "PR Link", "Notes"]
EXPECTED = {"rows": 3813, "kept": 3693, "pairs": 571}
LIMIT = 2_000_000_000                   # bytes in data/external/idoft/ (the project's 2 GB gate)
MIN_RESERVE = 50_000_000                # headroom per running fetch before the largest fetch so far is known
TAIL = 600                              # characters of stderr kept per failure
GONE_MARKS = ("could not read Username", "Repository not found", "terminal prompts disabled")
GIT_ENV = {"GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "/bin/false"}
FALLBACKS = ("F1_same_sha_case_insensitive", "F2_same_sha_class_method", "F3_same_fq_other_sha")
PULL = re.compile(r"^https://github\.com/([^/\s]+)/([^/\s]+)/pull/(\d+)/?$")

# ---------------------------------------------------------------- GitHub answers (read-only `gh api` GETs,
# 2026-10-27; the scratch's gh_repos.tsv, gh_commits.tsv, gh_prs.tsv)

# `repos/<name>` .full_name, where it differs from the pr-data or PR-link name (renamed or transferred)
RENAMED = {
    "Apache/Struts": "apache/struts", "ConsenSys/tessera": "Consensys-inc-archive/tessera",
    "GoogleCloudPlatform/appengine-plugins-core": "GoogleCloudPlatform/appengine-plugins",
    "SAP/emobility-smart-charging": "SAP-archive/emobility-smart-charging",
    "SAP/fosstars-rating-core": "SAP-archive/fosstars-rating-core",
    "SAP/pair-distribution-app": "SAP-archive/pair-distribution-app", "SAP/scimono": "SAP-archive/scimono",
    "Wikidata/Wikidata-Toolkit": "Wikidata-Toolkit/Wikidata-Toolkit",
    "wikidata/wikidata-toolkit": "Wikidata-Toolkit/Wikidata-Toolkit",
    "apache/incubator-ratis": "apache/ratis", "apache/incubator-shardingsphere": "apache/shardingsphere",
    "apache/incubator-shenyu": "apache/shenyu", "apache/incubator-streampipes": "apache/streampipes",
    "apache/incubator-wayang": "apache/wayang", "apache/log4j": "apache/logging-log4j1",
    "dromara/hutool": "chinabugotech/hutool", "looly/hutool": "chinabugotech/hutool",
    "fromage/redpipe": "FroMage/redpipe", "intuit/karate": "karatelabs/karate",
    "mock-server/mockserver": "mock-server/mockserver-monorepo",
    "nationalsecurityagency/timely": "NationalSecurityAgency/timely", "openpojo/openpojo": "OpenPojo/openpojo",
    "ppiastucki/recast4j": "recast4j/recast4j", "ripe-ncc/whois": "RIPE-NCC/whois",
    "seata/seata": "apache/incubator-seata", "spring-cloud/spring-cloud-aws": "spring-attic/spring-cloud-aws",
    "spring-cloud/spring-cloud-gcp": "spring-attic/spring-cloud-gcp",
    "spring-projects/spring-data-gemfire": "spring-attic/spring-data-gemfire",
    "spring-projects/spring-data-jdbc": "spring-projects/spring-data-relational",
    "spring-projects/spring-security-oauth": "spring-attic/spring-security-oauth",
    "square/retrofit": "lysine-dev/retrofit", "tomsun28/sureness": "dromara/sureness",
    "vmware/admiral": "vmware-archive/admiral",
}
RENAMED_CI = {k.lower(): v for k, v in RENAMED.items()}
# `repos/<name>` answered 404 (deleted or private); `git ls-remote` asks for credentials
GONE = {"blockchain-jd-com/utils", "gooddata/GoodData-CL", "outbrain/aletheia", "paypal/sdk-core-java",
        "spinn3r/noxy"}
GONE_CI = {g.lower() for g in GONE}
# Rows pr-data gives no repository: GitHub commit search `hash:<sha>`, confirmed by `repos/<repo>/commits/<sha>`
REPO_BY_COMMIT_SEARCH = {
    ("bitcoinj", "ee064c0a5577f09ee43e25dbdba05cf757446edf"): ("bitcoinj/bitcoinj", "commit of 2014-04-30"),
    ("ghprb-plugin", "f471f3b462de9e8138e146ea846d7c631271125f"): ("jenkinsci/ghprb-plugin", "commit of 2017-07-05"),
    ("hibernate-ogm", "cf07c49ae0faacfc3d41a3d72ac745a3b2185593"): ("hibernate/hibernate-ogm", "commit of 2018-10-29"),
    ("hudi", "9c059ef8e574616ceac5595204273244e37fd6a5"): ("apache/hudi", "commit of 2021-11-27"),
    ("tapestry-cdi", "0bd3d11e464b45661c31379e4016c3cc1599b133"): ("got5/tapestry-cdi", "commit of 2014-09-17"),
}
# A same-project-name repository that does not hold the detection commit: (wrong, right, evidence)
REPO_CORRECTION = {
    ("metrics", "78b732900fb0be1eb04be2d3d64d205f1a611042"): (
        "alibaba/metrics", "dropwizard/metrics",
        "repos/alibaba/metrics/commits/78b7329 -> 422 No commit found; the commit search finds it in "
        "dropwizard/metrics (commit of 2012-04-28; the test's package is com.yammer.metrics)"),
}
# A PR whose repository name now names another repository: (pr-data repo, PR) -> repository that holds the PR
SUCCESSOR = {
    ("kiegroup/optaplanner", 690): (
        "apache/incubator-kie-optaplanner",
        "repos/kiegroup/optaplanner/pulls/690 -> 404 (the name now names a new repository); "
        "repos/apache/incubator-kie-optaplanner/pulls/690: merged 2020-02-19, head c87ea0c from cpugputpu/optaplanner"),
}
# Twins whose entries carry two PR links: fixed twin -> (flaky row, candidate PRs, chosen PR, evidence). Both
# PRs were merged and the twin's code carries both changes, so the later PR's head (which contains the earlier
# PR's merge) is the fix commit. Scores: overlap of each PR's patch with the flaky -> twin code change.
_JQ = "pholser/junit-quickcheck: #284 merged 2020-11-11"
PR_CHOICE = {
    "idoft-03617": ("idoft-02212", (284, 357), 357,
                    f"{_JQ}, #357 2021-08-04; patch scores #284=2.00, #357=1.17; #357's head 7301845 contains "
                    "#284's merge 2ac2dd92 (compare: ahead 78, behind 0)"),
    "idoft-03618": ("idoft-02213", (284, 357), 357,
                    f"{_JQ}, #357 2021-08-04; patch scores #284=0.00, #357=2.40; #357's head 7301845 contains "
                    "#284's merge 2ac2dd92 (compare: ahead 78, behind 0)"),
    "idoft-03642": ("idoft-02237", (284, 361), 361,
                    f"{_JQ}, #361 2021-08-16; patch scores #284=2.00, #361=3.60; #361's head 15250bd contains "
                    "#284's merge 2ac2dd92 (compare: ahead 81, behind 0)"),
}

ROW_COLUMNS = ["test_id", "project", "flaky", "kept_in_folds", "version", "fq_name", "match_tier", "n_entries",
               "pr_data_lines", "fallback_tier", "fallback_pr_data_lines", "unmatched_diagnostic", "module_path",
               "pr_status", "pr_category", "pr_link", "repo_pr_data", "repo", "repo_source", "repo_github",
               "repo_status", "in_fetch_plan"]
TWIN_COLUMNS = ["flaky_test_id", "fixed_test_id", "project", "version", "fq_name_flaky", "fq_name_fixed",
                "fq_differs", "flaky_kept", "fixed_kept", "both_kept", "match_tier_flaky", "match_tier_fixed",
                "entry_via", "same_entries", "pr_data_lines", "statuses", "categories", "pr_links_all",
                "candidate_prs", "pr_owner", "pr_repo", "pr_number", "override", "ls_repo", "fix_repo",
                "fix_commit", "merge_ref", "recovered", "recovered_strict", "reason", "notes"]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tail(text, n=TAIL):
    text = (text or "").strip()
    return text[-n:]


def _true(v):
    return v is True or v == "True"


# ---------------------------------------------------------------- pr-data

def gh_repo(url):
    """`owner/repo` of a GitHub repository URL (`.git` and a trailing slash allowed), else None."""
    m = re.match(r"^https?://github\.com/([^/\s]+)/([^/\s#?]+?)(?:\.git)?/?$", url.strip())
    return f"{m.group(1)}/{m.group(2)}" if m else None


def git_blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def get_pr_data(meta=META):
    """pr-data.csv at the pinned commit, downloaded once; its SHA-256 and git blob id are checked."""
    path = meta / "pr-data.csv"
    if not path.exists():
        meta.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(PR_DATA_URL, timeout=120) as resp:
            data = resp.read()
        path.write_bytes(data)
    data = path.read_bytes()
    got = {"sha256": hashlib.sha256(data).hexdigest(), "git_blob": git_blob_id(data), "bytes": len(data)}
    assert (got["sha256"], got["git_blob"]) == (PR_DATA["sha256"], PR_DATA["git_blob"]), (path, got)
    assert data.count(b"\n") == PR_DATA["entries"] + 1, "an entry spans lines: line numbers would be wrong"
    return path, got


def read_pr_data(path):
    """Entries as dicts, with `line` (the file line: header is line 1) and `repo` (owner/repo)."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    cols = list(df.columns)
    assert len(cols) == len(PR_COLUMNS) and all(want in (None, c) for c, want in zip(cols, PR_COLUMNS)), cols
    fq_col = cols[3]
    out = []
    for j, r in enumerate(df.to_dict("records")):
        e = {"line": j + 2, "url": r["Project URL"], "sha": r["SHA Detected"].strip(), "fq": r[fq_col].strip(),
             "module": r["Module Path"].strip(), "category": r["Category"].strip(), "status": r["Status"].strip(),
             "link": r["PR Link"].strip(), "notes": r["Notes"].strip()}
        e["repo"] = gh_repo(e["url"])
        assert e["repo"], f"pr-data line {e['line']}: not a GitHub repository URL: {e['url']!r}"
        out.append(e)
    return out


def strip_brackets(fq):
    """A pr-data name cut at its first parameter bracket."""
    return re.sub(r"[\[\(].*$", "", fq)


class Index:
    """pr-data entries indexed for the match rules (entry numbers are positions in `entries`)."""

    def __init__(self, entries):
        self.entries = entries
        self.exact, self.nobr, self.ci, self.by_sha_cm, self.by_fq = (defaultdict(list) for _ in range(5))
        self.sha_repos, self.name_repos = defaultdict(set), defaultdict(set)
        for i, e in enumerate(entries):
            nobr = strip_brackets(e["fq"])
            self.exact[(e["sha"], e["fq"])].append(i)
            self.nobr[(e["sha"], nobr)].append(i)
            self.ci[(e["sha"], nobr.lower())].append(i)
            self.by_sha_cm[(e["sha"], ".".join(nobr.split(".")[-2:]))].append(i)
            self.by_fq[nobr].append(i)
            self.sha_repos[e["sha"]].add(e["repo"])
            self.name_repos[e["repo"].split("/")[1].lower()].add(e["repo"])

    def one_repo(self, ents):
        return len({self.entries[j]["repo"].lower() for j in ents}) == 1

    def match(self, sha, fq, class_name, method):
        """{match_tier, pr_rows, fallback_tier, fallback_pr_rows, unmatched_diagnostic} for one row."""
        out = {"match_tier": "none", "pr_rows": [], "fallback_tier": "", "fallback_pr_rows": [],
               "unmatched_diagnostic": ""}
        if self.exact.get((sha, fq)):
            out.update(match_tier="exact", pr_rows=self.exact[(sha, fq)])
        elif self.nobr.get((sha, fq)):
            out.update(match_tier="brackets_stripped", pr_rows=self.nobr[(sha, fq)])
        else:
            cands = zip(FALLBACKS, (self.ci.get((sha, fq.lower()), []),
                                    self.by_sha_cm.get((sha, f"{class_name}.{method}"), []),
                                    self.by_fq.get(fq, [])))
            for name, ents in cands:
                if ents:
                    if self.one_repo(ents):
                        out.update(fallback_tier=name, fallback_pr_rows=ents)
                    else:
                        out["unmatched_diagnostic"] = f"{name} spans several repos"
                    break
            if not out["fallback_tier"] and not out["unmatched_diagnostic"]:
                out["unmatched_diagnostic"] = ("sha_present_test_absent" if sha in self.sha_repos
                                               else "sha_absent_from_pr-data")
        out["pr_rows"], out["fallback_pr_rows"] = list(out["pr_rows"]), list(out["fallback_pr_rows"])
        return out


def fq_name(package, class_name, method_name):
    return f"{package}.{class_name}.{method_name.removesuffix(NON_FLAKY_SUFFIX)}"


def match_rows(raw, index, kept):
    """One dict per FlakyXbert row (`raw`: dicts with test_id, project, version, flaky, package_name,
    class_name, method_name), with its match."""
    rows = []
    for r in raw:
        method = r["method_name"].removesuffix(NON_FLAKY_SUFFIX)
        row = {"test_id": r["test_id"], "project": r["project"], "flaky": int(r["flaky"]),
               "kept_in_folds": r["test_id"] in kept, "version": r["version"].strip(),
               "fq_name": fq_name(r["package_name"], r["class_name"], r["method_name"])}
        row.update(index.match(row["version"], row["fq_name"], r["class_name"], method))
        rows.append(row)
    return rows


def assign_repos(rows, index):
    """Each row's repository from pr-data evidence (`repo_pr_data`), then the GitHub tables (`repo`)."""
    E = index.entries
    proj_repos = defaultdict(set)
    for row in rows:
        repos = sorted({E[j]["repo"] for j in row["pr_rows"]})
        row["repo"], row["repo_source"] = None, None
        if repos:
            with_link = sorted({E[j]["repo"] for j in row["pr_rows"] if E[j]["link"]})
            row["repo"] = (with_link or repos)[0]
            row["repo_source"] = "pr-data match" if len(repos) == 1 else "pr-data match (several repo URLs)"
            proj_repos[project_key(row["project"])].add(row["repo"])
    for row in rows:
        pk = project_key(row["project"])
        if not row["repo"] and len(proj_repos.get(pk, ())) == 1:
            row["repo"], row["repo_source"] = next(iter(proj_repos[pk])), "same project name (matched row)"
    for row in rows:
        if row["repo"]:
            continue
        pname = row["project"].lower().removesuffix(".git")
        if row["fallback_pr_rows"]:
            row["repo"] = E[row["fallback_pr_rows"][0]]["repo"]
            row["repo_source"] = f"fallback match {row['fallback_tier']}"
        elif len(index.sha_repos.get(row["version"], ())) == 1:
            row["repo"], row["repo_source"] = next(iter(index.sha_repos[row["version"]])), "pr-data SHA Detected only"
        elif len(index.name_repos.get(pname, ())) == 1:
            row["repo"], row["repo_source"] = next(iter(index.name_repos[pname])), "pr-data repo name = project name"
        else:
            row["repo_source"] = "none"
    conflicts = {k: sorted(v) for k, v in proj_repos.items() if len(v) > 1}
    applied = {"REPO_BY_COMMIT_SEARCH": [], "REPO_CORRECTION": []}
    for row in rows:
        row["repo_pr_data"] = row["repo"] or ""
        key = (row["project"], row["version"])
        if not row["repo"] and key in REPO_BY_COMMIT_SEARCH:
            row["repo"], row["repo_source"] = REPO_BY_COMMIT_SEARCH[key][0], "GitHub commit search by detection SHA"
            applied["REPO_BY_COMMIT_SEARCH"].append(row["test_id"])
        if key in REPO_CORRECTION and row["repo"] == REPO_CORRECTION[key][0]:
            row["repo"] = REPO_CORRECTION[key][1]
            row["repo_source"] = "GitHub commit search by detection SHA (same-project-name fallback was wrong)"
            applied["REPO_CORRECTION"].append(row["test_id"])
    return conflicts, applied


def canon(repo):
    """The repository's current GitHub name (the clone's name)."""
    return RENAMED_CI.get(repo.lower(), repo) if repo else ""


def gone(repo):
    return bool(repo) and repo.lower() in GONE_CI


def finish_rows(rows, index):
    E = index.entries
    for row in rows:
        ents = row["pr_rows"] or row["fallback_pr_rows"]
        for col, key in (("module_path", "module"), ("pr_status", "status"), ("pr_category", "category")):
            row[col] = ";".join(sorted({E[j][key] for j in ents}))
        row["pr_link"] = ";".join(sorted({E[j]["link"] for j in ents} - {""}))
        row["n_entries"] = len(row["pr_rows"])
        row["pr_data_lines"] = ";".join(str(E[j]["line"]) for j in row["pr_rows"])
        row["fallback_pr_data_lines"] = ";".join(str(E[j]["line"]) for j in row["fallback_pr_rows"])
        row["repo"] = row["repo"] or ""
        row["repo_status"] = "none" if not row["repo"] else ("gone" if gone(row["repo"]) else "ok")
        row["repo_github"] = canon(row["repo"]) if row["repo_status"] == "ok" else ""
        row["in_fetch_plan"] = row["kept_in_folds"] and row["repo_status"] == "ok"


# ---------------------------------------------------------------- twins

def twin_entries(ra, rb):
    """(entries, via): the pair's matched entries, else its fallback entries."""
    prim = sorted(set(ra["pr_rows"]) | set(rb["pr_rows"]))
    if prim:
        return prim, "primary"
    ents = sorted(set(ra["fallback_pr_rows"]) | set(rb["fallback_pr_rows"]))
    return ents, (f"fallback {ra['fallback_tier'] or rb['fallback_tier']}" if ents else "none")


def pick_pr(t, links):
    """Set the twin's PR (pr_owner, pr_repo, pr_number), `override` and `reason` from its links."""
    pulls = sorted({(m.group(1), m.group(2), int(m.group(3))) for m in map(PULL.match, links) if m})
    t.update(candidate_prs=[f"{o}/{r}#{n}" for o, r, n in pulls], pr_owner="", pr_repo="", pr_number="",
             override="", reason="")
    if not t["entries"]:
        t["reason"] = "no pr-data match"
    elif not links:
        t["reason"] = "no PR link"
    elif not pulls:
        t["reason"] = "PR link not a GitHub pull URL"
    elif len(pulls) == 1:
        t["pr_owner"], t["pr_repo"], t["pr_number"] = pulls[0]
    else:
        choice = PR_CHOICE.get(t["fixed_test_id"])
        if choice and choice[0] == t["flaky_test_id"] and tuple(sorted(p[2] for p in pulls)) == choice[1] \
                and len({(o, r) for o, r, _ in pulls}) == 1:
            o, r, _ = pulls[0]
            t["pr_owner"], t["pr_repo"], t["pr_number"] = o, r, choice[2]
            t["override"] = f"PR_CHOICE: #{choice[2]} of #{choice[1][0]}, #{choice[1][1]} ({choice[3]})"
        else:
            t["reason"] = "several distinct PR links (no override)"
    if t["pr_number"] != "":
        repo = f"{t['pr_owner']}/{t['pr_repo']}"
        succ = SUCCESSOR.get((repo, t["pr_number"]))
        t["ls_repo"] = succ[0] if succ else repo
        if succ:
            t["override"] = (t["override"] + "; " if t["override"] else "") + f"SUCCESSOR: {repo} -> {succ[0]} ({succ[1]})"
    else:
        t["ls_repo"] = ""


def build_twins(rows, pairs, index, kept):
    E = index.entries
    by_id = {r["test_id"]: r for r in rows}
    twins = []
    for a, b in pairs:
        ra, rb = by_id[a], by_id[b]
        ents, via = twin_entries(ra, rb)
        links = sorted({E[j]["link"] for j in ents} - {""})
        t = {"flaky_test_id": a, "fixed_test_id": b, "project": ra["project"], "version": ra["version"],
             "fq_name_flaky": ra["fq_name"], "fq_name_fixed": rb["fq_name"], "fq_differs": ra["fq_name"] != rb["fq_name"],
             "flaky_kept": a in kept, "fixed_kept": b in kept, "both_kept": a in kept and b in kept,
             "match_tier_flaky": ra["match_tier"], "match_tier_fixed": rb["match_tier"], "entry_via": via,
             "same_entries": set(ra["pr_rows"]) == set(rb["pr_rows"]), "entries": ents,
             "pr_data_lines": ";".join(str(E[j]["line"]) for j in ents), "pr_links_all": links,
             "statuses": sorted({E[j]["status"] for j in ents}), "categories": sorted({E[j]["category"] for j in ents}),
             "notes": " | ".join(sorted({E[j]["notes"] for j in ents} - {""})),
             "fix_repo": "", "fix_commit": "", "merge_ref": ""}
        pick_pr(t, links)
        twins.append(t)
    return twins


def refs_needed(twins):
    """{ls_repo: sorted PR refs} for one `git ls-remote` per repository."""
    need = defaultdict(set)
    for t in twins:
        if t["ls_repo"]:
            need[t["ls_repo"]] |= {f"refs/pull/{t['pr_number']}/head", f"refs/pull/{t['pr_number']}/merge"}
    return {k: sorted(v) for k, v in sorted(need.items())}


def parse_ls_remote(text):
    """{ref: sha} from `git ls-remote` output."""
    out = {}
    for line in text.splitlines():
        if line.strip():
            sha, ref = line.split("\t", 1)
            out[ref.strip()] = sha.strip()
    return out


def run(cmd, env, timeout, tries=4, cwd=None):
    """`cmd`, retried after 30, 60 and 120 s on a network error (WSL's DNS drops out for minutes)."""
    for attempt in range(tries):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env, cwd=cwd,
                               stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            r = subprocess.CompletedProcess(cmd, -9, "", f"timeout after {timeout} s")
        if r.returncode == 0 or attempt == tries - 1 or not any(m in r.stderr for m in reproflake_tests.NETWORK_ERRORS):
            return r
        time.sleep(30 * 2 ** attempt)
    return r


def ls_remote(repo, refs, url=None):
    """One `git ls-remote` of `refs`; a cache entry. `gone`: GitHub asks for credentials (deleted or private)."""
    url = url or f"https://github.com/{repo}"
    r = run(["git", "-c", "credential.helper=", "ls-remote", url, *refs], {**os.environ, **GIT_ENV}, 120)
    return {"refs_asked": sorted(refs), "rc": r.returncode,
            "gone": r.returncode != 0 and any(m in r.stderr for m in GONE_MARKS),
            "refs": parse_ls_remote(r.stdout) if r.returncode == 0 else {}, "stderr": tail(r.stderr),
            "queried_at": now()}


def cached(entry, refs):
    return bool(entry) and set(refs) <= set(entry["refs_asked"]) and (entry["rc"] == 0 or entry["gone"])


def ls_remote_all(need, cache_path, refresh=False, jobs=8, query=ls_remote):
    """{repo: entry}; answers already cached are reused unless `refresh`. Network failures are not cached."""
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    todo = [repo for repo, refs in need.items() if refresh or not cached(cache.get(repo), refs)]
    failed = {}
    with ThreadPoolExecutor(jobs) as pool:
        for repo, entry in zip(todo, pool.map(lambda rp: query(rp, need[rp]), todo)):
            if entry["rc"] == 0 or entry["gone"]:
                cache[repo] = entry
            else:
                cache.pop(repo, None)
                failed[repo] = entry
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(dict(sorted(cache.items())), indent=1) + "\n", encoding="utf-8")
    answers = {repo: failed.get(repo) or cache.get(repo) for repo in need}
    return answers, {"repos": len(need), "queried": len(todo), "from_cache": len(need) - len(todo)}


def set_fix_commits(twins, answers):
    for t in twins:
        if not t["ls_repo"]:
            continue
        a, n = answers.get(t["ls_repo"]), t["pr_number"]
        if not a or a["rc"] != 0:
            t["reason"] = ("repository gone (ls-remote: GitHub asks for credentials)" if a and a["gone"]
                           else f"ls-remote failed: {(a or {}).get('stderr', 'no answer')[:120]}")
            continue
        head = a["refs"].get(f"refs/pull/{n}/head")
        if not head:
            t["reason"] = "ref missing"
            continue
        t["fix_commit"], t["merge_ref"] = head, a["refs"].get(f"refs/pull/{n}/merge", "")
        t["fix_repo"] = canon(t["ls_repo"])
    for t in twins:
        t["recovered"] = bool(t["fix_commit"])
        t["recovered_strict"] = t["recovered"] and t["entry_via"] == "primary"


# ---------------------------------------------------------------- the fetch plan

def fetch_plan(rows, twins):
    """{repository: sorted commits}: kept rows' detection commits in repositories that exist, and the
    recovered fix commits. Repository names that differ only in letter case are one repository."""
    plan, name = defaultdict(set), {}
    for repo, sha in ([(r["repo_github"], r["version"]) for r in rows
                       if _true(r["kept_in_folds"]) and r["repo_status"] == "ok"]
                      + [(t["fix_repo"], t["fix_commit"]) for t in twins if _true(t["recovered"])]):
        key = repo.lower()
        name[key] = min(name.get(key, repo), repo)
        plan[key].add(sha)
    return {name[k]: sorted(v) for k, v in sorted(plan.items(), key=lambda kv: name[kv[0]])}


def repo_dir(repo, clones=CLONES):
    return clones / repo.replace("/", "__")


# ---------------------------------------------------------------- map

def read_flakyxbert(path=ROOT / IDOFT_CSV):
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    raw = [{"test_id": f"idoft-{i:05d}", **{k: r[k] for k in ("project", "version", "flaky", "package_name",
                                                                "class_name", "method_name")}}
           for i, r in enumerate(df.to_dict("records"))]
    return raw


def counts_of(rows, twins, plan, applied, conflicts, ls_stats, answers):
    rec = [t for t in twins if t["recovered"]]
    det = {(r["repo_github"].lower(), r["version"]) for r in rows if r["in_fetch_plan"]}
    fix = {(t["fix_repo"].lower(), t["fix_commit"]) for t in rec}
    fix_kept = {(t["fix_repo"].lower(), t["fix_commit"]) for t in rec if t["fixed_kept"]}
    unmatched = [r for r in rows if r["match_tier"] == "none"]
    E_links = lambda r: {x for x in r["pr_link"].split(";") if x}
    return {
        "rows": {
            "total": len(rows), "kept": sum(r["kept_in_folds"] for r in rows),
            "match_tier": dict(Counter(r["match_tier"] for r in rows)),
            "matched": sum(r["match_tier"] != "none" for r in rows),
            "matched_kept": sum(r["match_tier"] != "none" and r["kept_in_folds"] for r in rows),
            "multi_entry": sum(r["n_entries"] > 1 for r in rows),
            "multi_entry_distinct_pr_links": sum(r["n_entries"] > 1 and len(E_links(r)) > 1 for r in rows),
            "unmatched_fallback_or_diagnostic": dict(Counter(r["fallback_tier"] or r["unmatched_diagnostic"]
                                                             for r in unmatched)),
            "unmatched_flaky": sum(r["flaky"] == 1 for r in unmatched),
            "unmatched_kept": sum(r["kept_in_folds"] for r in unmatched),
            "repo_known_from_pr_data": sum(bool(r["repo_pr_data"]) for r in rows),
            "repo_known": sum(bool(r["repo"]) for r in rows),
            "repo_source": dict(Counter(r["repo_source"] for r in rows)),
            "repo_status": dict(Counter(r["repo_status"] for r in rows)),
            "kept_rows_repo_gone_or_none": sum(r["kept_in_folds"] and r["repo_status"] != "ok" for r in rows),
            "module_path_empty_of_matched": sum(r["match_tier"] != "none" and not r["module_path"] for r in rows),
            "project_name_conflicts": conflicts,
        },
        "twins": {
            "total": len(twins), "both_kept": sum(t["both_kept"] for t in twins),
            "entry_via": dict(Counter(t["entry_via"] for t in twins)),
            "recovered": len(rec), "recovered_both_kept": sum(t["both_kept"] for t in rec),
            "recovered_strict": sum(t["recovered_strict"] for t in twins),
            "recovered_strict_both_kept": sum(t["recovered_strict"] and t["both_kept"] for t in twins),
            "recovered_share": round(len(rec) / len(twins), 4),
            "not_recovered_by_reason": dict(Counter(t["reason"] for t in twins if not t["recovered"])),
            "not_recovered_by_reason_both_kept": dict(Counter(t["reason"] for t in twins
                                                              if not t["recovered"] and t["both_kept"])),
            "statuses_recovered": dict(Counter(";".join(t["statuses"]) for t in rec)),
            "merge_ref_present": sum(bool(t["merge_ref"]) for t in rec),
            "distinct_prs": len({(t["ls_repo"].lower(), t["pr_number"]) for t in rec}),
            "distinct_fix_commits": len(fix),
            "fq_differs": [[t["flaky_test_id"], t["fixed_test_id"]] for t in twins if t["fq_differs"]],
        },
        "ls_remote": {**ls_stats, "gone": sorted(r for r, a in answers.items() if a and a["gone"]),
                      "failed": sorted(r for r, a in answers.items() if a and a["rc"] != 0 and not a["gone"]),
                      "gone_not_in_GONE": sorted(r for r, a in answers.items() if a and a["gone"] and not gone(r))},
        "overrides_applied": {**applied,
                              "SUCCESSOR": [t["fixed_test_id"] for t in twins if "SUCCESSOR" in t["override"]],
                              "PR_CHOICE": [t["fixed_test_id"] for t in twins if "PR_CHOICE" in t["override"]]},
        "fetch_plan": {"repos": len(plan), "pairs": sum(len(v) for v in plan.values()),
                       "detection_pairs": len(det), "fix_pairs": len(fix), "fix_pairs_fixed_twin_kept": len(fix_kept),
                       "detection_and_fix": len(det & fix), "kept_rows_in_plan": sum(r["in_fetch_plan"] for r in rows)},
    }


def write_csv(path, cols, records):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in records:
            w.writerow({k: (";".join(map(str, r[k])) if isinstance(r[k], list) else r[k]) for k in cols})


def cmd_map(args, out=OUT, meta=META):
    pr_path, pr_got = get_pr_data(meta)
    index = Index(read_pr_data(pr_path))
    assert len(index.entries) == PR_DATA["entries"]
    raw = read_flakyxbert()
    recs = load_idoft(ROOT / IDOFT_CSV)
    assert len(raw) == len(recs) == EXPECTED["rows"]
    assert all(a["test_id"] == b["test_id"] and a["version"] == b["version"] for a, b in zip(raw, recs))
    kept = set(load_folds("idoft", ROOT / FOLDS_DIR)["fold_of"])
    pairs = idoft_twins(recs)
    assert (len(kept), len(pairs)) == (EXPECTED["kept"], EXPECTED["pairs"]), (len(kept), len(pairs))

    rows = match_rows(raw, index, kept)
    conflicts, applied = assign_repos(rows, index)
    finish_rows(rows, index)
    twins = build_twins(rows, pairs, index, kept)
    need = refs_needed(twins)
    answers, ls_stats = ls_remote_all(need, meta / "ls_remote.json", refresh=args.refresh)
    set_fix_commits(twins, answers)
    plan = fetch_plan(rows, twins)

    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "idoft_rows.csv", ROW_COLUMNS, rows)
    write_csv(out / "idoft_twins.csv", TWIN_COLUMNS, twins)
    summary = {"pr_data": {**PR_DATA, "url": PR_DATA_URL, "bytes": pr_got["bytes"],
                           "local": str(pr_path.relative_to(ROOT)).replace("\\", "/")},
               "ls_remote_cache": str((meta / "ls_remote.json").relative_to(ROOT)).replace("\\", "/"),
               "date": now(), **counts_of(rows, twins, plan, applied, conflicts, ls_stats, answers)}
    (out / "idoft_map.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("rows", "twins", "ls_remote", "fetch_plan")}, indent=1))


# ---------------------------------------------------------------- fetch

def git(d, *args, check=False, tries=4, timeout=900):
    """`git -C d args` with lazy fetching and prompts off, retried on network errors."""
    r = run(["git", "-C", str(d), *args], {**os.environ, **GIT_ENV}, timeout, tries=tries)
    if check and r.returncode != 0:
        raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
    return r


def present(d, sha):
    """Is the commit in the clone? Never fetches: GIT_NO_LAZY_FETCH=1 (a plain check in a partial clone would
    fetch the commit and its whole blobless history)."""
    return (Path(d) / ".git").exists() and git(d, "cat-file", "-e", f"{sha}^{{commit}}", tries=1).returncode == 0


def has_tree(d, sha):
    return git(d, "cat-file", "-e", f"{sha}^{{tree}}", tries=1).returncode == 0


def init_clone(d, url):
    d = Path(d)
    if not (d / ".git").exists():
        d.mkdir(parents=True, exist_ok=True)
        git(d, "init", "-q", check=True, tries=1)
        git(d, "remote", "add", "origin", url, check=True, tries=1)
    got = git(d, "remote", "get-url", "origin", check=True, tries=1).stdout.strip()
    assert got == url, f"{d}: origin is {got}, not {url}"


def fetch_commit(d, sha):
    """The corrected fetch: one commit, depth 1, no blobs, always with a refspec."""
    assert re.fullmatch(r"[0-9a-f]{40}", sha), sha
    return git(d, "-c", "credential.helper=", "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", sha)


def dir_size(d):
    total = 0
    for base, _, files in os.walk(d):
        for f in files:
            try:
                total += os.lstat(os.path.join(base, f)).st_size
            except OSError:
                pass
    return total


class Gate:
    """The project's size gate: no fetch starts when the total plus a reserve per running fetch (the largest fetch so
    far, at least MIN_RESERVE) would pass `limit`."""

    def __init__(self, total, limit=LIMIT, jobs=1):
        self.total, self.limit, self.jobs, self.largest = total, limit, jobs, MIN_RESERVE
        self.stopped, self.lock = False, threading.Lock()

    def allow(self):
        with self.lock:
            if self.total + self.jobs * self.largest > self.limit:
                self.stopped = True
            return not self.stopped

    def add(self, delta):
        with self.lock:
            self.total += delta
            self.largest = max(self.largest, delta)
            if self.total > self.limit:
                self.stopped = True


def fetch_repo(repo, commits, gate, clones=CLONES, url=None):
    d = repo_dir(repo, clones)
    url = url or f"https://github.com/{repo}.git"
    rec = {"url": url, "commits": len(commits), "present_before": [], "fetched": [], "failed": [],
           "skipped_at_limit": [], "size_before": dir_size(d) if d.exists() else 0}
    init_clone(d, url)
    size = dir_size(d)
    gate.add(size - rec["size_before"])
    for sha in commits:
        if present(d, sha):
            rec["present_before"].append(sha)
            continue
        if not gate.allow():
            rec["skipped_at_limit"].append(sha)
            continue
        t0 = time.time()
        r = fetch_commit(d, sha)
        new = dir_size(d)
        gate.add(new - size)
        if r.returncode == 0 and present(d, sha) and has_tree(d, sha):
            rec["fetched"].append({"commit": sha, "bytes": new - size, "seconds": round(time.time() - t0, 1)})
        else:
            rec["failed"].append({"commit": sha, "rc": r.returncode, "bytes": new - size,
                                  "stderr_tail": tail(r.stderr) or "fetch exited 0 but the commit or its tree is absent"})
        size = new
    have = [c for c in commits if present(d, c)]
    rec["reachable_commits"] = (int(git(d, "rev-list", "--count", *have, tries=1).stdout.strip() or 0)
                                if have else 0)      # = len(have) when every fetch stayed depth 1
    rec["present_after"] = len(have)
    rec["size_after"] = dir_size(d)
    return rec


def cmd_fetch(args, out=OUT, clones=CLONES):
    with open(out / "idoft_rows.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(out / "idoft_twins.csv", encoding="utf-8", newline="") as f:
        twins = list(csv.DictReader(f))
    plan = fetch_plan(rows, twins)
    clones.mkdir(parents=True, exist_ok=True)
    before = dir_size(clones)
    gate = Gate(before, LIMIT, args.jobs)
    print(f"{len(plan)} repositories, {sum(map(len, plan.values()))} commits; {before / 1e6:.1f} MB before",
          flush=True)
    t0, started, done = time.time(), now(), []

    def one(item):
        repo, commits = item
        rec = fetch_repo(repo, commits, gate, clones)
        done.append(repo)
        print(f"[{len(done)}/{len(plan)}] {repo}: {len(rec['fetched'])} fetched, {len(rec['present_before'])} "
              f"present, {len(rec['failed'])} failed, {(rec['size_after'] - rec['size_before']) / 1e6:.1f} MB; "
              f"total {gate.total / 1e6:.1f} MB", flush=True)
        return repo, rec

    with ThreadPoolExecutor(args.jobs) as pool:
        repos = dict(pool.map(one, plan.items()))
    after = dir_size(clones)
    totals = {"repos": len(repos), "commits": sum(r["commits"] for r in repos.values()),
              "present_before": sum(len(r["present_before"]) for r in repos.values()),
              "fetched": sum(len(r["fetched"]) for r in repos.values()),
              "failed": sum(len(r["failed"]) for r in repos.values()),
              "skipped_at_limit": sum(len(r["skipped_at_limit"]) for r in repos.values()),
              "present_after": sum(r["present_after"] for r in repos.values()),
              "repos_with_failures": sorted(k for k, r in repos.items() if r["failed"]),
              "repos_not_depth_1": sorted(k for k, r in repos.items() if r["reachable_commits"] != r["present_after"]),
              "fetched_bytes": sum(f["bytes"] for r in repos.values() for f in r["fetched"])}
    path = out / "idoft_fetch.json"
    history = []
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        history = old.get("history", []) + [{k: old[k] for k in ("started", "finished", "totals", "total_bytes_before",
                                                                  "total_bytes_after", "stopped_at_limit")}]
    for t in history:
        t["totals"] = {k: v for k, v in t["totals"].items() if not isinstance(v, list)}
    res = {"started": started, "finished": now(), "seconds": round(time.time() - t0), "jobs": args.jobs,
           "limit_bytes": LIMIT, "stopped_at_limit": gate.stopped, "total_bytes_before": before,
           "total_bytes_after": after, "totals": totals, "history": history, "repos": repos}
    path.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("seconds", "stopped_at_limit", "total_bytes_before", "total_bytes_after",
                                          "totals")}, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("map")
    m.add_argument("--refresh", action="store_true", help="ask ls-remote again instead of using the cache")
    f = sub.add_parser("fetch")
    f.add_argument("--jobs", type=int, default=4, help="repositories fetched at once")
    args = p.parse_args(argv)
    {"map": cmd_map, "fetch": cmd_fetch}[args.cmd](args)


if __name__ == "__main__":
    main()
