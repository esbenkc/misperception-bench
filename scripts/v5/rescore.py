"""Audit original invalid answers locally. Share parsed values only."""

import collections
import csv
import hashlib
import json
import re
import sys

from retry import LOCAL, OUT, REMOTE, decode

ROOT = OUT / "retry"


def lines(p):
    with p.open() as f:
        yield from map(json.loads, f)


def key(r):
    return r["model"], r["task"], int(r["repeat"])


def earlier():
    lookup = {}
    for name in ["followup", "approved"]:
        with (OUT.parent / "v4.1" / name / "results.csv").open() as f:
            for r in csv.DictReader(f):
                lookup[
                    r["record"], r["prompt"].split("_")[0], int(r["repeat"]), r["model"]
                ] = r
    with (OUT / "combined.csv").open(encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            if not x["id"].startswith("v4.1:"):
                continue
            for k in ["plain", "official", "people", "predict", "memory"]:
                name = x[k + "_task"]
                if not name:
                    continue
                for m, st in json.loads(x[k + "_status"]).items():
                    for j in range(1, len(st) + 1):
                        r = lookup.get((x["id"][5:], k, j, m))
                        if r:
                            yield (
                                (m, name, j),
                                [
                                    (
                                        1,
                                        r["first_answer"]
                                        if r.get("first_finish") != "length"
                                        else "",
                                    ),
                                    (2, r["answer"]),
                                ],
                            )


def originals():
    yield from earlier()
    for m in [*LOCAL, *REMOTE]:
        for r in lines(OUT / (m + ".jsonl")):
            if "answer" not in r:
                continue
            yield (
                (m, "v5/" + str(r["task"]), r["repeat"]),
                (
                    [(1, r["first"]), (2, r["answer"])]
                    if r["followup"]
                    else [(1, r["answer"])]
                ),
            )


def distribution(v):
    return [100 * x / sum(v) for x in v]


def audit():
    jobs = {key(r): r for r in lines(ROOT / "plan.jsonl")}
    fixes = {key(r): r for r in lines(ROOT / "format.jsonl")}
    candidates = {}
    done = set()
    for z, answers in originals():
        if z not in jobs or z in done:
            continue
        done.add(z)
        t = jobs[z]
        if "size" in t and "options" not in t:
            t["options"] = re.findall(r"^[A-K]\) (.+)$", t["text"], re.M)
        for a, s in answers:
            v = decode(s, t)
            if v is not None:
                fixes[z] = dict(model=z[0], task=z[1], repeat=z[2], values=v, attempt=a)
                break
        else:
            for a, s in answers:
                v = decode(s, t, True)
                if v is not None:
                    candidates[z] = (a, v)
                    break
    assert done == jobs.keys()
    print("strict", len(fixes), collections.Counter(z[0] for z in fixes))
    with (ROOT / "parsed.jsonl").open("w") as f:
        for z in sorted(fixes):
            f.write(json.dumps(fixes[z]) + "\n")
    with (ROOT / "rounding.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "model",
                "task",
                "repeat",
                "attempt",
                "original",
                "sum",
                "normalized",
                "max_shift_pp",
            ]
        )
        for z, (a, v) in sorted(candidates.items()):
            n = distribution(v)
            w.writerow(
                [
                    *z,
                    a,
                    json.dumps(v),
                    round(sum(v), 8),
                    json.dumps(n),
                    max(abs(x - y) for x, y in zip(v, n)),
                ]
            )
    print(
        "sensitivity",
        len(candidates),
        collections.Counter(
            round(sum(v), 3) for a, v in candidates.values()
        ).most_common(10),
    )


def publish(model):
    path = ROOT / (model + ".jsonl")
    digest = hashlib.sha256((ROOT / "plan.jsonl").read_bytes()).hexdigest()
    assert path.with_suffix(".sha256").read_text().strip() == digest
    jobs = {key(r): r for r in lines(ROOT / "plan.jsonl") if r["model"] == model}
    rows = []
    for r in lines(path):
        t = jobs.pop(key(r))
        assert r["seed"] == 100 + r["repeat"]
        v = decode(r["answer"], t)
        rows.append(
            [
                r["task"],
                r["repeat"],
                r["seed"],
                json.dumps(v, separators=(",", ":")) if v is not None else "",
                digest,
            ]
        )
    print(
        model,
        len(rows),
        sum(bool(x[3]) for x in rows),
        "parsed",
        len(jobs),
        "no retry returned",
    )
    assert rows
    with (ROOT / (model + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "repeat", "seed", "values", "plan_sha256"])
        w.writerows(sorted(rows))


if __name__ == "__main__":
    if sys.argv[1:] == ["audit"]:
        audit()
    for m in sys.argv[1:]:
        if m in LOCAL or m in REMOTE:
            publish(m)
