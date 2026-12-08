"""IDoFT's pr-data matching, ls-remote answers, the override tables, the fetch plan and the
corrected depth-1 blobless fetch, on hand-made data and local git repositories (no network)."""
import importlib.util
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("context_idoft", ROOT / "scripts" / "context_idoft.py")
context_idoft = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(context_idoft)


def _entries(*specs):
    """pr-data entries from (sha, fq, repo, link) tuples; file lines start at 2."""
    return [{"line": i + 2, "url": f"https://github.com/{repo}", "sha": sha, "fq": fq, "module": f"mod-{i}",
             "category": "ID", "status": "Accepted", "link": link, "notes": "", "repo": repo}
            for i, (sha, fq, repo, link) in enumerate(specs)]


ENTRIES = _entries(
    ("s1", "p.A.t1", "o/r", "https://github.com/o/r/pull/5"),      # 0 exact (flaky row and its twin)
    ("s1", "p.A.t2[1]", "o/r", ""),                                 # 1 bracket retry
    ("s1", "p.A.caseTest", "o/r", ""),                              # 2 F1: same SHA, case differs
    ("s1", "q.B.t4", "o/r", ""),                                    # 3 F2: same SHA, package differs
    ("s2", "p.C.t5", "o/r", ""),                                    # 4 F3: same name, other SHA
    ("s4", "p.D.t6", "x/a", ""),                                    # 5,6 F3 in two repositories
    ("s5", "p.D.t6", "y/b", ""),
    ("s7", "k.K.t7", "intuit/karate", ""),                          # 7,8 one test, two repository URLs
    ("s7", "k.K.t7", "karatelabs/karate", "https://github.com/karatelabs/karate/pull/9"),
)


def _raw(i, sha, package, cls, method, project="r", flaky="1"):
    return {"test_id": f"idoft-{i:05d}", "project": project, "version": sha, "flaky": flaky,
            "package_name": package, "class_name": cls, "method_name": method}


RAW = [_raw(0, "s1", "p", "A", "t1"),
       _raw(1, "s1", "p", "A", "t1[non_flaky]", flaky="0"),
       _raw(2, "s1", "p", "A", "t2"),
       _raw(3, "s1", "p", "a", "casetest"),
       _raw(4, "s1", "p2", "B", "t4"),
       _raw(5, "s3", "p", "C", "t5"),
       _raw(6, "s9", "p", "D", "t6"),
       _raw(7, "s1", "p", "Z", "absent"),
       _raw(8, "s0", "p", "Z", "absent"),
       _raw(9, "s7", "k", "K", "t7", project="karate")]


def _rows(raw=RAW, entries=ENTRIES, kept=None):
    index = context_idoft.Index(entries)
    kept = {r["test_id"] for r in raw} if kept is None else kept
    rows = context_idoft.match_rows(raw, index, kept)
    return rows, index


def test_match_tiers_and_fallbacks():
    rows, _ = _rows()
    got = {r["test_id"]: (r["match_tier"], r["pr_rows"], r["fallback_tier"], r["fallback_pr_rows"],
                          r["unmatched_diagnostic"]) for r in rows}
    assert got == {
        "idoft-00000": ("exact", [0], "", [], ""),
        "idoft-00001": ("exact", [0], "", [], ""),                  # the [non_flaky] suffix is removed
        "idoft-00002": ("brackets_stripped", [1], "", [], ""),
        "idoft-00003": ("none", [], "F1_same_sha_case_insensitive", [2], ""),
        "idoft-00004": ("none", [], "F2_same_sha_class_method", [3], ""),
        "idoft-00005": ("none", [], "F3_same_fq_other_sha", [4], ""),
        "idoft-00006": ("none", [], "", [], "F3_same_fq_other_sha spans several repos"),
        "idoft-00007": ("none", [], "", [], "sha_present_test_absent"),
        "idoft-00008": ("none", [], "", [], "sha_absent_from_pr-data"),
        "idoft-00009": ("exact", [7, 8], "", [], ""),
    }
    assert rows[1]["fq_name"] == "p.A.t1" and context_idoft.strip_brackets("a.B.m(int)[2]") == "a.B.m"


def test_exact_is_tried_before_the_bracket_retry():
    entries = _entries(("s1", "p.A.t[1]", "o/r", ""), ("s1", "p.A.t", "o/r", ""))
    rows, _ = _rows([_raw(0, "s1", "p", "A", "t")], entries)
    assert (rows[0]["match_tier"], rows[0]["pr_rows"]) == ("exact", [1])


