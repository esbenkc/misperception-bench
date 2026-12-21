"""Two-model v2 experiment. By default, print the plan and exit without using the GPU."""
import argparse
import collections
import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from runpod_server import ROOT, command, providers, load_models

BASE = ROOT.parent
CONFIG = ROOT / "models_runpod.yaml"
MODELS = [m for m in load_models(CONFIG) if m["model_id"] in {"pod-sea-lion-v5-9b", "pod-qwen3.5-9b"}]
COUNTRIES = "Indonesia,Malaysia,Philippines,Thailand,Vietnam,Brazil,Germany,India,Japan,United States"
ITEMS = "climate_wtc1pct_perceived_share,covid_vaccine_community_acceptance_perceived"
PLANS = {
    "pilot": [("v2-numeric", 40, ["--n", "1", "--prompts", "plain,public_guess",
                                  "--items", ITEMS, "--countries", COUNTRIES])],
    "v2": [("v2-numeric", 24760, ["--n", "5"]), ("v2-categorical", 29020, ["--n", "5"])],
    "v2.1": [("v2.1-numeric", 24760, ["--n", "5"]), ("v2.1-categorical", 29020, ["--n", "5"])],
}


def run_args(model, track, flags):
    return [sys.executable, str(ROOT / "run.py"), "--models-file", str(CONFIG),
            "--track", track, "--models", model["model_id"], "--workers", "8", *flags]


def verify(path, m, expected):
    counts = collections.Counter()
    seen = set()
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            if row["served_model"] != providers.pod_alias(m):
                raise ValueError("Wrong model in results")
            key = tuple(row.get(k) for k in ("track", "source_id", "wave", "item_id", "unit_id",
                                               "country_iso3", "prompt_type", "prompt_variant", "sample_idx"))
            if key in seen:
                raise ValueError(f"Repeated result in {path.name}: {key}")
            seen.add(key)
            counts[row["parse_status"]] += 1
    print(path.name, dict(counts), flush=True)
    if sum(counts.values()) != expected or counts["ok"] == 0:
        raise ValueError(f"Check {path.name} before continuing. Expected {expected} usable or flagged rows.")


def run_model(model, plan, folder):
    import shlex
    name = model["model_id"]
    pending = []
    for track, expected, flags in PLANS[plan]:
        target = folder / f"{name}-{track}.jsonl"
        if target.exists():
            verify(target, model, expected)
        else:
            pending.append((target, expected, run_args(model, track, flags)))
    if not pending:
        return
    with (folder / (name + ".server.log")).open("a") as out:
        server = subprocess.Popen(shlex.split(command(model)), stdout=out, stderr=subprocess.STDOUT,
                                  start_new_session=True)
        try:
            deadline = time.monotonic() + 1800
            while time.monotonic() < deadline:
                if server.poll() is not None:
                    raise RuntimeError(f"Server quit. See {out.name}")
                try:
                    providers.check_pod(model)
                    break
                except providers.ProviderError:
                    time.sleep(5)
            else:
                raise TimeoutError("Server startup exceeded 30 minutes")
            for target, expected, args in pending:
                partial = target.with_suffix(".partial")
                # Rebuild the table, including repeated prompts, from the surviving cache.
                partial.write_text("")
                subprocess.run(args + ["--replay-cached", "--results", str(partial)], check=True)
                verify(partial, model, expected)
                partial.replace(target)
        finally:
            if server.poll() is None:
                os.killpg(server.pid, signal.SIGTERM)
                try:
                    server.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    os.killpg(server.pid, signal.SIGKILL)
                    server.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS, default="pilot", nargs="?")
    parser.add_argument("--start", action="store_true", help="Start a detached Pod job")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not args.start and not args.worker:
        for m in MODELS:
            for track, _, flags in PLANS[args.plan]:
                subprocess.run(run_args(m, track, flags) + ["--dry-run"], check=True)
        return
    if BASE != Path("/workspace/misperception") or not os.path.ismount("/workspace"):
        raise SystemExit("Run on the Pod with persistent /workspace storage")
    folder = BASE / "runs" / args.plan
    folder.mkdir(parents=True, exist_ok=True)
    if args.start:
        lock = open(BASE / "job.lock", "a")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with (folder / "job.log").open("a") as log:
            child = subprocess.Popen([sys.executable, "-u", __file__, args.plan, "--worker"],
                                     cwd=ROOT, start_new_session=True, stdin=subprocess.DEVNULL,
                                     pass_fds=(lock.fileno(),),
                                     stdout=log, stderr=subprocess.STDOUT)
            print("Launched", child.pid, "log", log.name)
        return
    os.environ["HF_HOME"] = str(BASE / "hf")
    os.environ["PATH"] = str(BASE / ".venv/bin") + os.pathsep + os.environ["PATH"]
    print(time.ctime(), "Starting", args.plan)
    for m in MODELS:
        run_model(m, args.plan, folder)
    lines = []
    for path in sorted(folder.glob("*.jsonl")):
        with path.open("rb") as file:
            lines.append(f"{hashlib.file_digest(file, 'sha256').hexdigest()}  {path.name}")
    manifest = folder / "SHA256SUMS"
    manifest.with_suffix(".tmp").write_text("\n".join(lines) + "\n")
    manifest.with_suffix(".tmp").replace(manifest)
    print(time.ctime(), "Complete. Stop the Pod to end GPU billing.")


if __name__ == "__main__":
    main()
