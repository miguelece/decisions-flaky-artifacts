"""Final-report X2 and X3: hosted calls under one $5 cap (results/extensions/PREREG.md §6).

`Harness` counts spend per output folder, so the cap of a new folder is what is left of $5 after every other folder of
this work (the smoke tests `results/hosted_smoke/smoke_x_*` and everything under `results/extensions/`). Raw answers are never public:
the curation leaves out every `.jsonl`."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.systemone import Harness

CAP = 5.0
X = ROOT / "results" / "extensions"
SMOKE = ROOT / "results" / "hosted_smoke"


def spent(folders=None):
    """USD over every answer file of this work, or over `folders`."""
    if folders is None:
        folders = [d for d in SMOKE.glob("smoke_x_*")] + [X]
    total = 0.0
    for d in folders:
        for p in sorted(Path(d).rglob("*.jsonl")):
            if p.name != "failures.jsonl":
                with open(p, encoding="utf-8") as f:
                    total += sum(json.loads(l)["cost_usd"] for l in f if l.strip())
    return total


def harness(out):
    """A Harness for `out` whose cap is what is left of $5."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    others = spent() - spent([out])
    if others >= CAP:
        raise SystemExit(f"${others:.2f} of ${CAP:.2f} already spent: stop and ask for approval")
    return Harness(out, spend_cap=CAP - others, env=ROOT / ".env")


if __name__ == "__main__":
    print(f"${spent():.4f} of ${CAP:.2f}")
