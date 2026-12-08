"""pytest plugin that applies one mutation while modules load.

Loaded by `test_mutants.py` in a child pytest (`-p mutant_plugin`) with `MUTANT_SPEC` set to
{"path": file relative to the repository root, "edits": [[old, new], ...]}. Every import of that file
(`import src...` or a script loaded by path) compiles the edited source instead; the file on disk is never
touched, and nothing is written to the bytecode cache. Each `old` must occur exactly once when applied.
"""
import importlib.machinery
import json
import os
from pathlib import Path


def mutated_source(source, edits):
    for old, new in edits:
        if source.count(old) != 1:
            raise ValueError(f"mutation text occurs {source.count(old)} times, not once: {old!r}")
        source = source.replace(old, new)
    return source


_SPEC = json.loads(os.environ["MUTANT_SPEC"]) if "MUTANT_SPEC" in os.environ else None
if _SPEC is not None:
    _TARGET = (Path.cwd() / _SPEC["path"]).resolve()
    _get_code = importlib.machinery.SourceFileLoader.get_code

    def get_code(self, fullname):
        if Path(self.path).resolve() == _TARGET:
            source = Path(self.path).read_text(encoding="utf-8")
            return compile(mutated_source(source, _SPEC["edits"]), self.path, "exec", dont_inherit=True)
        return _get_code(self, fullname)

    importlib.machinery.SourceFileLoader.get_code = get_code
