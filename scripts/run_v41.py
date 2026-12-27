"""Resumable v4.1 inference. Send only the prompt to the model, never targets."""

import argparse
import concurrent.futures as cf
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import random
import re
import threading
import time

REMOTE = {
    "or-deepseek-v4.1-flash": "deepseek/deepseek-v4.1-flash",
    "or-gpt-oss-120b": "openai/gpt-oss-120b",
    "or-glm-5.3-flash": "z-ai/glm-5.3-flash",
}
LOCAL = {
    "gpt-oss-20b": (1.0, 1.0),
    "nemotron-3.5-bolt-e4b": (1.0, 0.95),
    "lfm2.5-24b-a2b": (0.7, 0.8),
    "sea-lion-v5-9b": (0.7, 0.8),
    "qwen4-35b-a3b": (0.7, 0.8),
}
THREAD = threading.local()


def parse(text, size, signed=False):
    try:
        if size == 1:
            if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text.strip()):
                return None
            values = [float(text)]
        else:
            values = json.loads(text)
            if (
                not isinstance(values, list)
                or len(values) != size
                or any(type(v) not in (int, float) for v in values)
            ):
                return None
            if abs(sum(values) - 100) > 1e-6:
                return None
        if all(math.isfinite(v) and (signed or 0 <= v <= 100) for v in values):
            return values
    except (ValueError, OverflowError):
        pass
    return None


def request(model, messages, repeat, followup):
    remote = model in REMOTE
    payload = dict(
        model=REMOTE.get(model, model),
        messages=messages,
        temperature=1.0,
        max_tokens=1024 if followup or "gpt" in model or "glm" in model else 128,
    )
    headers = {"Content-Type": "application/json"}
    if remote:
        payload["reasoning"] = {"enabled": False} if "deepseek" in model else {"effort": "low"}
        headers["Authorization"] = "Bearer " + os.environ["OPENROUTER_API_KEY"]
    else:
        payload["temperature"], payload["top_p"] = LOCAL[model]
        payload["seed"] = repeat
        payload["chat_template_kwargs"] = (
            {"reasoning_effort": "low"}
            if "gpt" in model
            else {}
            if model.startswith("lfm")
            else {"enable_thinking": False}
        )
    for attempt in range(6):
        try:
            if not getattr(THREAD, "conn", None):
                THREAD.conn = (
                    http.client.HTTPSConnection("openrouter.ai", timeout=90)
                    if remote
                    else http.client.HTTPConnection("127.0.0.1", 18091, timeout=180)
                )
            THREAD.conn.request(
                "POST",
                "/api/v1/chat/completions" if remote else "/v1/chat/completions",
                json.dumps(payload),
                headers,
            )
            response = THREAD.conn.getresponse()
            data = response.read()
            if response.status in (400, 401, 402, 403, 404):
                raise RuntimeError(f"HTTP {response.status} on {model}")
            if response.status != 200:
                raise OSError(response.status)
            obj = json.loads(data)
            choice = obj["choices"][0]
            if not choice["message"].get("content") and choice.get("finish_reason") != "length":
                raise ValueError("Missing answer")
            return (choice["message"].get("content") or "").strip(), obj.get("usage", {}).get(
                "cost"
            ) or 0
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError):
            THREAD.conn = None
            if attempt == 5:
                raise
            time.sleep(2**attempt + random.random())


def parse_task(text, task):
    if "letters" in task:
        letter = text.strip().upper()
        return [letter] if len(letter) == 1 and letter in task["letters"] else None
    return parse(text, len(task["records"]), "negative number for a decrease" in task["text"])


def infer(job):
    model, i, repeat, t = job
    msgs = [dict(role="user", content=t["text"])]
    first, cost = request(model, msgs, repeat, False)
    values = parse_task(first, t)
    answer = first
    followup = ""
    if values is None:
        followup = "What if you had to guess? " + t["text"].split("\n\n")[-1]
        msgs += [dict(role="assistant", content=first), dict(role="user", content=followup)]
        answer, extra = request(model, msgs, repeat, True)
        cost += extra
        values = parse_task(answer, t)
    return dict(
        task=i,
        repeat=repeat,
        answer=answer,
        values=values,
        first=first if followup else "",
        followup=followup,
        cost=cost,
    )


def run(model, folder, workers, limit):
    raw = (folder / "tasks.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    tasks = json.loads(raw)
    path = folder / (model + ".jsonl")
    checksum = path.with_suffix(".sha256")
    if path.exists():
        assert checksum.read_text() == digest
    checksum.write_text(digest)
    done = set()
    cost = 0
    if path.exists():
        with path.open() as f:
            for line in f:
                r = json.loads(line)
                done.add((r["task"], r["repeat"]))
                cost += r["cost"]
    jobs = [
        (model, i, r, t)
        for r in range(1, 2 if model.startswith("lfm") else 6)
        for i, t in enumerate(tasks)
        if (i, r) not in done
    ]
    if limit:
        jobs = jobs[:limit]
    print(model, "already recorded", len(done), "pending", len(jobs), flush=True)
    failures = 0
    with path.open("a", buffering=1) as out, cf.ThreadPoolExecutor(workers) as pool:
        for offset in range(0, len(jobs), workers * 6):
            if model in REMOTE and cost > 1.55:
                raise RuntimeError("Review spend before continuing")
            pending = [pool.submit(infer, j) for j in jobs[offset : offset + workers * 6]]
            for f in cf.as_completed(pending):
                try:
                    result = f.result()
                except RuntimeError:
                    raise
                except Exception as e:
                    print("transient", type(e).__name__, flush=True)
                    failures += 1
                    if failures > 25:
                        raise
                    continue
                out.write(json.dumps(result, ensure_ascii=False) + "\n")
                done.add((result["task"], result["repeat"]))
                cost += result["cost"]
            print(model, len(done), round(cost, 4), time.strftime("%H:%M:%S"), flush=True)
    if failures:
        raise RuntimeError("Resume to retry incomplete tasks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=list(REMOTE) + list(LOCAL))
    parser.add_argument("--folder", type=Path, default=Path("results/v4.1"))
    parser.add_argument("--workers", type=int, default=24)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.model in REMOTE and "OPENROUTER_API_KEY" not in os.environ:
        os.environ["OPENROUTER_API_KEY"] = next(
            x.split("=", 1)[1].strip().strip('"').strip("'")
            for x in Path(".env").read_text().splitlines()
            if x.startswith("OPENROUTER_API_KEY=")
        )
    run(args.model, args.folder, args.workers, args.limit)
