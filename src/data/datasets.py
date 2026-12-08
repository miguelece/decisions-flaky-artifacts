"""Load and normalize the raw datasets into one record shape:

    {dataset, project, test_id, upstream_id, test_name, class_name, method_name, raw_code,
     label_binary, category}

`raw_code` is the upstream text, unchanged. Models never read it: they get
`src.data.inputs.model_input(record)`, which canonicalizes and strips comments and names.
`class_name` and `method_name` are the metadata names with SHA prefixes, `.N` copy suffixes and
IDoFT's `[non_flaky]` suffix removed.
"""
import json
import re
from pathlib import Path

import pandas as pd

FLAKEBENCH_CSV = "data/raw/flakebench/FlakyLens/FlakeBench/FlakeBench_dataset.csv"
IDOFT_CSV = "data/raw/idoft/FlakyXbert/src/dataset/IDoFT_data/Flakify_IDoFT_dataset.csv"
# ReproFlake's test methods, extracted by scripts/reproflake_tests.py; not upstream text.
REPROFLAKE_JSONL = "data/processed/reproflake/tests.jsonl"


def split_flakebench_name(test_name):
    """FlakeBench `test_name` -> (class_name or None, method_name).

    Most names are `Class.method`; a few carry a 40-hex SHA prefix, a `.2` copy suffix or a trailing
    dot (`<sha>.testBind.2`, `<sha>.testLookupBinding.2.`), and 61 have no class.
    """
    parts = [p for p in str(test_name).split(".") if p and not re.fullmatch(r"[0-9a-f]{40}|\d+", p)]
    return (parts[-2] if len(parts) > 1 else None), parts[-1]


def _text(x):
    return x if isinstance(x, str) else ""


def load_flakebench(path=FLAKEBENCH_CSV):
    df = pd.read_csv(path)
    # Upstream column names are swapped: `label` holds the category string, `category` the int 0-5.
    # Upstream `id` is not unique (66 ids are reused), so test_id is the row position.
    out = []
    for i, r in enumerate(df.itertuples(index=False)):
        cls, method = split_flakebench_name(r.test_name)
        out.append({"dataset": "flakebench", "project": r.project, "test_id": f"fb-{i:05d}",
                    "upstream_id": int(r.id), "test_name": r.test_name, "class_name": cls,
                    "method_name": method, "raw_code": _text(r.full_code),
                    "label_binary": int(r.label != "non-flaky"), "category": r.label})
    return out


def load_idoft(path=IDOFT_CSV):
    df = pd.read_csv(path)
    return [
        {"dataset": "idoft", "project": r.project, "test_id": f"idoft-{i:05d}", "upstream_id": r.test_case_name,
         "test_name": r.test_case_name, "class_name": r.class_name,
         "method_name": r.method_name.removesuffix("[non_flaky]"), "version": r.version,
         "raw_code": _text(r.full_code), "label_binary": int(r.flaky), "category": None}
        for i, r in enumerate(df.itertuples(index=False))
    ]


def load_reproflake(path=REPROFLAKE_JSONL):
    """ReproFlake's extracted tests. Every test is flaky; `category` is ID, OD, NIO or TD. `raw_code` is
    the method cut from the project source at the flaky commit, not an upstream snippet."""
    return [{**r, "label_binary": 1} for r in read_jsonl(path)]


def write_jsonl(records, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
