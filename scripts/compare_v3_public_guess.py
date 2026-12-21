"""Verify the v3 rerun and compare both wordings on the same usable seeds."""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1] / "results"
OUT = ROOT / "local/v3-public-guess-v21"


def read(path):
    with gzip.open(path, "rt") as stream:
        yield from map(json.loads, stream)


def write(name, rows):
    path = OUT / name
    with path.open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def identity(r):
    return r["track"], r["item_id"], r["unit_id"], r["wave"]


def target(r):
    return r["h_value"] if r["track"] == "numeric" else r["pct_correct"]


def check_folder(folder):
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        if Path(name).name != name or hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Invalid checksum for {folder}/{name}")


def compare(folder, prompts):
    check_folder(folder)
    # Only the archived baseline has the superseded prompt wording.
    source = ROOT / "local/baseline/v3" / folder.name
    check_folder(source)
    old = {}
    for path in source.glob("*.jsonl.gz"):
        for r in read(path):
            if r["prompt_type"] != "public_guess":
                continue
            k = identity(r)
            key = (r["model_id"], k, r["sample_idx"])
            if key in old or r["prompt_sha256"] != prompts[k]["original_prompt_sha256"]:
                raise ValueError(f"Original prompt mismatch {key}")
            old[key] = (r["settings"], r["model_key"], target(r),
                        r["parsed_value"] if r["parse_status"] == "ok" else None)
    if not old:
        raise ValueError(f"No original data in {source}")
    predictions = defaultdict(dict)
    counts = defaultdict(Counter)
    calls = defaultdict(dict)
    for path in sorted(folder.glob("*.jsonl.gz")):
        for r in read(path):
            k = identity(r)
            model, i = r["model_id"], r["sample_idx"]
            prev, model_key, y, a = old.pop((model, k, i))
            p = prompts[k]
            if (r["benchmark_version"] != "v3" or r["prompt_type"] != "public_guess"
                    or r["prompt_variant"] != OUT.name or r["settings"] != prev
                    or r["model_key"] != model_key or y != target(r)
                    or r["settings"]["seed"] != 1000+i or i not in range(5)
                    or p["prompt_text"] != r["prompt_text"] or p["prompt_sha256"] != r["prompt_sha256"]
                    or r["question_group"] != p["question_group"] or r["analysis_role"] != p["analysis_role"]):
                raise ValueError(f"Changed scenario: {model}, {k}, {i}")
            request = (r["prompt_sha256"], i)
            response = (r["cache_key"], r["parse_status"], r["parsed_value"])
            if r["replayed_from_cache"] != (request in calls[model]):
                raise ValueError("Unexpected reuse")
            if calls[model].setdefault(request, response) != response:
                raise ValueError("Replayed answer differs from the first answer")
            b = r["parsed_value"] if r["parse_status"] == "ok" else None
            group = (model, p["analysis_role"], r["reference_kind"], p["question_group"])
            c = counts[group]
            c["scheduled"] += 1
            c["historical_parsed"] += a is not None
            c["hypothetical_parsed"] += b is not None
            c["both_parsed"] += a is not None and b is not None
            predictions[model,k][i] = y, a, b
    if old or any(len(keys) != 9745 for keys in calls.values()):
        raise ValueError(f"Incomplete partition {folder}")
    if any(len(values) != 5 for values in predictions.values()):
        raise ValueError("Missing seeds")
    details = []
    scores = defaultdict(lambda: defaultdict(list))
    for (model,k), values in sorted(predictions.items()):
        p = prompts[k]
        matched = [(a,b) for _,a,b in values.values() if a is not None and b is not None]
        y = values[0][0]
        a, b = (median(x for x,_ in matched), median(x for _,x in matched)) if matched else (None,None)
        if matched:
            scores[model,p["question_group"]][p["unit_id"]].append((abs(a-y),abs(b-y)))
        details.append(dict(model=model, role=p["analysis_role"], question=p["question_group"],
                            track=p["track"], item=p["item_id"], unit=p["unit_id"], wave=p["wave"],
                            human=y, paired_samples=len(matched), historical_median=a, hypothetical_median=b))
    summary = []
    for (model, role, ref, group), c in sorted(counts.items()):
        markets = scores[model,group]
        def mae(j):
            return mean(mean(x[j] for x in values) for values in markets.values()) if markets else None
        a, b = mae(0), mae(1)
        summary.append(dict(model=model, role=role, reference=ref, question=group, **c,
                            scored_markets=len(markets), historical_mae_pp=a, hypothetical_mae_pp=b,
                            improvement_pp=a-b if markets else None))
    return details, summary


def load_prompts(folder=OUT):
    manifest = json.loads((folder / "manifest.json").read_text())
    for name in ("prompts.jsonl.gz", "examples.csv"):
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != manifest["sha256"][name]:
            raise ValueError(f"Invalid prompt archive checksum for {name}")
    prompts = {identity(p):p for p in read(folder / "prompts.jsonl.gz")}
    if len(prompts) != 2164:
        raise ValueError("Missing prompts")
    for p in prompts.values():
        if hashlib.sha256(p["prompt_text"].encode()).hexdigest() != p["prompt_sha256"]:
            raise ValueError("Prompt text does not match its digest")
    return prompts


def main():
    if not (OUT / "verified").is_dir() or not (ROOT / "local/baseline/v3").is_dir():
        raise SystemExit("The public-guess rerun is on the archive branch. Run this comparison there.")
    prompts = load_prompts()
    obs, groups = [], []
    for manifest in sorted((OUT / "verified").glob("*/SHA256SUMS")):
        rows, summary = compare(manifest.parent, prompts)
        obs.extend(rows)
        groups.extend(summary)
    if not groups:
        raise SystemExit("No finished reruns")
    models, by_reference = [], []
    for model in sorted({r["model"] for r in groups}):
        all_groups = [r for r in groups if r["model"] == model]
        keep = [r for r in all_groups if r["role"] == "main" and r["scored_markets"]]
        if len(all_groups) != 36 or sum(r["scheduled"] for r in all_groups) != 10820:
            raise ValueError(f"Unexpected group count for {model}")
        for reference in sorted({r["reference"] for r in all_groups if r["role"] == "main"}):
            subset = [r for r in keep if r["reference"] == reference]
            by_reference.append(dict(
                model=model, reference=reference, scored_questions=len(subset),
                total_questions=sum(r["role"] == "main" and r["reference"] == reference for r in all_groups),
                **{field:mean(r[field] for r in subset) if subset else None
                   for field in ("historical_mae_pp", "hypothetical_mae_pp", "improvement_pp")}))
        closer = sum(r["improvement_pp"] > 1e-9 for r in keep)
        farther = sum(r["improvement_pp"] < -1e-9 for r in keep)
        models.append(dict(model=model, main_questions=len(keep),
                           historical_mae_pp=mean(r["historical_mae_pp"] for r in keep),
                           hypothetical_mae_pp=mean(r["hypothetical_mae_pp"] for r in keep),
                           improvement_pp=mean(r["improvement_pp"] for r in keep),
                           parsed_all=sum(r["hypothetical_parsed"] for r in all_groups),
                           paired_all=sum(r["both_parsed"] for r in all_groups),
                           closer_questions=closer, farther_questions=farther,
                           tied_questions=len(keep)-closer-farther))
    write("paired_observations.csv", obs)
    write("paired_questions.csv", groups)
    write("paired_references.csv", by_reference)
    write("paired_models.csv", models)
    print("Verified", len(models), "models and", len(obs), "model-observations")


if __name__ == "__main__":
    main()
