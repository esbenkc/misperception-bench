"""Run on a prepared L40S pod, keeping the inference server on loopback."""

import fcntl
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from worker import run, LOCAL

BASE = Path("/workspace/misperception")
HERE = Path(__file__).resolve().parent
SERVER = BASE / "tools/b13526/llama-b13526/llama-server"
lock = (HERE / "worker.lock").open("a")
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
mode = sys.argv[1]
assert mode in ("pilot", "full")
for model in sys.argv[2:]:
    assert model in LOCAL
    prefix = {
        "gpt-oss-20b": "gpt-oss",
        "lfm2.5-24b-a2b": "LFM",
        "nemotron-3.5-bolt-e4b": "NVIDIA",
        "qwen4-35b-a3b": "Qwen4",
        "sea-lion-v5-9b": "Qwen-SEA",
    }[model]
    files = [
        f
        for f in json.loads((HERE / "models_gguf.json").read_text())
        if f["file"].startswith(prefix)
    ]
    assert files and all(
        (BASE / "models" / f["file"]).stat().st_size == f["bytes"] for f in files
    )
    slots = 16 if prefix == "Qwen4" else 24 if prefix == "gpt-oss" else 32
    cmd = [
        str(SERVER),
        "-m",
        str(BASE / "models" / files[0]["file"]),
        "--alias",
        model,
        "--host",
        "127.0.0.1",
        "--port",
        "18091",
        "-ngl",
        "99",
        "-np",
        str(slots),
        "-c",
        str(2048 * slots),
        "-t",
        "8",
        "-fa",
        "on",
        "--jinja",
        "--verbosity",
        "2",
        "--cache-ram",
        "0",
        "--threads-http",
        str(slots + 4),
        "--reasoning",
        "auto" if prefix in ("gpt-oss", "LFM") else "off",
    ]
    if prefix == "LFM":
        cmd.extend(["--reasoning-budget", "0"])
    with (HERE / (model + ".server.log")).open("a") as stream:
        print("Loading", model, flush=True)
        proc = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT)
        try:
            for attempt in range(210):
                time.sleep(2)
                if proc.poll() is not None:
                    raise RuntimeError("Server exited, check log")
                try:
                    with urllib.request.urlopen(
                        "http://127.0.0.1:18091/v1/models", timeout=3
                    ) as resp:
                        assert json.load(resp)["data"][0]["id"] == model
                    break
                except OSError:
                    continue
            else:
                raise TimeoutError(model)
            run(
                model,
                HERE,
                slots,
                int((HERE / "pilot.json").read_text()) if mode == "pilot" else None,
            )
        finally:
            proc.terminate()
            proc.wait(timeout=60)
    print("Finished", model, flush=True)
