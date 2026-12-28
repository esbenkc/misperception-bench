"""One additional draw per unscored task and repeat, never pending tasks."""

import concurrent.futures as cf
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from worker import LOCAL, REMOTE, parse, request

OUT = Path(__file__).resolve().parents[2] / "results/v5"


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate label")
    return dict(pairs)


def decode(text, t, check_rounding=False):
    """Read a whole response or its explicitly delimited final answer."""
    if text.count("<think>") > text.count("</think>"):
        return None
    s = text.rsplit("</think>", 1)[-1].strip()
    if re.search(
        r"(?i)\b(?:no actual|not (?:an? )?(?:actual |real )?prediction|placeholder|illustrative|dummy|fictional|hypothetical|example|sorry|cannot|can['’]t)\b",
        s,
    ):
        return None
    markers = list(
        re.finditer(
            r"(?im)^\s*(?:\*\*)?(?:final answer|final estimate|final prediction|final distribution|final response|answer|my final answer|my estimate|my best guess)(?:\*\*)?\s*[:=]\s*(?:\*\*\s+)?",
            s,
        )
    )
    if len(markers) > 1:
        return None
    if markers:
        s = s[markers[0].end() :].strip()
    if "size" in t and not markers:
        end = re.search(
            r"(?is)(?:^|\n)\s*(?:\x60{3}(?:json)?\s*)?(\[[^\[\]]+\])\s*(?:\x60{3})?\s*$",
            s,
        )
        if (
            end
            and not any(ch in s[: end.start()] for ch in "[]{}")
            and not re.search(
                r"(?i)example|hypothetical|e\.g\.|instead of|such as", s[: end.start()]
            )
        ):
            s = end[1]
    if s.startswith("**") and s.endswith("**"):
        s = s[2:-2].strip()
    return structured(s, t, check_rounding)


def structured(text, t, check_rounding):
    s = text.strip()
    if s.startswith('"') and s.endswith('"'):
        try:
            unquoted = json.loads(s)
        except ValueError:
            return None
        if isinstance(unquoted, str):
            s = unquoted.strip()
    if "size" in t:
        s = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", s).strip()
        try:
            obj = json.loads(s, object_pairs_hook=unique)
        except ValueError:
            return None
        if isinstance(obj, list) and len(obj) == 1 and isinstance(obj[0], dict):
            obj = obj[0]
        if (
            isinstance(obj, dict)
            and len(obj) == 1
            and next(iter(obj)).casefold()
            in {
                "prediction",
                "response",
                "percentages",
                "predicted_percentages",
                "distribution",
                "answer",
                "responses",
                "predictions",
            }
        ):
            obj = next(iter(obj.values()))
        if isinstance(obj, dict):

            def norm(k):
                return " ".join(k.replace("_", " ").casefold().split())

            labels = [norm(k) for k in t.get("options", [])]
            table = {norm(k): v for k, v in obj.items()}
            if len(table) != len(obj):
                return None
            keys = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"[: t["size"]])
            if set(obj) == set(keys) and all(
                re.search(r"(?m)^" + k + r"\)", t["text"]) for k in keys
            ):
                obj = [obj[k] for k in keys]
            elif len(set(labels)) == t["size"] == len(labels) and set(table) == set(
                labels
            ):
                obj = [table[k] for k in labels]
            else:
                return None
        if not isinstance(obj, list) or len(obj) != t["size"]:
            return None
        if (
            all(
                isinstance(v, str) and re.fullmatch(r"\d+(?:\.\d+)?%?", v.strip())
                for v in obj
            )
            and len({v.strip().endswith("%") for v in obj}) == 1
        ):
            obj = [float(v.strip().rstrip("%")) for v in obj]
        if all(
            type(v) in (int, float)
            or isinstance(v, str)
            and re.fullmatch(r"\d+(?:\.\d+)?", v.strip())
            for v in obj
        ):
            obj = [float(v) for v in obj]
        if check_rounding:
            if all(type(v) in (int, float) and 0 <= v <= 100 for v in obj):
                total = sum(obj)
                if 99 - 1e-8 <= total <= 101 + 1e-8 and abs(total - 100) > 1e-6:
                    return obj
            return None
        return parse(json.dumps(obj), t)
    if check_rounding:
        return None
    if s.startswith("{"):
        try:
            answer = json.loads(s, object_pairs_hook=unique)
        except ValueError:
            return None
        if len(answer) != 1 or next(iter(answer)).casefold() not in (
            "answer",
            "estimate",
            "percentage",
            "choice",
            "final_answer",
        ):
            return None
        s = str(next(iter(answer.values()))).strip()
    if t.get("signed") and re.fullmatch(r"[+-]?\d+(?:\.\d+)?%?", s):
        return [float(s.rstrip("%"))]
    if "letters" not in t and not re.fullmatch(r"\d+(?:\.\d+)?\s*%?", s):
        return None
    v = parse(s, t)
    if v and t.get("ten"):
        return [v[0] * 10] if v[0] <= 10 else None
    return v


