"""Write-up R: after `reproduce_final.sh --full` reruns the upstream chain, compare every changed file under results/
with its committed version, ignoring only run timestamps and wall times (F7's and J's `"generated"`, C1's
`"runtime_s"`, and the Markdown lines that print them). A file that differs only there is restored to its committed
bytes, so the final layer reads the committed inputs and the closing byte-identical check is meaningful; any other
difference, or a new file, is listed and the script exits 1.

    python scripts/volatile_outputs.py          # run from the repository root; uses git
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOLATILE_KEYS = {"generated", "runtime_s"}
VOLATILE_LINES = (re.compile(r"\b20\d\d-\d\d-\d\d[ T]\d\d:\d\d\b"),            # a run's date and time
                  re.compile(r"^- Runtime [\d.]+ min on \d+ processes\.$"))     # C1's wall time


def drop_keys(o):
    if isinstance(o, dict):
        return {k: drop_keys(v) for k, v in o.items() if k not in VOLATILE_KEYS}
    if isinstance(o, list):
        return [drop_keys(v) for v in o]
    return o


def drop_lines(text):
    return [l for l in text.splitlines() if not any(rx.search(l) for rx in VOLATILE_LINES)]


def same_but_volatile(path, old, new):
    """True when the two versions of `path` differ only in volatile fields (bytes in, as git stores them)."""
    if old == new:
        return True
    if path.endswith(".json"):
        try:
            return drop_keys(json.loads(old)) == drop_keys(json.loads(new))
        except ValueError:
            return False
    if path.endswith(".md"):
        return drop_lines(old.decode("utf-8")) == drop_lines(new.decode("utf-8"))
    return False


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def changed():
    """(modified, new) paths under results/, the timing file excepted."""
    out = git("status", "--porcelain", "--untracked-files=all", "--", "results", ":!results/final/reproduce")
    mod, new = [], []
    for line in out.decode().splitlines():
        code, path = line[:2], line[3:]
        (new if code == "??" else mod).append(path)
    return mod, new


def main():
    mod, new = changed()
    restored, real = [], []
    for p in mod:
        if same_but_volatile(p, git("show", f"HEAD:{p}"), (ROOT / p).read_bytes()):
            git("checkout", "--", p)
            restored.append(p)
        else:
            real.append(p)
    print(f"restored (timestamps only): {len(restored)}")
    for p in restored:
        print("  ", p)
    if real or new:
        print("DIFFERENT from the commit:" if real else "", *real, sep="\n  ")
        print("NEW:" if new else "", *new, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
