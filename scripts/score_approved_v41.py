"""Validate all approved reruns. Preserve exact first answers and retries."""

from collections import Counter
import hashlib
import json
import re

if __package__:
    from .approved_v41 import prepare, FOLDER
    from .build_v41 import OUT, read, write
    from .recover_v41 import allocation, scalar, unwrap
    from .run_v41 import parse_task
    from .score_v41 import MODELS, target
    from .survey_bands_v41 import batch, score
else:
    from approved_v41 import prepare, FOLDER
    from build_v41 import OUT, read, write
    from recover_v41 import allocation, scalar, unwrap
    from run_v41 import parse_task
    from score_v41 import MODELS, target
    from survey_bands_v41 import batch, score


def decode(t, ref, raw):
    direct = parse_task(raw, t)
    if direct is not None:
        return direct if t["prompt"] == "predict" else direct[0]
    if t["prompt"] == "predict":
        return allocation(raw, ref["options"])
    if "letters" in t:
        choice = unwrap(raw).strip().upper()
        if re.fullmatch(r"[A-Z][.)]?", choice) and choice[0] in t["letters"]:
            return choice[0]
        return None
    return scalar(raw)


def evaluate(t, p, ref, row):
    k = t["prompt"]
    result = dict(
        model=row["model"],
        record=p["record"],
        prompt=k,
        repeat=row["repeat"],
        first_answer=row["first"] if row["followup"] else row["answer"],
        followup=row["followup"],
        answer=row["answer"],
        attempt="",
        valid=0,
        value="",
        comparison="",
        metric="",
        error="",
        recovered=0,
    )
    assert parse_task(row["answer"], t) == row["values"]
    if k == "predict":
        result.update(comparison=json.dumps(ref["shares"]), metric="mean_absolute_error_pp")
    elif "letters" in t and p["human_statistic"] == "Band median":
        result.update(comparison=f"{float(p['human_pct']):g}%", metric="distance_in_options")
    else:
        result.update(comparison=target(p, k), metric="absolute_error_pp")
    # Keep strict follow-up successes. Relax formatting only for otherwise invalid pairs.
    fields = ["first_answer"]
    if row["followup"]:
        fields = ["answer"] if row["values"] is not None else ["first_answer", "answer"]
    for field in fields:
        raw = result[field]
        value = decode(t, ref, raw)
        if value is None:
            continue
        result.update(
            value=json.dumps(value) if isinstance(value, list) else value,
            valid=1,
            attempt="first" if field == "first_answer" else "followup",
            recovered=int(parse_task(raw, t) is None),
        )
        if k == "predict" or "letters" in t:
            metrics = score(t, ref, str(result["value"]))
            result["error"] = metrics[result["metric"]]
        else:
            result["error"] = abs(value - result["comparison"])
        break
    return result


def collect():
    raw = (FOLDER / "tasks.json").read_bytes()
    tasks = json.loads(raw)
    assert tasks == prepare()
    _, targets = batch()
    prompts = {r["record"]: r for r in read(OUT / "prompts.csv")}
    results = []
    for model, count in MODELS.items():
        path = FOLDER / (model + ".jsonl")
        if not path.exists():
            print(model, "pending")
            continue
        assert path.with_suffix(".sha256").read_text() == hashlib.sha256(raw).hexdigest()
        seen = set()
        scores = []
        for line in path.read_text().splitlines():
            r = json.loads(line)
            j = r["task"]
            key = j, r["repeat"]
            assert 0 <= j < len(tasks) and 1 <= r["repeat"] <= count and key not in seen
            seen.add(key)
            t = tasks[j]
            i = t["records"][0].split(":")[0]
            scores.append(evaluate(t, prompts[i], targets.get(i), dict(r, model=model)))
        scores.sort(key=lambda x: (int(x["record"]), x["prompt"], x["repeat"]))
        print(model, len(scores), Counter(x["prompt"] for x in scores if not x["valid"]))
        results.extend(scores)
    return results


def coverage(rows):
    return dict(
        received=len(rows),
        valid=sum(x["valid"] for x in rows),
        followups=sum(bool(x["followup"]) for x in rows),
        recovered=sum(x["recovered"] for x in rows),
        targets=len({(x["model"], x["record"], x["prompt"]) for x in rows}),
        scored_targets=len({(x["model"], x["record"], x["prompt"]) for x in rows if x["valid"]}),
    )


if __name__ == "__main__":
    results = collect()
    total = len(prepare()) * sum(MODELS.values())
    print(len(results), "of", total, "received,", sum(x["valid"] for x in results), "valid")
    if len(results) == total:
        write(FOLDER / "results.csv", results)
        conditions = sorted({x["prompt"] for x in results})
        summary = dict(
            total=coverage(results),
            conditions={k: coverage([x for x in results if x["prompt"] == k]) for k in conditions},
            models={},
        )
        for model in MODELS:
            rows = [x for x in results if x["model"] == model]
            summary["models"][model] = dict(
                **coverage(rows),
                conditions={k: coverage([x for x in rows if x["prompt"] == k]) for k in conditions},
            )
        (FOLDER / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
