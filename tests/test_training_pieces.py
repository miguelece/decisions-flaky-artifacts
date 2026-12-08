import importlib.util
from pathlib import Path

import numpy as np
import pytest
import torch

from src.models import laya_rlcd as L
from src.models.codebert import FocalLoss
from src.models.systemone_client import p_flaky as api_p_flaky

ROOT = Path(__file__).resolve().parents[1]


def _load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- Laya: token-capped micro-batch pieces -------------------------------------------------

def _item(n):
    return {"ids": [0] * n}


def test_pieces_untouched_under_cap():
    chunk = [_item(100), _item(500), _item(300), _item(1000)]
    assert L._pieces(chunk, 8192) == [chunk]


def test_pieces_respect_cap_and_keep_every_item():
    chunk = [_item(100), _item(6900), _item(300), _item(3000)]
    pieces = L._pieces(chunk, 8192)
    assert all(len(p) * max(len(i["ids"]) for i in p) <= 8192 for p in pieces)
    assert sorted(len(i["ids"]) for p in pieces for i in p) == [100, 300, 3000, 6900]


# --- Laya: token-capped prediction batches (context-length comparison, 8,192 tokens) -------------------------------

def test_predict_batches_default_is_consecutive():
    items = [_item(n) for n in (5, 900, 7, 6900, 3)]
    assert L.predict_batches(items, batch_size=2) == [[0, 1], [2, 3], [4]]


def test_predict_batches_respect_both_caps_and_cover_every_item_once():
    lens = [100, 6900, 300, 3000, 50, 8000, 120, 640, 2048, 7]
    items = [_item(n) for n in lens]
    batches = L.predict_batches(items, batch_size=4, max_tokens=8192)
    assert sorted(i for b in batches for i in b) == list(range(len(lens)))
    assert all(len(b) <= 4 for b in batches)
    assert all(len(b) * max(lens[i] for i in b) <= 8192 for b in batches)


class _LengthHead(torch.nn.Module):
    """Logits from each row's unpadded length, so output order can be checked without the encoder."""

    def forward(self, ids, att, mpos, mask, qtype):
        n = att.sum(1).float()
        return torch.stack([n, -n], 1), None


def test_predict_logits_capped_keeps_input_order_and_values():
    lens = [40, 3, 900, 12, 700, 5, 2500]
    items = [{"ids": [1] * n, "markers": [0, 1], "qtype": 2, "target": [1.0, 0.0], "label": 0} for n in lens]
    plain = L.predict_logits(_LengthHead(), items, 0, torch.device("cpu"), batch_size=3)
    capped = L.predict_logits(_LengthHead(), items, 0, torch.device("cpu"), batch_size=3, max_tokens=1000)
    assert torch.equal(plain, capped)
    assert plain[:, 0].tolist() == [float(n) for n in lens]


# --- Laya: loss options with a stand-in model -----------------------------------------------

class _FixedHead(torch.nn.Module):
    """Returns given 2-option logits, so rlcd_loss can be tested without the 421M encoder."""

    def __init__(self, logits):
        super().__init__()
        self.logits = torch.nn.Parameter(torch.tensor(logits, dtype=torch.float32))

    def forward(self, ids, att, mpos, mask, qtype):
        return self.logits.to(ids.device), torch.zeros(len(ids), 2, device=ids.device)


def _batch(labels):
    items = [{"ids": [1, 2, 3], "markers": [0, 1], "qtype": 2, "target": [1.0 - y, float(y)], "label": y}
             for y in labels]
    return L.collate(items, pad_id=0)


@pytest.fixture
def device():
    if not torch.cuda.is_available():
        pytest.skip("rlcd_loss autocasts on CUDA")
    return torch.device("cuda")


def test_rl_weight_zero_disables_reinforce_term(device):
    model = _FixedHead([[2.0, -1.0], [0.5, 0.0]]).to(device)
    loss_rl, loss_ce, _ = L.rlcd_loss(model, _batch([1, 0]), sigma=0.4, device=device, rl_weight=0.0)
    assert loss_rl.item() == 0.0 and loss_ce.item() > 0


