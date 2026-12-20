"""Check frozen benchmark files and report original four-prompt coverage offline."""
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"
BASE = RESULTS / "baseline"
DATA = {"v2.1": RESULTS / "cumulative/v2.1", "v3": RESULTS / "v3"}
PROMPTS = ("plain", "official", "public_guess", "memory_check")


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {path}")


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        yield from map(json.loads, stream)


def key(r):
    return r["track"], r["wave"], r["item_id"], r["unit_id"]


def check_version(version, models, selected):
    folder = DATA[version]
    for filename, digest in json.loads((folder / "manifest.json").read_text())["sha256"].items():
        verify(folder / filename, digest)
    observations = {key(r): i for i, r in enumerate(rows(folder / "pairs.jsonl.gz"))}
    if len(observations) != {"v2.1": 2689, "v3": 2164}[version]:
        raise ValueError(f"Unexpected observation count for {version}")
    files = sorted((BASE / version).glob("*/*.jsonl.gz"))
    archive = DATA["v2.1"] / "results.jsonl.gz"
    if version == "v2.1":
        files.append(archive)
    seen = {m: bytearray(len(observations) * 20) for m in models}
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
            match = selected.get((model, version, *key(r)))
            if match is not None:
                match[f"original_{prompt}_{sample}"] = r["parsed_value"]
            stat = counts[model, r["track"], prompt, str(path.relative_to(RESULTS))]
            stat["records"] += 1
            stat["included"] += bool(r.get("analysis_included", True))
            stat["parsed"] += r["parsed_value"] is not None
    for model, cells in seen.items():
        if 0 in cells:
            raise ValueError(f"{version} {model} missing {cells.count(0)} records")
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
            for mode in ("public_guess", "imagine_dated", "imagine_undated"):
                row[f"pilot_{mode}_{r['stage']}"] = r[mode]
    if len(selected) != 311 * len(models):
        raise ValueError("Incomplete selection of pilot observations")
    return selected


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
    report = [r for version in DATA for r in check_version(version, models, selected)]
    fields = ["model", "version", "track", "question", "item", "wave", "unit", "role", "human_stat", "human_pct"]
    fields += [f"original_{prompt}_{sample}" for prompt in PROMPTS for sample in range(5)]
    fields += [f"pilot_{mode}_{stage}" for stage in ("first", "final")
               for mode in ("public_guess", "imagine_dated", "imagine_undated")]
    if any(set(row) != set(fields) for row in selected.values()):
        raise ValueError("Unmatched pilot observation or missing condition")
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
