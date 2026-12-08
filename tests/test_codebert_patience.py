"""CodeBERT patience check: replaying early stopping on a saved history."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("codebert_patience", ROOT / "scripts" / "codebert_patience.py")
patience = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(patience)


def _hist(losses):
    return [{"epoch": i + 1, "val_loss": v} for i, v in enumerate(losses)]


def test_restored_epoch_by_hand():
    # Best at 2; epochs 3-7 (five) are worse, so patience 5 stops at 7 and restores 2; a new best at 8 is
    # reached only with longer patience.
    h = _hist([0.5, 0.4, 0.45, 0.46, 0.47, 0.48, 0.49, 0.3, 0.6])
    assert patience.restored_epoch(h, 5) == 2
    assert patience.restored_epoch(h, 6) == 8
    assert patience.restored_epoch(h, 20) == 8
    assert patience.restored_epoch(_hist([0.5, 0.4]), 5) == 2          # ran out of epochs before stopping
