"""Publish V4.1 first attempts and follow-ups in the V4 CSV schemas."""

import csv
import gzip
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import median, mean

if __package__:
    from .score_v41 import OUT, V4, MODELS, csv_rows, key, COLS
else:
    from score_v41 import OUT, V4, MODELS, csv_rows, key, COLS

FIRST = COLS[:9]
FOLLOW = FIRST[:4] + ["first_answer", "first_finish", "followup"] + FIRST[4:]


def prior_attempts():
    prior = {
        key(r): (r["first_answer"], r["first_finish"]) for r in csv_rows(V4 / "followup/results.csv")
    }
    for folder in [OUT, OUT / "electricity", OUT / "bands", OUT / "ireland"]:
        tasks = json.loads((folder / "tasks.json").read_text())
        for model in MODELS:
            with (folder / (model + ".jsonl")).open() as f:
                for line in f:
                    r = json.loads(line)
                    if not r["followup"]:
                        continue
                    task = tasks[r["task"]]
                    for record in task["records"]:
                        i, _, band = record.partition(":")
                        prompt = task["prompt"] + ("_" + band if band else "")
                        prior[model, i, prompt, r["repeat"]] = (r["first"], "")
    return prior


def resolved():
    retries = {key(r): r for r in csv_rows(OUT / "followup/results.csv")}
    for r in csv_rows(OUT / "results.csv"):
        if r["valid"] == "0":
            retry = retries.pop(key(r))
            assert retry["first_answer"] == r["answer"]
            yield retry
        else:
            yield r
    assert not retries


def groups(values, types):
    grouped = defaultdict(list)
    for (model, i, k), reps in values.items():
        for count in (1, 5):
            if count > MODELS[model]:
                continue
            eligible = [r for n, r in reps.items() if n <= count]
            if not eligible:
                continue
            if k == "predict_bands":
                err = mean(r[0] for r in eligible)
                label = "predict"
            else:
                err = abs(median(r[0] for r in eligible) - eligible[0][1])
                label = k
            for typ in ("*", types[i]):
                grouped[typ, str(count), model, label].append(err)
    out = {}
    for (typ, num, m, p), errors in sorted(grouped.items()):
        out.setdefault(typ, {}).setdefault(num, {}).setdefault(m, {})[p] = [
            round(median(errors), 6),
            len(errors),
        ]
    return out


def publish():
    summary = json.loads((OUT / "results.json").read_text())
    assert summary["complete"] and summary["received"] == 460620
    prior = prior_attempts()
    types = {r["record"]: r["question_type"] for r in csv_rows(OUT / "prompts.csv")}
    follow = OUT / "followup"
    follow.mkdir(exist_ok=True)
    models = defaultdict(Counter)
    by_prompt = defaultdict(lambda: defaultdict(Counter))
    values = defaultdict(dict)
    bands = defaultdict(list)
    with (
        gzip.open(OUT / "results.csv.gz", "rt", newline="") as src,
        (OUT / "results.csv").open("w", newline="") as first,
        (follow / "results.csv").open("w", newline="") as second,
    ):

        def writer(stream, fields):
            w = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            return w

        initial, retry = writer(first, FIRST), writer(second, FOLLOW)
        for row in csv.DictReader(src):
            m, i, k, n = key(row)
            valid = int(row["valid"])
            retried = bool(row["followup"])
            assert retried or valid
            for counts in (models[m], by_prompt[m][k]):
                counts["answers"] += 1
                counts["valid_first"] += int(not retried)
                counts["followed_up"] += int(retried)
                counts["valid_followup"] += valid * retried
                counts["valid_after"] += valid
            if retried:
                answer, finish = prior[key(row)]
                retry.writerow(dict(row, first_answer=answer, first_finish=finish))
                initial.writerow(
                    dict(row, answer=answer, normalized_pct="", absolute_error_pp="", valid="0")
                )
            else:
                initial.writerow(row)
                if k.startswith("predict_"):
                    bands[m, i, n].append(float(row["absolute_error_pp"]))
                else:
                    values[m, i, k][n] = (float(row["normalized_pct"]), float(row["target_pct"]))
    for (m, i, n), errors in bands.items():
        assert len(errors) == 9
        values[m, i, "predict_bands"][n] = (mean(errors), 0)
    for m in MODELS:
        assert models[m]["answers"] == 12795 * MODELS[m]
        assert models[m]["valid_after"] == summary["models"][m]["valid"]
        assert models[m]["followed_up"] == summary["models"][m]["followups"]
    with gzip.open(OUT / "results.csv.gz", "rt", newline="") as src:
        for merged, published in zip(csv.DictReader(src), resolved(), strict=True):
            assert all(merged[k] == published.get(k, "") for k in FIRST + ["followup"])
    stats = dict(
        time=datetime.now(timezone.utc).isoformat(),
        n=summary["received"],
        models={m: [v["answers"], v["valid_first"]] for m, v in models.items()},
        groups=groups(values, types),
        requests=sum(r["requests"] for r in summary["models"].values()),
        complete=True,
    )
    extra = dict(
        followup="What if you had to guess? + response format",
        n=sum(v["followed_up"] for v in models.values()),
        valid=sum(v["valid_followup"] for v in models.values()),
        not_run=0,
        models={m: dict(v, by_prompt=by_prompt[m]) for m, v in models.items()},
    )
    for folder, result in [(OUT, stats), (follow, extra)]:
        (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(stats["n"], "initial scores,", extra["n"], "follow-ups,", extra["valid"], "recovered")


if __name__ == "__main__":
    publish()
