"""Run kev.train with the Qwen backbone loaded in 4-bit (QLoRA-style).

kev.train has no quantization option, so this patches the backbone loader in kev.model to pass a
bitsandbytes NF4 config (bf16 compute), then hands the command line to kev.train unchanged. The LoRA
adapter and pointer head stay in bf16/fp32 as kev.train builds them.

Run inside the `kev` venv from the kev repo root:
    python /path/to/kev_train_4bit.py --base Qwen/Qwen3.5-4B-Base ... (any kev.train arguments)
"""
import sys

import torch
from transformers import BitsAndBytesConfig

import kev.model
import kev.train

NF4 = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)

_orig = kev.model.AutoModelForCausalLM.from_pretrained


def _from_pretrained_4bit(name, *args, **kw):
    kw["quantization_config"] = NF4
    kw["dtype"] = torch.bfloat16          # non-quantized modules (norms, embeddings) in bf16
    kw["device_map"] = {"": 0}
    return _orig(name, *args, **kw)


kev.model.AutoModelForCausalLM.from_pretrained = _from_pretrained_4bit

if __name__ == "__main__":
    sys.argv[0] = "kev.train"
    kev.train.main()
