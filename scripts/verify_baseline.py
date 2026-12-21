"""Check frozen benchmark files and report original four-prompt coverage offline."""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results/v3/raw_runs"
BASE = RESULTS / "baseline"
DATA = {"v2.1": RESULTS / "cumulative/v2.1", "v3": RESULTS.parent / "dataset"}
PROMPTS = ("plain", "official", "public_guess", "memory_check")
ORIGINAL = ("plain", "official", "memory_check")
PILOT = ("public_guess", "imagine_dated", "imagine_undated")


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {path}")


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        yield from map(json.loads, stream)


def key(r):
    return r["track"], r["wave"], r["item_id"], r["unit_id"]


def check_version(version, models, selected, retry_hits, full_coverage):
    folder = DATA[version]
    for filename, digest in json.loads((folder / "manifest.json").read_text())["sha256"].items():
        verify(folder / filename, digest)
    pairs = [p for p in rows(folder / "pairs.jsonl.gz") if p.get("source_version", version) == version]
    observations = {key(r): i for i, r in enumerate(pairs)}
    if len(observations) != {"v2.1": 2689, "v3": 2164}[version]:
        raise ValueError(f"Unexpected observation count for {version}")
    files = sorted((BASE / version).glob("*/*.jsonl.gz"))
    recovered = set()
    for path in (BASE / "retries").glob(f"*/{version}/*/attempts.jsonl.gz"):
        for attempt in rows(path):
            if attempt["status"] == "ok" and attempt["value"] is not None:
                recovered.add((attempt["model_id"], attempt["cache_key"]))
    archive = DATA["v2.1"] / "results.jsonl.gz"
    if version == "v2.1":
        files.append(archive)
    seen = {m: bytearray(len(observations) * 20) for m in models}
    parsed = {m: bytearray(len(observations) * 4) for m in models}
    counts = defaultdict(Counter)
    for path in files:
        for r in rows(path):
            model = r["model_id"]
            if path == archive and (model != "gpt-oss-20b" or not r["analysis_included"]):
                continue
            sample = r["sample_idx"]
            if r["benchmark_version"] != version or sample not in range(5):
                raise ValueError(f"Invalid version or sample in {path}")
            prompt = r["prompt_type"]
            index = observations[key(r)] * 20 + PROMPTS.index(prompt) * 5 + sample
            if seen[model][index]:
                raise ValueError(f"Duplicate {model}, {key(r)}, {prompt}, {sample}")
            seen[model][index] = 1
            if r["parsed_value"] is not None:
                parsed[model][index // 5] += 1
            match = selected.get((model, version, *key(r)))
            if match is not None:
                match[f"original_{prompt}_{sample}"] = r["parsed_value"]
                if (model, r["cache_key"]) in recovered:
                    retry_hits[model, version, match["question"]].add(prompt)
            stat = counts[model, r["track"], prompt, str(path.relative_to(RESULTS))]
            stat["records"] += 1
            stat["included"] += bool(r.get("analysis_included", True))
            stat["parsed"] += r["parsed_value"] is not None
    for model, cells in seen.items():
        if 0 in cells:
            raise ValueError(f"{version} {model} missing {cells.count(0)} records")
    for model in sorted(models):
        for i, pair in enumerate(pairs):
            entry = dict(model=model, version=version, track=pair["track"],
                         question=pair.get("question_group") or pair["item_id"],
                         item=pair["item_id"], unit=pair["unit_id"], wave=pair["wave"],
                         samples_per_prompt=5)
            for j, prompt in enumerate(PROMPTS):
                entry[prompt+"_parsed"] = parsed[model][4*i+j]
            full_coverage.append(entry)
    for (model, track, prompt, path), stat in sorted(counts.items()):
        yield dict(version=version, model=model, track=track, prompt=prompt,
                   records=stat["records"], included=stat["included"],
                   parsed=stat["parsed"], file=path)


def selected_questions(models):
    with (RESULTS / "perspective/pilot.csv").open() as f:
        questions = {(r["version"], r["track"], r["question"]): r for r in csv.DictReader(f)}
    selected = {}
    with (RESULTS / "perspective/by_question.csv").open() as f:
        for r in csv.DictReader(f):
            p = questions[r["version"], r["track"], r["question"]]
            k = (r["model"], r["version"], r["track"], r["wave"], p["item"], r["unit"])
            row = selected.setdefault(k, dict(model=r["model"], version=r["version"],
                track=r["track"], question=r["question"], item=p["item"], wave=r["wave"],
                unit=r["unit"], role=r["role"], human_stat=r["human_stat"], human_pct=r["human_pct"]))
            for mode in PILOT:
                row[f"pilot_{mode}_{r['stage']}"] = r[mode]
    if len(selected) != 311 * len(models):
        raise ValueError("Incomplete selection of pilot observations")
    return selected


def write_six_prompt_audit(selected, retry_hits):
    audit = []
    for r in selected.values():
        entry = {k: r[k] for k in ("model", "version", "track", "question", "item", "unit", "wave", "role")}
        entry["types_attempted"] = 6
        recovered = retry_hits[r["model"], r["version"], r["question"]]
        for mode in ORIGINAL:
            entry[mode] = sum(r[f"original_{mode}_{i}"] is not None for i in range(5))
        for stage in ("first", "final"):
            for mode in PILOT:
                entry[f"{mode}_{stage}"] = int(r[f"pilot_{mode}_{stage}"] != "")
            missing = [mode for mode in ORIGINAL if not entry[mode]]
            missing += [mode for mode in PILOT if not entry[f"{mode}_{stage}"]]
            entry[f"missing_{stage}"] = "|".join(missing)
            entry[f"complete_{stage}"] = int(not missing)
        # Report whether separate, same-runtime retry files contain answers.
        # Never substitute them into the six primary conditions.
        extra = [mode for mode in missing if mode in ORIGINAL and mode in recovered]
        entry["separate_retry_available"] = "|".join(extra)
        entry["missing_even_with_retries"] = "|".join(mode for mode in missing if mode not in extra)
        audit.append(entry)
    with (RESULTS / "perspective/six_prompt_coverage.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=audit[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(audit)


def main():
    for pattern in ("SHA256SUMS", "REPORTS.sha256"):
        for manifest in BASE.rglob(pattern):
            for line in manifest.read_text().splitlines():
                digest, name = line.split()
                verify(manifest.parent / name, digest)
    models = {p.parent.name for p in (RESULTS / "perspective/verified").glob("*/SHA256SUMS")}
    if len(models) != 8:
        raise ValueError("Expected eight pilot models")
    selected = selected_questions(models)
    retry_hits = defaultdict(set)
    full_coverage = []
    report = [r for version in DATA
              for r in check_version(version, models, selected, retry_hits, full_coverage)]
    with (BASE / "by_observation.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=full_coverage[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(full_coverage)
    fields = ["model", "version", "track", "question", "item", "wave", "unit", "role", "human_stat", "human_pct"]
    fields += [f"original_{prompt}_{sample}" for prompt in PROMPTS for sample in range(5)]
    fields += [f"pilot_{mode}_{stage}" for stage in ("first", "final")
               for mode in ("public_guess", "imagine_dated", "imagine_undated")]
    if any(set(row) != set(fields) for row in selected.values()):
        raise ValueError("Unmatched pilot observation or missing condition")
    write_six_prompt_audit(selected, retry_hits)
    with (RESULTS / "perspective/combined_questions.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(selected.values())
    with (BASE / "coverage.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=report[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(report)
    print("Verified", sum(r["records"] for r in report), "original benchmark records")


if __name__ == "__main__":
    main()
