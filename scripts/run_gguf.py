"""Detached single-GPU v2.1 queue. Dry run by default. No external inference API."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import fcntl
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import providers
import run

BASE = ROOT.parent
OUT = BASE / "runs/v2.1-gguf"
SERVER = BASE / "tools/b13526/llama-b13526/llama-server"
ENGINE = "llama.cpp-b13526"
VERSION = "v2.1"
PORT = 18080
LOCAL = threading.local()
# Model name, local GGUF repo, temperature, top-p and number of server slots.
MODELS = {
    "sea-lion-v5-9b": ("aisingapore/Qwen-SEA-LION-v5-9B-GGUF", .7, .8, 32),
    "nemotron-3.5-bolt-e4b": ("bartowski/NVIDIA-Nemotron-3.5-Bolt-E4B-GGUF", 1., .95, 32),
    "lfm2.5-24b-a2b": ("LiquidAI/LFM2.5-24B-A2B-GGUF", .7, .8, 32),
    "qwen4-35b-a3b": ("ggml-org/Qwen4-35B-A3B-GGUF", .7, .8, 16),
}
TRACKS = {"numeric": (24760, 19970), "categorical": (29020, 15825)}


def log(*args):
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), *args, flush=True)


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def model_for(name, manifest):
    repo, temp, top_p, slots = MODELS[name]
    files = sorted([a for a in manifest if a["repo"] == repo], key=lambda a: a["file"])
    require(len(files) == (3 if name.startswith("qwen4") else 1), "Incomplete model manifest")
    require(len({a["revision"] for a in files}) == 1, "Mixed revisions")
    return dict(model_id=name, provider="runpod", repo=repo, revision=files[0]["revision"],
                temperature=temp, top_p=top_p, max_tokens=64, slots=slots, files=files,
                dtype="Q4_K_M", thinking_kwargs='{}' if name.startswith("lfm") else '{"enable_thinking":false}',
                reasoning_budget=0 if name.startswith("lfm") else None)


def cells_for(m, track):
    providers.POD_ENGINE = ENGINE
    if VERSION == "v3":
        import v3data
        pairs, templates, meta = list(v3data.rows(track)), {}, {}
    else:
        pairs, templates, meta = run.cumulative_track(VERSION, track)
    cells = run.build_cells([m], pairs, templates, run.PROMPT_TYPES, 5, meta, "v1")
    by_key = {}
    for c in cells:
        if m["reasoning_budget"] is not None:
            c["settings"]["reasoning_budget"] = m["reasoning_budget"]
            c["key"] = run.cache_key(m, c["prompt_text"], c["sample_idx"], c["settings"])
        by_key.setdefault(c["key"], c)
    require((len(cells), len(by_key)) == TRACKS[track], "Unexpected grid for " + track)
    return cells, by_key


def request(c):
    # Reuse one loopback connection per thread. The standard provider constructs
    # a fresh opener for every short response, which dominates small requests.
    name = providers.pod_alias(c["model"])
    settings = c["settings"]
    body = {k: settings[k] for k in ("max_tokens", "temperature", "top_p", "seed")}
    body.update(model=name, messages=c.get("messages") or [dict(role="user", content=c["prompt_text"])],
                chat_template_kwargs=json.loads(settings["thinking_kwargs"]))
    for attempt in range(3):
        if not getattr(LOCAL, "connection", None):
            LOCAL.connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=120)
        try:
            start = time.monotonic()
            LOCAL.connection.request("POST", "/v1/chat/completions", json.dumps(body),
                                     {"Content-Type": "application/json"})
            response = LOCAL.connection.getresponse()
            payload = response.read()
            if response.status in providers.RETRY_STATUSES:
                raise OSError(response.status)
            require(response.status == 200, str(payload[:360]))
            data = json.loads(payload)
            require(data.get("model") == name, "Unexpected model")
            choice = data["choices"][0]
            msg = choice["message"]
            raw = msg.get("content") or ""
            text, inline = providers.split_reasoning(raw)
            if c["model"]["reasoning_budget"] == 0 and "</think>" in text:
                inline, text = text.rsplit("</think>", 1)
                text = text.strip()
            return dict(served_model=name, text=text, raw_generation=raw,
                        reasoning=msg.get("reasoning") or msg.get("reasoning_content") or inline,
                        finish_reason=choice.get("finish_reason"), usage=data.get("usage"),
                        latency_s=round(time.monotonic()-start, 3))
        except (OSError, http.client.HTTPException):
            LOCAL.connection.close()
            LOCAL.connection = None
            if attempt == 2:
                raise
            time.sleep(1 + attempt)


def result(c, resp):
    row = run.row_for(c, resp)
    # Never score digits or option letters extracted from an unfinished explanation.
    if resp.get("finish_reason") == "length":
        row.update(parsed_value=None, parse_status="truncated", parse_note="token limit")
        if "is_correct" in row:
            row["is_correct"] = None
    return row


@contextmanager
def serve(m, slots):
    name = m["model_id"]
    for f in m["files"]:
        require((BASE / "models" / f["file"]).stat().st_size == f["bytes"], f["file"])
    args = [str(SERVER), "-m", str(BASE / "models" / m["files"][0]["file"]),
            "--alias", providers.pod_alias(m), "--host", "127.0.0.1", "--port", str(PORT),
            "-ngl", "99", "-np", str(slots), "-c", str(slots * m.get("context", 1024)), "-t", "8",
            "-fa", "on", "--jinja", "--verbosity", "2", "--cache-ram", "0",
            "--threads-http", str(slots+4)]
    if m.get("dtype") == "MXFP4":
        args.extend(["--reasoning", "auto"])
    elif m["reasoning_budget"] == 0:
        args.extend(["--reasoning", "auto", "--reasoning-budget", "0"])
    else:
        args.extend(["--reasoning", "off"])
    log("loading", name, slots)
    with (OUT / (name + ".server.log")).open("a") as stream:
        proc = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 420
            while True:
                require(proc.poll() is None, "Server exited, see " + stream.name)
                require(time.monotonic() < deadline, "Server startup timeout")
                try:
                    providers.check_pod(m)
                    break
                except providers.ProviderError:
                    time.sleep(2)
            log("ready", providers.pod_alias(m))
            yield
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def load_checkpoint(file, by_key, m):
    answers = {}
    if file.exists():
        with file.open("r+b") as fp:
            while True:
                offset = fp.tell()
                line = fp.readline()
                if not line:
                    break
                if not line.endswith(b"\n"):
                    fp.truncate(offset)
                    break
                key, response = json.loads(line)
                require(key in by_key and key not in answers, "Checkpoint key mismatch")
                require(response["served_model"] == providers.pod_alias(m), "Wrong checkpoint model")
                answers[key] = response
    return answers


def infer(m, track, by_key, pool, check_only):
    label = m["model_id"] + "-" + track
    path = OUT / (label + ".checkpoint")
    answers = load_checkpoint(path, by_key, m)
    # Cover both generations of survey sources and all four prompt types before full inference.
    sample = {}
    for c in by_key.values():
        sample.setdefault((c["pair"].get("reference_kind", c["pair"]["origin_version"]), c["prompt_type"]), c)
    tests = list(sample.values())
    todo = tests if check_only else list(by_key.values())
    todo = [c for c in todo if c["key"] not in answers]
    start = time.monotonic()
    with path.open("a", encoding="utf-8") as fp:
        for i in range(0, len(todo), 512):
            batch = todo[i:i+512]
            for c, resp in zip(batch, pool.map(request, batch)):
                answers[c["key"]] = resp
                fp.write(json.dumps([c["key"], resp], ensure_ascii=False) + "\n")
            fp.flush()
            os.fsync(fp.fileno())
            if not check_only:
                done = i + len(batch)
                log(label, len(answers), "/", len(by_key), "calls", round(done / (time.monotonic()-start), 2), "calls/s")
    if check_only:
        health = collections.Counter(result(c, answers[c["key"]])["parse_status"] for c in tests)
        log(label, "sample", dict(health))
        require(health["ok"] >= (6 if VERSION == "v3" else 1), "Too few readable answers on " + label)
    return answers


def publish(m, track, cells, answers):
    name = m["model_id"]
    path = OUT / (name + "-" + track + ".jsonl.gz")
    tmp = path.with_suffix(".partial")
    seen = set()
    with gzip.GzipFile(tmp, "wb", mtime=0, compresslevel=4) as out:
        for c in cells:
            row = result(c, answers[c["key"]])
            row["replayed_from_cache"] = c["key"] in seen
            seen.add(c["key"])
            out.write((json.dumps(row, ensure_ascii=False) + "\n").encode())
    verify(tmp, m, track)
    tmp.replace(path)
    log("saved", path.name, len(cells))


def verify(path, m, track):
    keys, statuses = set(), collections.Counter()
    with gzip.open(path, "rt") as fp:
        for line in fp:
            r = json.loads(line)
            require(r["served_model"] == providers.pod_alias(m) and r["model_id"] == m["model_id"]
                    and r["benchmark_version"] == VERSION and r["track"] == track
                    and r["settings"]["engine"] == ENGINE, "Unexpected output identity")
            key = tuple(r.get(k) for k in ("source_id", "wave", "item_id", "unit_id", "estimator",
                                            "target", "prompt_type", "prompt_variant", "sample_idx"))
            require(key not in keys, "Duplicate survey cell")
            keys.add(key)
            statuses[r["parse_status"]] += 1
    require(len(keys) == TRACKS[track][0] and statuses["ok"] > 0, "Incomplete " + path.name)
    log(path.name, dict(statuses))


def process(m, check_only):
    todo = []
    for t in TRACKS:
        path = OUT / (m["model_id"] + "-" + t + ".jsonl.gz")
        if path.exists():
            if not check_only:
                verify(path, m, t)
        else:
            todo.append(t)
    if not todo:
        return
    for slots in (m["slots"], 8):
        try:
            with serve(m, slots), ThreadPoolExecutor(slots) as pool:
                for track in todo:
                    cells, by_key = cells_for(m, track)
                    answers = infer(m, track, by_key, pool, check_only)
                    if not check_only:
                        publish(m, track, cells, answers)
            return
        except Exception:
            traceback.print_exc()
            if slots == 8:
                raise
            log("retry", m["model_id"], "with fewer slots")
            time.sleep(3)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", action="store_true")
    args = p.parse_args(argv)
    manifest = BASE / "models/manifest.json" if args.start else ROOT / "models_gguf.json"
    files = json.loads(manifest.read_text())
    models = [model_for(n, files) for n in MODELS]
    if not args.start:
        for t in TRACKS:
            cells, keys = cells_for(models[0], t)
            print(t, len(cells), len(keys))
        return
    require(BASE == Path("/workspace/misperception") and os.path.ismount("/workspace"), "Expected Pod volume")
    OUT.mkdir(parents=True, exist_ok=True)
    with (BASE / "job.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        (OUT / "settings.json").write_text(json.dumps(dict(engine=ENGINE, models=models, version="v2.1",
                        samples=5, tracks=TRACKS, reasoning="off, Liquid uses zero reasoning budget", script_hash=hashlib.sha256(
                        Path(__file__).read_bytes()).hexdigest()), indent=2))
        good = []
        for m in models:
            try:
                process(m, True)
                good.append(m)
            except Exception:
                traceback.print_exc()
                log("preflight failed", m["model_id"])
        completed = []
        for m in good:
            try:
                process(m, False)
                completed.append(m["model_id"])
            except Exception:
                traceback.print_exc()
                log("incomplete", m["model_id"])
        log("verified models", completed)
        require(len(completed) == len(models), "Incomplete queue. Check logs and resume.")
        names = [f"{n}-{t}.jsonl.gz" for n in completed for t in TRACKS] + ["settings.json"]
        hashes = [hashlib.sha256((OUT / name).read_bytes()).hexdigest() + "  " + name for name in names]
        tmp = OUT / "SHA256SUMS.part"
        tmp.write_text("\n".join(hashes) + "\n")
        tmp.replace(OUT / "SHA256SUMS")
        log("COMPLETE", len(completed) * sum(x[0] for x in TRACKS.values()), "rows")


if __name__ == "__main__":
    main()
