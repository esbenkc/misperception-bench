"""Prepare and run one v2.1 model on a fresh, dedicated L40S Pod. Dry run by default."""
import argparse
import hashlib
import json
import os
import subprocess
import tarfile
import tempfile
from pathlib import Path

import run_gguf as queue


JOBS = {"nemotron": "nemotron-3.5-bolt-e4b", "qwen4": "qwen4-35b-a3b"}
ARCHIVE = "llama-b13526-bin-ubuntu-cuda-13.5-x64.tar.gz"
DIGEST = "3f98962df6a029057dc85b3e231ffc951fdfa42959c2418bcd898f0c69834b23"
SERVER_DIGEST = "0c9b647f3971caa86f07378caab4073170e6b801b9a52bd7ae0a1c2a31f1d536"


def verify_file(path, digest):
    with path.open("rb") as src:
        queue.require(hashlib.file_digest(src, "sha256").hexdigest() == digest,
                      "Checksum failed for " + path.name)


def setup(model):
    queue.require(queue.BASE == Path("/workspace/misperception") and os.path.ismount("/workspace"),
                  "Expected a persistent workspace on the Pod")
    gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                                  text=True).splitlines()
    queue.require(len(gpu) == 1 and "L40S" in gpu[0], "Expected one L40S")
    dest = queue.BASE / "models"
    dest.mkdir(exist_ok=True)
    manifest = dest / "manifest.json"
    if manifest.exists():
        queue.require(json.loads(manifest.read_text()) == model["files"], "Different models already present")
    else:
        queue.require(not queue.OUT.exists(), "This worker needs a fresh Pod")
        with manifest.open("x") as stream:
            json.dump(model["files"], stream, indent=2)
    if not queue.SERVER.exists():
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / ARCHIVE
            url = "https://github.com/ggml-org/llama.cpp/releases/download/b13526/" + ARCHIVE
            subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(archive), url], check=True)
            verify_file(archive, DIGEST)
            with tarfile.open(archive) as tf:
                tf.extractall(queue.SERVER.parent.parent, filter="data")
    verify_file(queue.SERVER, SERVER_DIGEST)
    from huggingface_hub import hf_hub_download
    for f in model["files"]:
        queue.log("fetch", f["file"])
        path = Path(hf_hub_download(repo_id=f["repo"], revision=f["revision"], filename=f["file"],
                                    local_dir=str(dest), token=False))
        queue.require(path.stat().st_size == f["bytes"], "Unexpected size")
        verify_file(path, f["sha256"])
        queue.log("verified", path.name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("job", choices=JOBS)
    p.add_argument("--start", action="store_true")
    args = p.parse_args()
    name = JOBS[args.job]
    model = queue.model_for(name, json.loads((queue.ROOT / "models_gguf.json").read_text()))
    queue.log(name, sum(f["bytes"] for f in model["files"]), "bytes")
    for track in queue.TRACKS:
        cells, keys = queue.cells_for(model, track)
        queue.log(track, len(cells), "rows", len(keys), "calls")
    if args.start:
        setup(model)
        queue.MODELS = {name: queue.MODELS[name]}
        queue.main(["--start"])


if __name__ == "__main__":
    main()