def plan():
    root = OUT / "retry"
    root.mkdir(exist_ok=True)
    tasks = json.loads((OUT / "tasks.json").read_text())
    jobs = {}
    with (OUT / "combined.csv").open(encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            for k in ["plain", "memory", "official", "people", "predict", "stance"]:
                if "X" not in x[k + "_status"]:
                    continue
                name = x[k + "_task"]
                text = x[k + "_prompt"]
                if name.startswith("v5/"):
                    t = tasks[int(name.split("/")[1])]
                    assert t["text"] == text
                    spec = {
                        key: t[key]
                        for key in ("text", "letters", "size", "options")
                        if key in t
                    }
                else:
                    spec = dict(text=text)
                    if "Reply with a JSON array" in text:
                        spec["size"] = (
                            len(json.loads(x[k + "_target"]))
                            if k == "predict"
                            else int(re.search(r"array of (\d+) numbers", text)[1])
                        )
                    elif "Reply with the letter" in text:
                        spec["letters"] = "".join(re.findall(r"(?m)^([A-Z])\)", text))
                        assert spec["letters"]
                    elif "from 0 to 10 and" in text:
                        spec["ten"] = True
                    elif "one number in percent" in text:
                        spec["signed"] = True
                    else:
                        assert "from 0 to 100" in text
                for m, st in json.loads(x[k + "_status"]).items():
                    for j, flag in enumerate(st, 1):
                        if flag != "X":
                            continue
                        z = m, name, j
                        rec = dict(model=m, task=name, repeat=j, **spec)
                        assert jobs.setdefault(z, rec) == rec
    # Only recover strict whole JSON responses, with the same array checks as the worker.
    fixes = []
    for m in [*LOCAL, *REMOTE]:
        with (OUT / (m + ".jsonl")).open() as f:
            for a in map(json.loads, f):
                z = m, "v5/" + str(a["task"]), a["repeat"]
                if z not in jobs:
                    continue
                for attempt, s in (
                    [(1, a["first"]), (2, a["answer"])]
                    if a["followup"]
                    else [(1, a["answer"])]
                ):
                    v = decode(s, jobs[z])
                    if v is not None:
                        fixes.append(
                            dict(
                                model=m,
                                task=z[1],
                                repeat=z[2],
                                values=v,
                                attempt=attempt,
                            )
                        )
                        del jobs[z]
                        break
    print("Recovered", len(fixes), "remaining", Counter(x[0] for x in jobs))
    for name, data in [("plan", list(jobs.values())), ("format", fixes)]:
        with (root / (name + ".jsonl")).open("x") as f:
            for x in data:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")


def infer(t):
    seed = t["repeat"] + 100
    messages = [dict(role="user", content=t["text"])]
    s, cost = request(t["model"], messages, seed, False)
    v = decode(s, t)
    return dict(
        model=t["model"],
        task=t["task"],
        repeat=t["repeat"],
        seed=seed,
        answer=s,
        values=v,
        cost=cost,
    )


def run(model, folder, workers, limit=None):
    raw = (folder / "plan.jsonl").read_bytes()
    path = folder / (model + ".jsonl")
    digest = hashlib.sha256(raw).hexdigest()
    check = path.with_suffix(".sha256")
    if path.exists():
        assert check.read_text() == digest
    check.write_text(digest)
    done = (
        {(x["task"], x["repeat"]) for x in map(json.loads, path.open())}
        if path.exists()
        else set()
    )
    if (folder / "parsed.jsonl").exists():
        for x in map(json.loads, (folder / "parsed.jsonl").open()):
            if x["model"] == model:
                done.add((x["task"], x["repeat"]))
    todo = [
        x
        for x in map(json.loads, raw.splitlines())
        if x["model"] == model and (x["task"], x["repeat"]) not in done
    ]
    valid = 0
    with cf.ThreadPoolExecutor(workers) as pool, path.open("a", buffering=1) as f:
        for i in range(0, len(todo), workers * 4):
            futures = [pool.submit(infer, t) for t in todo[i : i + workers * 4]]
            for future in cf.as_completed(futures):
                try:
                    a = future.result()
                except RuntimeError:
                    raise
                except Exception as e:
                    print("Transport error", type(e).__name__, flush=True)
                    continue
                f.write(json.dumps(a) + "\n")
                valid += a["values"] is not None
                done.add((a["task"], a["repeat"]))
            print(model, len(done), valid, flush=True)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["plan"]:
        plan()
    elif sys.argv[1:] and sys.argv[1] in REMOTE:
        import os

        assert os.environ.get("OPENROUTER_API_KEY")
        run(sys.argv[1], OUT / "retry", 8)
    else:
        raise SystemExit("Specify plan or one hosted model ID")