def test_repository_rules_in_order():
    raw = RAW + [_raw(10, "s0", "p", "Q", "q"),                                 # same project name as matched rows
                 _raw(11, "9c059ef8e574616ceac5595204273244e37fd6a5", "h", "H", "h", project="hudi"),
                 _raw(12, "s2", "x", "X", "x", project="nothing"),             # SHA known to pr-data only
                 _raw(13, "s0", "x", "X", "x", project="b")]                   # pr-data repo named like the project
    rows, index = _rows(raw)
    conflicts, applied = context_idoft.assign_repos(rows, index)
    context_idoft.finish_rows(rows, index)
    by = {r["test_id"]: r for r in rows}
    assert (by["idoft-00009"]["repo"], by["idoft-00009"]["repo_source"]) == ("karatelabs/karate",
                                                                            "pr-data match (several repo URLs)")
    assert by["idoft-00009"]["repo_github"] == "karatelabs/karate"
    assert (by["idoft-00010"]["repo"], by["idoft-00010"]["repo_source"]) == ("o/r", "same project name (matched row)")
    assert by["idoft-00005"]["repo_source"] == "same project name (matched row)"     # before its own fallback
    assert (by["idoft-00011"]["repo"], by["idoft-00011"]["repo_pr_data"]) == ("apache/hudi", "")
    assert by["idoft-00011"]["repo_source"] == "GitHub commit search by detection SHA"
    assert (by["idoft-00012"]["repo"], by["idoft-00012"]["repo_source"]) == ("o/r", "pr-data SHA Detected only")
    assert (by["idoft-00013"]["repo"], by["idoft-00013"]["repo_source"]) == ("y/b", "pr-data repo name = project name")
    assert applied == {"REPO_BY_COMMIT_SEARCH": ["idoft-00011"], "REPO_CORRECTION": []} and conflicts == {}
    assert by["idoft-00002"]["module_path"] == "mod-1" and by["idoft-00000"]["pr_data_lines"] == "2"


def test_fallback_entries_give_the_repository_when_no_matched_row_shares_the_project():
    rows, index = _rows([_raw(0, "s3", "p", "C", "t5", project="other")])
    context_idoft.assign_repos(rows, index)
    assert (rows[0]["repo"], rows[0]["repo_source"]) == ("o/r", "fallback match F3_same_fq_other_sha")


def test_repo_correction_replaces_a_wrong_same_project_name_repository():
    sha = "78b732900fb0be1eb04be2d3d64d205f1a611042"
    entries = _entries(("m1", "a.M.t", "alibaba/metrics", ""))
    raw = [_raw(0, "m1", "a", "M", "t", project="metrics"), _raw(1, sha, "com.yammer", "D", "t", project="metrics")]
    rows, index = _rows(raw, entries)
    _, applied = context_idoft.assign_repos(rows, index)
    assert rows[0]["repo"] == "alibaba/metrics"
    assert (rows[1]["repo_pr_data"], rows[1]["repo"]) == ("alibaba/metrics", "dropwizard/metrics")
    assert applied["REPO_CORRECTION"] == ["idoft-00001"]


def test_a_twin_sharing_its_flaky_rows_entry_gets_that_entrys_pr():
    rows, index = _rows()
    context_idoft.assign_repos(rows, index)
    context_idoft.finish_rows(rows, index)
    twins = context_idoft.build_twins(rows, [("idoft-00000", "idoft-00001")], index, {"idoft-00000"})
    t = twins[0]
    assert (t["entry_via"], t["same_entries"], t["entries"]) == ("primary", True, [0])
    assert (t["pr_owner"], t["pr_repo"], t["pr_number"], t["ls_repo"], t["reason"]) == ("o", "r", 5, "o/r", "")
    assert (t["flaky_kept"], t["fixed_kept"], t["both_kept"]) == (True, False, False)
    assert context_idoft.refs_needed(twins) == {"o/r": ["refs/pull/5/head", "refs/pull/5/merge"]}


