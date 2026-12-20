#!/usr/bin/env bash
# Run on a RunPod PyTorch Pod. Set up an isolated inference environment only.
set -euo pipefail
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
if ! mountpoint -q /workspace; then
    echo "Mount a persistent volume at /workspace before setup." >&2
    exit 1
fi
mkdir -p /workspace/misperception
df -h /workspace
python3 -c 'import sys; assert (3, 11) <= sys.version_info[:2] <= (3, 14), "Use Python 3.11 through 3.14"'
cd /workspace/misperception
if command -v uv >/dev/null; then
    uv venv --allow-existing --seed --python python3 .venv
else
    python3 -m venv .venv
fi
.venv/bin/python -m pip install --no-cache-dir 'vllm==0.35.0'
.venv/bin/python - <<'PY'
import torch, vllm
assert torch.cuda.is_available(), "No CUDA device visible"
print("vLLM", vllm.__version__, "PyTorch", torch.__version__, "CUDA", torch.version.cuda)
print(torch.cuda.get_device_name(), "BF16", torch.cuda.is_bf16_supported())
PY
.venv/bin/python -m pip freeze > environment.txt
