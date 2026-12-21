"""Run one partition of the v3 additions on a provisioned RunPod worker."""
import argparse
import csv
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import time

import run_gguf as q
import metrics_v3

PARTS = {"primary": ["sea-lion-v5-9b", "lfm2.5-24b-a2b"],
         "nemotron": ["nemotron-3.5-bolt-e4b"], "qwen4": ["qwen4-35b-a3b"],
         "gpt": ["gpt-oss-20b"]}
TRACKS = {"numeric": (22040, 22040), "categorical": (21240, 11120)}


def configure(part):
    q.PORT = 18082 if part == "gpt" else 18080
    q.providers.POD_URL = f"http://127.0.0.1:{q.PORT}/v1"
    q.VERSION, q.TRACKS = "v3", TRACKS
    q.OUT = q.BASE / "runs/v3-gguf" / part
    q.MODELS["gpt-oss-20b"] = ("ggml-org/gpt-oss-20b-GGUF", 1., 1., 24)
    manifest = json.loads((q.ROOT / "models_gguf.json").read_text())
    models = [q.model_for(n, manifest) for n in PARTS[part]]
    for m in models:
        m["context"] = 2048
        if part == "gpt":
            m.update(dtype="MXFP4", max_tokens=512, thinking_kwargs='{"reasoning_effort":"low"}')
    return models


def report(models):
    paths = [q.OUT / (m["model_id"] + "-" + t + ".jsonl.gz") for m in models for t in TRACKS]
    for path in paths:
        track = path.name.removesuffix(".jsonl.gz").rsplit("-", 1)[1]
        keys = set()
        with gzip.open(path, "rt") as stream:
            for r in map(json.loads, stream):
                assert r["settings"]["seed"] == 1000 + r["sample_idx"]
                assert r["replayed_from_cache"] == (r["cache_key"] in keys)
                assert r["analysis_included"] == (r["reference_kind"] != "Proxy")
                keys.add(r["cache_key"])
        q.require(len(keys) == TRACKS[track][1], "Incorrect distinct call count")
    detail, summary = metrics_v3.scores(metrics_v3.read(paths))
    q.require(len(detail) == 36 * 4 * len(models), "Missing question scores")
    for filename, rows in (("by_question.csv", detail), ("summary.csv", summary)):
        dest = q.OUT / filename
        with dest.open("w", newline="") as out:
            w = csv.DictWriter(out, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        paths.append(dest)
    paths.append(q.OUT / "settings.json")
    temp = q.OUT / "SHA256SUMS.tmp"
    temp.write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n" for p in paths))
    temp.replace(q.OUT / "SHA256SUMS")
    q.log("VERIFIED", len(detail), "question/prompt scores", sum(r["parsed"] for r in detail), "valid samples")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("--start", action="store_true")
    args = parser.parse_args()
    models = configure(args.part)
    if not args.start:
        for m in models:
            for t in TRACKS:
                cells, keys = q.cells_for(m, t)
                q.log(m["model_id"], t, len(cells), len(keys), "max chars", max(len(c["prompt_text"]) for c in cells))
        return
    q.require(q.BASE == Path("/workspace/misperception") and os.path.ismount("/workspace"), "Wrong workspace")
    os.umask(0o077)
    q.OUT.mkdir(exist_ok=True, parents=True)
    lockname = "v3-gpt.lock" if args.part == "gpt" else "job.lock"
    with (q.OUT / "worker.lock").open("a") as worker, (q.BASE / lockname).open("a") as device:
        fcntl.flock(worker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (q.OUT / "SHA256SUMS").exists():
            q.log("Already complete")
            return
        q.log("QUEUED", args.part, "waiting for v2.1 verification")
        deadline = time.monotonic() + 4 * 3600
        while not (q.BASE / "runs/v2.1-gguf/REPORTS.sha256").is_file():
            q.require(time.monotonic() < deadline, "Check v2.1 postprocessing")
            time.sleep(10)
        fcntl.flock(device, fcntl.LOCK_EX)
        config = dict(version="v3", models=models, tracks=TRACKS, engine=q.ENGINE, samples=5,
                      manifest=json.loads((q.ROOT / "results/local/v3/manifest.json").read_text()))
        settings = q.OUT / "settings.json"
        if settings.exists():
            q.require(json.loads(settings.read_text()) == json.loads(json.dumps(config)), "Incompatible checkpoint settings")
        else:
            settings.write_text(json.dumps(config, indent=2))
        for m in models:
            q.log("START", m["model_id"])
            q.process(m, True)
            q.process(m, False)
        report(models)


if __name__ == "__main__":
    main()
