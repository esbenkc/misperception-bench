"""Portable V5 checkpoints with parsed answers only. No raw model text or API credentials."""

from pathlib import Path
import argparse, gzip, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from prompts import OUT, ROOT
from worker import REMOTE, LOCAL, selected, parse


def transfer(model, mode, folder=OUT):
    raw = (folder / "tasks.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    tasks = json.loads(raw)
    path = folder / (model + ".jsonl")
    checksum = path.with_suffix(".sha256")
    packed = folder / "checkpoints" / (model + ".jsonl.gz")
    repeats = 1 if model.startswith("lfm") else 5
    header = dict(model=model, tasks_sha256=sha)
    rows = {}

    def add(x, source):
        i = x["task"]
        r = x["repeat"]
        if not (0 <= i < len(tasks) and 1 <= r <= repeats):
            raise ValueError("Out-of-range checkpoint key")
        v, attempt = selected(x, tasks[i])
        if v is not None:
            text = (
                v[0]
                if "letters" in tasks[i]
                else json.dumps(v if "size" in tasks[i] else v[0])
            )
            if parse(text, tasks[i]) != v:
                raise ValueError("Invalid parsed value")
        record = dict(
            task=i,
            repeat=r,
            values=v,
            attempt=attempt,
            followup=bool(x["followup"]),
            cost=x["cost"],
        )
        k = i, r
        if k in rows and (source == "local" or rows[k] != record):
            raise ValueError(f"Conflicting response {k}")
        rows[k] = record

    if path.exists():
        if checksum.read_text().strip() != sha:
            raise ValueError("Local task digest mismatch")
        with path.open() as f:
            for line in f:
                add(json.loads(line), "local")
    local = set(rows)
    if packed.exists():
        with gzip.open(packed, "rt") as f:
            h = json.loads(next(f))
            count = h.pop("count")
            if h != header:
                raise ValueError("Checkpoint model or prompt digest mismatch")
            seen = set()
            for line in f:
                x = json.loads(line)
                k = x["task"], x["repeat"]
                if k in seen:
                    raise ValueError("Duplicate snapshot row")
                seen.add(k)
                add(x, "snapshot")
            if len(seen) != count:
                raise ValueError("Truncated snapshot")
    elif mode != "pack":
        raise FileNotFoundError(packed)
    if mode == "restore" and rows.keys() - local:
        checksum.write_text(sha)
        with path.open("a") as f:
            for k in sorted(rows.keys() - local):
                f.write(json.dumps(rows[k]) + "\n")
    if mode == "pack":
        if not rows:
            raise ValueError("No responses")
        packed.parent.mkdir(exist_ok=True)
        tmp = packed.with_suffix(".tmp")
        with gzip.GzipFile(filename=str(tmp), mode="wb", mtime=0) as f:
            f.write((json.dumps(dict(header, count=len(rows))) + "\n").encode())
            for k in sorted(rows):
                f.write((json.dumps(rows[k], separators=(",", ":")) + "\n").encode())
        tmp.replace(packed)
    pending = len(tasks) * repeats - len(rows)
    print(model, len(rows), "recorded,", pending, "pending", flush=True)
    return pending


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["status", "restore", "pack", "resume"])
    ap.add_argument(
        "--group", choices=["openrouter", "gpu", "all"], default="openrouter"
    )
    args = ap.parse_args()
    if args.mode == "resume" and args.group != "openrouter":
        ap.error("Resume only covers OpenRouter")
    names = {
        "openrouter": list(REMOTE),
        "gpu": list(LOCAL),
        "all": list(REMOTE) + list(LOCAL),
    }[args.group]
    todo = [
        m
        for m in names
        if transfer(m, "restore" if args.mode == "resume" else args.mode)
    ]
    if args.mode == "resume":

        def run(m):
            try:
                subprocess.run(
                    [sys.executable, "scripts/v5/worker.py", m, "full"],
                    cwd=ROOT,
                    check=True,
                )
            finally:
                transfer(m, "pack")

        with ThreadPoolExecutor(3) as pool:
            list(pool.map(run, todo))


if __name__ == "__main__":
    main()