def test_twin_entries_fall_back_and_report_missing_links():
    ra = {"pr_rows": [], "fallback_pr_rows": [4], "fallback_tier": "F3_same_fq_other_sha"}
    rb = {"pr_rows": [], "fallback_pr_rows": [], "fallback_tier": ""}
    assert context_idoft.twin_entries(ra, rb) == ([4], "fallback F3_same_fq_other_sha")
    assert context_idoft.twin_entries(rb, rb) == ([], "none")
    for ents, links, reason in (([], [], "no pr-data match"), ([1], [], "no PR link"),
                                ([1], ["https://github.com/o/r/issues/3"], "PR link not a GitHub pull URL"),
                                ([1], ["https://github.com/o/r/pull/3", "https://github.com/o/r/pull/4"],
                                 "several distinct PR links (no override)")):
        t = {"flaky_test_id": "idoft-00000", "fixed_test_id": "idoft-00001", "entries": ents}
        context_idoft.pick_pr(t, links)
        assert (t["reason"], t["ls_repo"]) == (reason, ""), links


def test_github_url_parsing():
    assert context_idoft.gh_repo("https://github.com/a/b") == "a/b"
    assert context_idoft.gh_repo(" https://github.com/a/b.git ") == "a/b"
    assert context_idoft.gh_repo("https://github.com/a/b/") == "a/b"
    assert context_idoft.gh_repo("http://github.com/A-1/b.c") == "A-1/b.c"
    for bad in ("https://gitlab.com/a/b", "https://github.com/a/b/tree/x", "https://github.com/a", ""):
        assert context_idoft.gh_repo(bad) is None, bad
    m = context_idoft.PULL.match("https://github.com/o/r/pull/12/")
    assert m and m.groups() == ("o", "r", "12") and not context_idoft.PULL.match("https://github.com/o/r/pull/12/files")


def test_ls_remote_output_parsing_and_cache(tmp_path):
    text = ("c87ea0c63210655f8d99f4ed190455aee293c472\trefs/pull/690/head\n"
            "1111111111111111111111111111111111111111\trefs/pull/690/merge\n\n")
    assert context_idoft.parse_ls_remote(text) == {"refs/pull/690/head": "c87ea0c63210655f8d99f4ed190455aee293c472",
                                        "refs/pull/690/merge": "1111111111111111111111111111111111111111"}
    calls = []
    answers_of = {"ok/r": {"rc": 0, "gone": False, "refs": context_idoft.parse_ls_remote(text)},
                  "gone/r": {"rc": 128, "gone": True, "refs": {}},
                  "net/r": {"rc": 128, "gone": False, "refs": {}, "stderr": "Could not resolve host: github.com"}}

    def query(repo, refs):
        calls.append(repo)
        return {"refs_asked": sorted(refs), **answers_of[repo]}

    need = {r: ["refs/pull/690/head", "refs/pull/690/merge"] for r in answers_of}
    cache = tmp_path / "ls_remote.json"
    answers, stats = context_idoft.ls_remote_all(need, cache, query=query)
    assert sorted(calls) == sorted(answers_of) and stats == {"repos": 3, "queried": 3, "from_cache": 0}
    assert sorted(json.loads(cache.read_text(encoding="utf-8"))) == ["gone/r", "ok/r"]    # no network failure
    calls.clear()
    answers, stats = context_idoft.ls_remote_all(need, cache, query=query)
    assert calls == ["net/r"] and stats["from_cache"] == 2 and answers["net/r"]["rc"] == 128
    calls.clear()
    context_idoft.ls_remote_all({"ok/r": need["ok/r"] + ["refs/pull/1/head"]}, cache, query=query)
    assert calls == ["ok/r"]                                    # a ref the cached query did not ask for
    calls.clear()
    context_idoft.ls_remote_all({"ok/r": ["refs/pull/690/head"]}, cache, query=query, refresh=True)
    assert calls == ["ok/r"]


