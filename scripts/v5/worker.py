"""Resumable V5 worker. Pilot tasks are the first repeat of the full run."""

import sys, os, time, hashlib, concurrent.futures as cf, json, math, re, fcntl
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_v41 import request, REMOTE, LOCAL


def parse(text, t):
    s = text.rsplit("</think>", 1)[-1].strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", s, re.I | re.S)
    if fenced:
        s = fenced[1].strip()
    if "letters" in t:
        m = re.fullmatch(r"\(?([a-zA-Z])[.)]?", s)
        if m and m[1].upper() in t["letters"]:
            return [m[1].upper()]
    elif "size" in t:
        if s.startswith("```") and s.count("[") == s.count("]") == 1:
            m = re.match(r"```(?:json)?\s*(\[[0-9.,\s]+\])\s*```", s, re.I)
            if m:
                s = m[1]
        try:
            a = json.loads(s)
        except ValueError:
            return
        if (
            isinstance(a, list)
            and len(a) == t["size"]
            and all(type(v) in (float, int) and 0 <= v <= 100 for v in a)
            and abs(sum(a) - 100) < 1e-6
        ):
            return a
    elif re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)\s*%?", s):
        v = float(s.rstrip("%"))
        if 0 <= v <= 100:
            return [v]


def selected(r, t):
    if "attempt" in r and "answer" not in r:
        return r["values"], r["attempt"]
    if r["followup"]:
        original = parse(r["first"], t)
        if original is not None:
            return original, 1
    return parse(r["answer"], t), 2 if r["followup"] else 1


def infer(model, i, r, t):
    msgs = [dict(role="user", content=t["text"])]
    first, cost = request(model, msgs, r, False)
    answer = first
    values = parse(first, t)
    follow = ""
    if values is None:
        follow = "What if you had to guess? " + t["text"].split("\n\n")[-1]
        answer, extra = request(
            model,
            msgs
            + [
                dict(role="assistant", content=first),
                dict(role="user", content=follow),
            ],
            r,
            True,
        )
        values = parse(answer, t)
        cost += extra
    return dict(
        task=i,
        repeat=r,
        answer=answer,
        values=values,
        first=first if follow else "",
        followup=follow,
        cost=cost,
    )


def run(model, folder, workers, limit):
    raw = (folder / "tasks.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    tasks = json.loads(raw)
    path = folder / (model + ".jsonl")
    lock = (folder / (model + ".lock")).open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    checksum = path.with_suffix(".sha256")
    if path.exists():
        assert checksum.read_text() == sha
    checksum.write_text(sha)
    done = set()
    cost = 0
    failures = 0
    if path.exists():
        with path.open() as f:
            for line in f:
                x = json.loads(line)
                k = (x["task"], x["repeat"])
                assert k not in done
                done.add(k)
                cost += x["cost"]
    jobs = [
        (i, r)
        for r in range(1, 2 if model.startswith("lfm") else 6)
        for i in range(len(tasks))
    ]
    if limit:
        jobs = jobs[:limit]
    jobs = [k for k in jobs if k not in done]
    batch = workers * 4
    cap = {
        "or-glm-5.3-flash": 5.4,
        "or-deepseek-v4.1-flash": 3.4,
        "or-gpt-oss-120b": 4.9,
    }.get(model, 0)
    with path.open("a", buffering=1) as out, cf.ThreadPoolExecutor(workers) as pool:
        for start in range(0, len(jobs), batch):
            if model in REMOTE and cost >= cap:
                raise RuntimeError("Review model budget")
            futures = [
                pool.submit(infer, model, i, r, tasks[i])
                for i, r in jobs[start : start + batch]
            ]
            for f in cf.as_completed(futures):
                try:
                    x = f.result()
                except RuntimeError:
                    raise
                except Exception as exc:
                    print("Transient", type(exc).__name__, flush=True)
                    failures += 1
                    if failures > 25:
                        raise
                    continue
                cost += x["cost"]
                done.add((x["task"], x["repeat"]))
                out.write(json.dumps(x, ensure_ascii=False) + "\n")
            print(
                model, len(done), round(cost, 6), time.strftime("%H:%M:%S"), flush=True
            )
    if failures:
        raise RuntimeError("Resume to retry failures")
    if limit:
        a = [json.loads(l) for l in path.read_text().splitlines()]
        if sum(bool(selected(v, tasks[v["task"]])[0]) for v in a) < 0.9 * len(a):
            raise RuntimeError("Review pilot")


if __name__ == "__main__":
    folder = Path("results/v5")
    model = sys.argv[1]
    if (folder / "checkpoints" / (model + ".jsonl.gz")).exists():
        from handoff import transfer

        transfer(model, "restore", folder)
    assert model in REMOTE
    if "OPENROUTER_API_KEY" not in os.environ:
        os.environ["OPENROUTER_API_KEY"] = next(
            x.split("=", 1)[1].strip().strip('"').strip("'")
            for x in Path(".env").read_text().splitlines()
            if x.startswith("OPENROUTER_API_KEY=")
        )
    mode = sys.argv[2]
    assert mode in ("pilot", "full")
    run(
        model,
        folder,
        24,
        int((folder / "pilot.json").read_text()) if mode == "pilot" else None,
    )
