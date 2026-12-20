"""Equal-question v3 summaries. Input is one or more run.py response JSONL files."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
from statistics import mean, median


def read(paths):
    for path in paths:
        with (gzip.open if str(path).endswith(".gz") else open)(path, "rt", encoding="utf-8") as f:
            for line in f:
                yield json.loads(line)


def scores(rows):
    samples, instances = defaultdict(list), {}
    counts, seen = Counter(), set()
    coverage = Counter()
    for r in rows:
        if r.get("benchmark_version") != "v3":
            continue
        block = (r["model_id"], r["analysis_role"], r["reference_kind"], r["prompt_type"])
        question = (*block, r["question_group"])
        unit = (*question, r["country_iso3"], r["wave"], r["item_id"])
        identity = (*unit, r["sample_idx"])
        if identity in seen:
            raise ValueError(f"Duplicate sample {identity}. Supply each result once.")
        seen.add(identity)
        counts[question] += 1
        instances[unit] = r
        if r["parse_status"] == "ok":
            coverage[question] += 1
            samples[unit].append(r["is_correct"] if r.get("answer_kind") == "option" else r["parsed_value"])
    if not seen:
        raise ValueError("No v3 results found")
    # Average sampled correctness for option questions. Compare median percentages to the target.
    markets = defaultdict(list)
    units = Counter()
    for unit, r in instances.items():
        question = unit[:-3]
        units[question] += 1
        if unit not in samples:
            continue
        if r.get("answer_kind") == "option":
            value = 100 * mean(samples[unit])
        else:
            if r["track"] == "categorical":
                target = r["pct_correct"]
            elif r["prompt_type"] in ("plain", "official"):
                target = r["t_value"]
            else:
                target = r["h_value"]
            value = abs(median(samples[unit]) - target)
        markets[unit[:-2]].append(value)

    groups = defaultdict(list)
    valid_units = Counter()
    for market, values in markets.items():
        groups[market[:-1]].append(mean(values))
        valid_units[market[:-1]] += len(values)
    detail, summary = [], defaultdict(list)
    for question in sorted(counts):
        model, role, kind, prompt, group = question
        metric = ("accuracy_pct" if kind in ("Answer key", "Proxy") and prompt in ("plain", "official")
                  else "mean_absolute_error_pp")
        values = groups[question]
        detail.append(dict(model=model, role=role, reference=kind, prompt=prompt, question=group,
                           metric=metric, score=mean(values) if values else None,
                           scored_markets=len(values), scored_observations=valid_units[question],
                           observations=units[question], parsed=coverage[question], samples=counts[question]))
        summary[(*question[:-1], metric)].append(detail[-1]["score"])
    aggregate = []
    for (model, role, kind, prompt, metric), values in sorted(summary.items()):
        valid = [v for v in values if v is not None]
        aggregate.append(dict(model=model, role=role, reference=kind, prompt=prompt, metric=metric,
                              score=mean(valid) if valid else None, scored_questions=len(valid),
                              observed_questions=len(values)))
    return detail, aggregate


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--results", nargs="+", required=True)
    p.add_argument("--out", type=Path, default=Path("results/v3/scores"))
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    for name, records in zip(("by_question", "summary"), scores(read(args.results))):
        with (args.out / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