def test_class_weights_scale_each_items_ce(device):
    model = _FixedHead([[2.0, -1.0], [0.5, 0.0]]).to(device)
    torch.manual_seed(0)
    _, ce_plain, _ = L.rlcd_loss(model, _batch([1, 0]), 0.4, device)
    _, ce_ones, _ = L.rlcd_loss(model, _batch([1, 0]), 0.4, device, class_weights=[1.0, 1.0])
    _, ce_w, _ = L.rlcd_loss(model, _batch([1, 0]), 0.4, device, class_weights=[0.5, 10.0])
    logp = torch.log_softmax(torch.tensor([[2.0, -1.0], [0.5, 0.0]]), -1)
    expected = (-(10.0 * logp[0, 1]) - 0.5 * logp[1, 0]) / 2
    assert ce_ones.item() == pytest.approx(ce_plain.item())
    assert ce_w.item() == pytest.approx(expected.item(), rel=1e-4)


def test_logit_offset_shifts_ce_like_logit_adjustment(device):
    model = _FixedHead([[0.0, 0.0]]).to(device)
    off = [float(np.log(0.97)), float(np.log(0.03))]
    _, ce, _ = L.rlcd_loss(model, _batch([1]), 0.4, device, logit_offset=off)
    expected = -torch.log_softmax(torch.tensor(off), -1)[1]
    assert ce.item() == pytest.approx(expected.item(), rel=1e-4)


def test_rlcd_terms_defaults_reproduce_rlcd_loss(device):
    model = _FixedHead([[2.0, -1.0], [0.5, 0.0]]).to(device)
    torch.manual_seed(1)
    a = L.rlcd_loss(model, _batch([1, 0]), 0.4, device)
    torch.manual_seed(1)
    b = L.rlcd_terms(model, _batch([1, 0]), 0.4, device)
    assert a[0].item() == pytest.approx(b[0].item()) and a[1].item() == pytest.approx(b[1].item())
    stats = b[3]
    assert stats["n_flaky"] == 1 and 0 < stats["p_true_flaky"] < 1 and stats["adv_abs"] > 0


def test_adv_norm_none_keeps_the_raw_advantage_scale(device):
    # A confident, correct batch (P(true) about 0.95): small raw advantages that "global" rescales to unit
    # size. (Below a raw std of about 1e-6 the epsilon in std + 1e-6 stops the rescaling.)
    model = _FixedHead([[1.5, -1.5], [1.5, -1.5], [1.4, -1.4], [1.6, -1.6]]).to(device)
    torch.manual_seed(2)
    *_, s_global = L.rlcd_terms(model, _batch([0, 0, 0, 0]), 0.4, device, adv_norm="global")
    torch.manual_seed(2)
    *_, s_none = L.rlcd_terms(model, _batch([0, 0, 0, 0]), 0.4, device, adv_norm="none")
    assert s_global["adv_abs_before_norm"] < 0.1 and s_global["adv_abs"] > 0.5
    assert s_none["adv_abs"] == pytest.approx(s_none["adv_abs_before_norm"])
    with pytest.raises(ValueError):
        L.rlcd_terms(model, _batch([0]), 0.4, device, adv_norm="bogus")


def test_rl_class_weights_leave_ce_unchanged(device):
    model = _FixedHead([[2.0, -1.0], [0.5, 0.0]]).to(device)
    torch.manual_seed(3)
    rl_a, ce_a, *_ = L.rlcd_terms(model, _batch([1, 0]), 0.4, device)
    torch.manual_seed(3)
    rl_b, ce_b, *_ = L.rlcd_terms(model, _batch([1, 0]), 0.4, device, rl_class_weights=[0.5, 10.0])
    assert ce_a.item() == pytest.approx(ce_b.item()) and rl_a.item() != pytest.approx(rl_b.item())


