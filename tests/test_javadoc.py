"""The Javadoc helpers and the kept-vs-stripped comparison on stand-in runs (no GPU)."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from src.data.datasets import IDOFT_CSV

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def test_javadoc_line_and_flakiness_words():
    from javadoc_compare import FLAKY_WORDS
    from javadoc_truncation import javadoc_line
    assert javadoc_line("/** Checks the cache. */\n@Test\npublic void m() {}") == "/** Checks the cache. */"
    assert javadoc_line("@Test\npublic void m() {}") is None
    assert FLAKY_WORDS.search("/** Fails intermittently on CI */")
    assert FLAKY_WORDS.search("/** Avoid a RACE here */")
    assert not FLAKY_WORDS.search("/** Tracer sleepy timings */")       # whole words only


@pytest.mark.skipif(not Path(IDOFT_CSV).exists(), reason="data/raw absent")
def test_compare_on_stand_in_runs(tmp_path, monkeypatch):
    import detection_stage1
    import javadoc_compare
    from src.pipeline import fold_splits, write_predictions
    monkeypatch.setattr(detection_stage1, "RUNS", tmp_path)
    monkeypatch.setattr(javadoc_compare, "OUT", tmp_path / "javadoc")
    monkeypatch.setattr(javadoc_compare, "MODELS", ("stand_in",))
    rng = np.random.default_rng(0)
    for k in range(1, 5):
        s = fold_splits(k, "idoft")
        for arm, signal in (("stand_in_idoft", 1.0), ("stand_in_idoft_comments", 3.0)):   # kept arm has more signal
            d = tmp_path / arm / f"fold{k}_seed42"
            d.mkdir(parents=True)
            for split in ("val", "test"):
                y = np.array([r["label_binary"] for r in s[split]])
                z = np.stack([np.zeros(len(y)), rng.normal(0, 1, len(y)) + signal * y], axis=1)
                write_predictions(d / f"predictions_{split}.jsonl", s[split], z, [False] * len(y), k, 42, "binary")
    javadoc_compare.main()
    out = json.loads((tmp_path / "javadoc" / "kept_vs_stripped.json").read_text(encoding="utf-8"))
    assert out["javadoc"]["tests"] == 325 and out["javadoc"]["flaky"] == 303
    m = out["models"]["stand_in"]
    assert m["all"]["n"] == 3693 and m["javadoc"]["n"] == 325
    assert m["all"]["auprc_raw"]["difference"]["lo"] > 0
    assert m["all"]["brier_skill_platt"]["difference"]["point"] > 0
