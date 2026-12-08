"""Kev-4B's tables beside RLCD Laya-512, from runs scored by `scripts/kev_metrics.py`.

The three Laya sweep tables (`scripts/laya_sweeps.py`: FlakeBench detection, FlakeBench six-way, IDoFT `_xfb` detection;
Platt / BCTS refitted per fold on validation ids only, raw AUPRC with a project interval, vs both length baselines,
Brier skill and resolution, six-way category metrics) for `kev4b` and `laya512_rlcd_advnone`, with Kev minus Laya on
the same seed and tests (reported only). No original-run reference rows. Seeds without four finished folds are listed and
skipped, so the script runs after each per-seed block (project decision, 2026-10-17).

    python scripts/kev_tables.py          # writes results/kev/kev_tables.{json,md}
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("laya_sweeps", ROOT / "scripts" / "laya_sweeps.py")
laya_sweeps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(laya_sweeps)

OUT = ROOT / "results" / "kev"
MODELS = ("kev4b", "laya512_rlcd_advnone")


def main(models=MODELS, seeds=laya_sweeps.SEEDS, tables=laya_sweeps.TABLES):
    return laya_sweeps.main(models=models, seeds=seeds, tables=tables, reference={}, out_dir=OUT, stem="kev_tables",
                   title="Kev-4B beside RLCD Laya-512",
                   diff_label="Kev-4B minus RLCD Laya-512")


if __name__ == "__main__":
    main()