def test_rlcd_diagnostics_accumulate_the_same_gradient_as_backward(device):
    diagnosis = _load_script("rlcd_diagnosis")
    logits = [[2.0, -1.0], [0.5, 0.0]]
    plain = _FixedHead(logits).to(device)
    torch.manual_seed(4)
    rl, ce, act, _ = L.rlcd_terms(plain, _batch([1, 0]), 0.4, device)
    (0.25 * (rl + ce)).backward()
    hooked = _FixedHead(logits).to(device)
    torch.manual_seed(4)
    rl, ce, act, stats = L.rlcd_terms(hooked, _batch([1, 0]), 0.4, device)
    diag = diagnosis.Diagnostics(hooked)
    params = [p for p in hooked.parameters() if p.requires_grad]
    assert diag(diagnosis.DIAG_EVERY, stats, rl, ce, params, 0.25) is True
    assert torch.allclose(hooked.logits.grad, plain.logits.grad, atol=1e-6)
    rec = diag.steps[-1]
    assert rec["grad_norm_rl"] > 0 and rec["grad_norm_ce"] > 0 and -1 <= rec["head_grad_cosine_rl_ce"] <= 1
    assert diag(diagnosis.DIAG_EVERY + 1, stats, rl, ce, params, 0.25) is False      # off-cycle: caller backpropagates


# --- CodeBERT focal loss ---------------------------------------------------------------------

def test_codebert_loss_weights_balanced_and_unweighted():
    from src.models.codebert import loss_weights
    y = np.array([0] * 97 + [1] * 3)
    assert loss_weights(y, 2, weighted=False).tolist() == [1.0, 1.0]
    assert loss_weights(y, 2, weighted=True).tolist() == pytest.approx([100 / 194, 100 / 6])


def test_focal_with_gamma_zero_is_mean_weighted_ce():
    logits, y = torch.tensor([[2.0, -1.0], [0.1, 0.4], [-1.0, 1.0]]), torch.tensor([0, 1, 1])
    w = torch.tensor([0.5, 10.0])
    per_item = torch.nn.functional.cross_entropy(logits, y, reduction="none", weight=w)
    assert FocalLoss(w, gamma=0.0)(logits, y).item() == pytest.approx(per_item.mean().item())
    assert FocalLoss(w, gamma=2.0)(logits, y).item() < per_item.mean().item()


# --- Pilot/report helpers ---------------------------------------------------------------------

def test_codebert_refuses_label_smoothing_with_focal_loss():
    from src.models.codebert import train
    with pytest.raises(ValueError, match="cross-entropy only"):
        train([], [], [], [], "cpu", loss="focal", label_smoothing=0.1)


@pytest.mark.parametrize("task", ["", "_sixway"])
def test_label_smoothing_configs_match_ce_but_for_epsilon(task):
    from src.pipeline import load_config
    ls, ce = load_config(ROOT / f"configs/codebert_ls{task}.yaml"), load_config(ROOT / f"configs/codebert_ce{task}.yaml")
    assert ls["codebert"].pop("label_smoothing") == 0.1 and "label_smoothing" not in ce["codebert"]
    assert ls["name"] == f"codebert_ls{task}"
    assert {k: v for k, v in ls.items() if k != "name"} == {k: v for k, v in ce.items() if k != "name"}


def test_six_way_to_binary_logits_preserves_p_flaky():
    pilot = _load_script("pilot")
    z = np.array([[1.0, 0.2, -0.5, 0.0, 0.3, -1.0], [-2.0, 1.0, 0.5, 0.0, 0.0, 0.0]])
    p6 = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    zb = pilot._binary_logits(z)
    pb = np.exp(zb[:, 1]) / np.exp(zb).sum(1)
    assert pb == pytest.approx(1 - p6[:, 0])


def test_prior_offset_rules():
    report = _load_script("pilot_report")
    assert report.prior_offset({}) is None
    off = report.prior_offset({"effective_train_prior": 0.5, "train_prior": 0.2})
    assert off == pytest.approx([0.0, np.log(0.2 / 0.8)])
    assert report.prior_offset({"logit_offset": [-0.1, -3.0]}) == pytest.approx([-0.1, -3.0])


def test_api_p_flaky_from_noul_and_choice():
    assert api_p_flaky({"type": "noul", "noul": 0.7}) == 0.7
    assert api_p_flaky({"type": "choice", "probabilities": {"non-flaky": 0.9, "time": 0.1}}) == pytest.approx(0.1)
