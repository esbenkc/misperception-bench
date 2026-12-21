"""Print the pinned vLLM launch command for one Pod. No connections or model calls."""
import argparse
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import providers
from run import load_models


def command(model):
    flags = ["vllm", "serve", model["repo"], "--revision", model["revision"],
             "--tokenizer-revision", model["revision"], "--served-model-name", providers.pod_alias(model),
             "--host", "127.0.0.1", "--port", "18080", "--dtype", model["dtype"],
             "--max-model-len", "4096", "--max-num-seqs", "16", "--generation-config", "vllm",
             "--gpu-memory-utilization", "0.88"]
    return shlex.join(flags)


if __name__ == "__main__":
    models = {m["model_id"]: m for m in load_models(ROOT / "models_runpod.yaml")}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=models)
    args = parser.parse_args()
    print(command(models[args.model]))