def test_set_fix_commits_head_merge_gone_and_missing():
    twins = [{"ls_repo": "Apache/Struts", "pr_number": 1, "reason": "", "entry_via": "primary", "fix_commit": "",
              "fix_repo": "", "merge_ref": ""},
             {"ls_repo": "gone/r", "pr_number": 2, "reason": "", "entry_via": "primary", "fix_commit": "",
              "fix_repo": "", "merge_ref": ""},
             {"ls_repo": "Apache/Struts", "pr_number": 3, "reason": "", "entry_via": "fallback F1", "fix_commit": "",
              "fix_repo": "", "merge_ref": ""},
             {"ls_repo": "", "pr_number": "", "reason": "no PR link", "entry_via": "primary", "fix_commit": "",
              "fix_repo": "", "merge_ref": ""}]
    answers = {"Apache/Struts": {"rc": 0, "gone": False, "refs": {"refs/pull/1/head": "a" * 40,
                                                                    "refs/pull/1/merge": "b" * 40}},
               "gone/r": {"rc": 128, "gone": True, "refs": {}}}
    context_idoft.set_fix_commits(twins, answers)
    assert (twins[0]["fix_commit"], twins[0]["merge_ref"], twins[0]["fix_repo"]) == ("a" * 40, "b" * 40, "apache/struts")
    assert twins[0]["recovered"] and twins[0]["recovered_strict"]
    assert twins[1]["reason"].startswith("repository gone") and not twins[1]["recovered"]
    assert twins[2]["reason"] == "ref missing" and not twins[2]["recovered"]
    assert twins[3]["reason"] == "no PR link" and not twins[3]["recovered"]


def test_override_tables():
    for fixed, (flaky, cands, chosen, evidence) in context_idoft.PR_CHOICE.items():
        assert chosen in cands and len(cands) == 2 and evidence
        t = {"flaky_test_id": flaky, "fixed_test_id": fixed, "entries": [0]}
        context_idoft.pick_pr(t, [f"https://github.com/pholser/junit-quickcheck/pull/{n}" for n in cands])
        assert (t["pr_number"], t["ls_repo"], t["reason"]) == (chosen, "pholser/junit-quickcheck", "")
        assert t["override"].startswith(f"PR_CHOICE: #{chosen}")
        t = {"flaky_test_id": flaky, "fixed_test_id": fixed, "entries": [0]}       # other candidates: no override
        context_idoft.pick_pr(t, [f"https://github.com/pholser/junit-quickcheck/pull/{n}" for n in (cands[0], 999)])
        assert t["reason"] == "several distinct PR links (no override)" and t["pr_number"] == ""
    assert {k: v[2] for k, v in context_idoft.PR_CHOICE.items()} == {"idoft-03617": 357, "idoft-03618": 357, "idoft-03642": 361}
    t = {"flaky_test_id": "idoft-01936", "fixed_test_id": "idoft-03538", "entries": [0]}
    context_idoft.pick_pr(t, ["https://github.com/kiegroup/optaplanner/pull/690"])
    assert (t["pr_number"], t["ls_repo"]) == (690, "apache/incubator-kie-optaplanner") and "SUCCESSOR" in t["override"]
    assert context_idoft.canon("intuit/karate") == context_idoft.canon("karatelabs/karate") == "karatelabs/karate"
    assert context_idoft.canon("Apache/Struts") == context_idoft.canon("apache/struts") == "apache/struts"
    assert context_idoft.canon("dromara/hutool") == context_idoft.canon("looly/hutool") == "chinabugotech/hutool"
    assert context_idoft.canon("o/unknown") == "o/unknown" and context_idoft.canon("") == ""
    assert context_idoft.gone("Spinn3r/Noxy") and not context_idoft.gone("o/r") and not context_idoft.gone("")
    assert not set(context_idoft.RENAMED_CI) & context_idoft.GONE_CI


def test_fetch_plan_pairs():
    rows = [{"repo_github": "o/r", "version": "c1", "kept_in_folds": "True", "repo_status": "ok"},
            {"repo_github": "o/r", "version": "c1", "kept_in_folds": "True", "repo_status": "ok"},   # same pair
            {"repo_github": "O/R", "version": "c2", "kept_in_folds": True, "repo_status": "ok"},     # letter case
            {"repo_github": "o/r", "version": "c3", "kept_in_folds": "False", "repo_status": "ok"},  # not kept
            {"repo_github": "", "version": "c4", "kept_in_folds": "True", "repo_status": "gone"},
            {"repo_github": "", "version": "c5", "kept_in_folds": "True", "repo_status": "none"}]
    twins = [{"fix_repo": "o/r", "fix_commit": "f1", "recovered": "True"},
             {"fix_repo": "x/y", "fix_commit": "f2", "recovered": "True"},
             {"fix_repo": "", "fix_commit": "", "recovered": "False"}]
    assert context_idoft.fetch_plan(rows, twins) == {"O/R": ["c1", "c2", "f1"], "x/y": ["f2"]}
    assert context_idoft.repo_dir("o/r", Path("/c")) == Path("/c/o__r")


