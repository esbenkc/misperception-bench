"""Verify V5 inference coverage and export parsed responses with a task lookup."""

import csv, hashlib, json, collections, sys, re, gzip, io
from pathlib import Path
from prompts import OUT, inventory
from worker import parse, selected, LOCAL, REMOTE


def export(mode):
    tasks = json.loads((OUT / "tasks.json").read_text())
    digest = hashlib.sha256((OUT / "tasks.json").read_bytes()).hexdigest()
    n = int((OUT / "pilot.json").read_text()) if mode == "pilot" else len(tasks)
    rows = {r["unit_id"]: r for r in inventory()}
    targets = json.loads((OUT / "targets.json").read_text())
    lookup = collections.defaultdict(dict)
    for i, t in enumerate(tasks):
        for u in t["records"]:
            assert t["prompt"] not in lookup[u]
            lookup[u][t["prompt"]] = i
    assert rows.keys() == lookup.keys() == targets.keys()
    for u, x in rows.items():
        assert set(lookup[u]) == {
            "stance" if x["analysis_role"] == "personal" else "plain",
            "memory",
            "people",
            "predict",
        }
        if targets[u]:
            opts = tasks[lookup[u]["people"]]["options"]
            assert tasks[lookup[u]["predict"]]["options"][: len(opts)] == opts
            shares = json.loads(x["option_shares_pct"] or "{}")
            if all(
                opts[j] in shares and isinstance(shares[opts[j]], (int, float))
                for j in targets[u]
            ):
                expected = sum(shares[opts[j]] for j in targets[u])
                assert abs(expected - float(x["human_response_pct"])) <= 1.01, (
                    u,
                    expected,
                    x["human_response_pct"],
                )
    summary = {"mode": mode, "tasks_sha256": digest, "tasks": n, "models": {}}
    for model in [*REMOTE, *LOCAL]:
        repeats = 1 if mode == "pilot" or model.startswith("lfm") else 5
        path = OUT / (model + ".jsonl")
        if mode == "check" and not path.exists():
            continue
        assert path.with_suffix(".sha256").read_text() == digest
        seen = set()
        valid = collections.Counter()
        total = collections.Counter()
        cost = 0
        follow = 0
        answers = []
        with path.open() as stream:
            for line in stream:
                r = json.loads(line)
                i = r["task"]
                k = i, r["repeat"]
                if mode == "pilot" and (i >= n or k[1] != 1):
                    continue
                assert k not in seen and 0 <= i < n and 1 <= k[1] <= repeats
                seen.add(k)
                t = tasks[i]
                p = t["prompt"]
                if r["values"] is not None and "answer" in r:
                    assert parse(r["answer"], t) == r["values"]
                r["values"], r["attempt"] = selected(r, t)
                if mode == "full":
                    answers.append(
                        (
                            model,
                            i,
                            p,
                            r["repeat"],
                            json.dumps(r["values"], separators=(",", ":"))
                            if r["values"]
                            else "",
                            r["attempt"],
                            int(bool(r["values"])),
                        )
                    )
                follow += bool(r["followup"])
                cost += r["cost"]
                total[p] += 1
                valid[p] += int(bool(r["values"]))
        if mode != "check":
            assert len(seen) == n * repeats, (model, len(seen), n * repeats)
        print(
            model,
            len(seen),
            sum(valid.values()),
            "valid",
            follow,
            "follow-ups",
            round(cost, 5),
            dict(total - valid),
        )
        summary["models"][model] = dict(
            total=total, valid=valid, followups=follow, api_cost_usd=round(cost, 8)
        )
        if mode == "pilot":
            assert sum(valid.values()) >= 0.9 * n
        if mode == "full":
            with (OUT / "results.csv").open(
                "w" if model == next(iter(REMOTE)) else "a", newline=""
            ) as f:
                w = csv.writer(f, lineterminator="\n")
                if model == next(iter(REMOTE)):
                    w.writerow(
                        [
                            "model",
                            "task",
                            "prompt",
                            "repeat",
                            "values",
                            "attempt",
                            "valid",
                        ]
                    )
                w.writerows(sorted(answers))
    if mode == "check":
        return
    if mode == "full":
        with (OUT / "index.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["unit_id", "prompt", "task", "target_pct", "target_indices"])
            for u, x in rows.items():
                for p, i in lookup[u].items():
                    target = x["human_response_pct"]
                    if p == "plain":
                        match = re.match(r"^(\d+(?:\.\d+)?)%", x["survey_answer"])
                        target = match[1] if match else ""
                    if p == "stance":
                        target = ""
                    w.writerow(
                        [
                            u,
                            p,
                            i,
                            target,
                            json.dumps(targets[u])
                            if p in ("people", "predict", "stance")
                            else "",
                        ]
                    )
    (OUT / (mode + "-summary.json")).write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    assert sys.argv[1] in ("check", "pilot", "full")
    export(sys.argv[1])
