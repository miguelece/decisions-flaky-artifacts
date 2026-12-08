"""R's preparation (project decision, 2026-11-11, at A30's checkpoint): CodeBERT's Hub revision is pinned. Every CodeBERT
`from_pretrained` call passes `revision=MODEL_REVISION`, the pin is the cache's `refs/main` that every run read, and an
offline load resolves to that snapshot."""
import ast
import os
from pathlib import Path

import pytest

from src.models import codebert

ROOT = Path(__file__).resolve().parents[1]
LOADERS = (ROOT / "src/models/codebert.py", ROOT / "scripts/javadoc_truncation.py")
CACHE = Path.home() / ".cache/huggingface/hub/models--microsoft--codebert-base"


def test_pin_is_a_full_commit():
    assert len(codebert.MODEL_REVISION) == 40 and codebert.MODEL_REVISION.startswith("3b0952f")
    int(codebert.MODEL_REVISION, 16)


def _calls(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "from_pretrained":
            yield node


@pytest.mark.parametrize("path", LOADERS, ids=lambda p: p.name)
def test_every_load_passes_the_pin(path):
    calls = list(_calls(path))
    assert calls, path
    for c in calls:
        rev = [k for k in c.keywords if k.arg == "revision"]
        assert len(rev) == 1 and isinstance(rev[0].value, ast.Name) and rev[0].value.id == "MODEL_REVISION", \
            (path.name, c.lineno)


@pytest.mark.skipif(not CACHE.exists(), reason="no local CodeBERT cache")
def test_pin_is_the_cached_main():
    assert (CACHE / "refs/main").read_text().strip() == codebert.MODEL_REVISION
    assert (CACHE / "snapshots" / codebert.MODEL_REVISION).is_dir()


@pytest.mark.skipif(not CACHE.exists(), reason="no local CodeBERT cache")
def test_offline_load_resolves_to_the_pin(monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    path = snapshot_download(codebert.MODEL_ID, revision=codebert.MODEL_REVISION, local_files_only=True)
    assert Path(path).name == codebert.MODEL_REVISION and (Path(path) / "pytorch_model.bin").exists()
    tok = AutoTokenizer.from_pretrained(codebert.MODEL_ID, revision=codebert.MODEL_REVISION)
    assert tok("x", add_special_tokens=False)["input_ids"]
    assert os.environ["HF_HUB_OFFLINE"] == "1"