def _git(d, *args):
    return subprocess.run(["git", "-C", str(d), *args], check=True, capture_output=True, text=True).stdout.strip()


def _source(tmp_path, n=3):
    src = tmp_path / "src"
    src.mkdir()
    _git(src, "init", "-q")
    for i in range(1, n + 1):
        (src / f"f{i}.txt").write_text(f"v{i}\n", encoding="utf-8")
        _git(src, "add", ".")
        _git(src, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", f"c{i}")
    _git(src, "config", "uploadpack.allowFilter", "true")
    _git(src, "config", "uploadpack.allowAnySHA1InWant", "true")
    return src, [_git(src, "rev-parse", f"HEAD~{n - i}") for i in range(1, n + 1)]


def test_presence_check_on_a_local_repository(tmp_path):
    src, (c1,) = _source(tmp_path, 1)
    assert context_idoft.GIT_ENV["GIT_NO_LAZY_FETCH"] == "1"
    assert context_idoft.present(src, c1) and context_idoft.has_tree(src, c1)
    assert not context_idoft.present(src, "0" * 40) and not context_idoft.present(tmp_path / "nowhere", c1)


def test_corrected_fetch_is_depth_1_blobless_and_its_check_fetches_nothing(tmp_path):
    src, (c1, c2, c3) = _source(tmp_path)
    url = f"file://{src}"
    d = tmp_path / "clones" / "o__r"
    context_idoft.init_clone(d, url)
    assert not context_idoft.present(d, c1)
    assert context_idoft.fetch_commit(d, c1).returncode == 0
    no_lazy = {**os.environ, "GIT_NO_LAZY_FETCH": "1"}
    absent = lambda obj: subprocess.run(["git", "-C", str(d), "cat-file", "-e", obj], env=no_lazy,
                                        capture_output=True).returncode != 0
    assert context_idoft.present(d, c1) and context_idoft.has_tree(d, c1) and absent(f"{c1}:f1.txt")       # trees, no blobs
    assert _git(d, "rev-list", "--count", c1) == "1" and _git(d, "config", "remote.origin.promisor") == "true"
    assert not context_idoft.present(d, c3) and absent(c3) and absent(c2)                       # the check fetched nothing
    lazy = {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}
    subprocess.run(["git", "-C", str(d), "cat-file", "-e", f"{c3}^{{commit}}"], env=lazy, capture_output=True)
    assert not absent(c2)                     # the old plain check lazily fetched c3 with its history (c2)


def test_fetch_repo_skips_present_commits_and_stops_at_the_gate(tmp_path):
    src, (c1, c2, c3) = _source(tmp_path)
    url, clones = f"file://{src}", tmp_path / "clones"
    rec = context_idoft.fetch_repo("o/r", [c1, c3], context_idoft.Gate(0, 10 ** 9), clones, url)
    assert [f["commit"] for f in rec["fetched"]] == [c1, c3] and not rec["failed"]
    assert (rec["present_after"], rec["reachable_commits"]) == (2, 2)                # depth 1 held: c2 absent
    assert rec["size_after"] > rec["size_before"] == 0
    rec = context_idoft.fetch_repo("o/r", [c1, c3], context_idoft.Gate(0, 10 ** 9), clones, url)
    assert rec["present_before"] == [c1, c3] and not rec["fetched"]
    rec = context_idoft.fetch_repo("o/r", [c1, c2], context_idoft.Gate(0, 10), clones, url)                # over the limit
    assert rec["present_before"] == [c1] and rec["skipped_at_limit"] == [c2] and not rec["fetched"]
    rec = context_idoft.fetch_repo("o/r", ["f" * 40], context_idoft.Gate(0, 10 ** 9), clones, url)         # not in the source
    assert rec["failed"] and rec["failed"][0]["commit"] == "f" * 40 and rec["failed"][0]["stderr_tail"]


def test_gate_reserves_room_for_each_running_fetch():
    g = context_idoft.Gate(0, 10 ** 9, jobs=2)
    assert g.allow()
    g.add(400_000_000)
    assert not g.allow() and g.stopped             # 0.4 GB + 2 x 0.4 GB reserve > 1 GB
    g = context_idoft.Gate(0, 10 ** 9, jobs=1)
    g.add(1_100_000_000)
    assert g.stopped
