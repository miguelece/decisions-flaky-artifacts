"""Sanity check: confirm PyTorch sees the GPU and can run a bf16 matmul."""
import os
import time

os.environ.setdefault("USE_TF", "0")

import torch


def main():
    print(f"torch          {torch.__version__}")
    print(f"CUDA (build)   {torch.version.cuda}")
    print(f"cuDNN          {torch.backends.cudnn.version()}")
    print(f"CUDA available {torch.cuda.is_available()}")
    if not torch.cuda.is_available():
        raise SystemExit("FAIL: CUDA not available")

    props = torch.cuda.get_device_properties(0)
    print(f"GPU            {props.name}")
    print(f"Compute cap.   {props.major}.{props.minor}")
    print(f"Total memory   {props.total_memory / 2**30:.2f} GiB")
    print(f"bf16 supported {torch.cuda.is_bf16_supported()}")

    a = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
    b = torch.randn(4096, 4096, device="cuda", dtype=torch.bfloat16)
    torch.matmul(a, b)  # warm-up
    torch.cuda.synchronize()

    n = 20
    t0 = time.perf_counter()
    for _ in range(n):
        c = torch.matmul(a, b)
    torch.cuda.synchronize()
    dt = (time.perf_counter() - t0) / n

    ref = (a[:64].float() @ b.float()[:, :64])
    err = (c[:64, :64].float() - ref).abs().max().item()
    tflops = 2 * 4096**3 / dt / 1e12
    print(f"bf16 matmul    4096x4096 OK, {dt * 1e3:.2f} ms/iter, ~{tflops:.1f} TFLOPS, max abs err vs fp32 {err:.3f}")
    print("PASS")


if __name__ == "__main__":
    main()
