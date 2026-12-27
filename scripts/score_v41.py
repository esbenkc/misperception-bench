"""Join verified, reused V4 responses and the new 4.1 responses by stable record ID."""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .build_v41 import model_wording, BAND_RECORD, BAND_KEYS, inflation_bands
    from .run_v41 import REMOTE, LOCAL, parse
else:
    from build_v41 import model_wording, BAND_RECORD, BAND_KEYS, inflation_bands
    from run_v41 import REMOTE, LOCAL, parse

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "results/v4"
OUT = ROOT / "results/v4.1"
MODELS = {m: 1 if m.startswith("lfm") else 5 for m in [*LOCAL, *REMOTE]}
COLS = [
    "model",
    "record",
    "prompt",
    "repeat",
    "answer",
    "normalized_pct",
    "target_pct",
    "absolute_error_pp",
    "valid",
    "followup",
    "origin",
]


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def key(r):
    return r["model"], r["record"], r["prompt"], int(r["repeat"])


def target(p, k):
    return float(p["fact_key"] if k in ("plain", "official") else p["human_pct"])


def collect(partial=False):
    prompts = {r["record"]: r for r in csv_rows(OUT / "prompts.csv")}
    original = {r["record"]: r for r in csv_rows(V4 / "rerun/prompts.csv")}
    batches = {}
    for folder in (OUT, OUT / "electricity", OUT / "bands", OUT / "ireland"):
        raw = (folder / "tasks.json").read_bytes()
        batches[folder] = (json.loads(raw), hashlib.sha256(raw).hexdigest())
    tasks = [t for batch, _ in batches.values() for t in batch]
    changed = {(i, t["prompt"]): t["text"] for t in tasks for i in t["records"]}
    assert len(changed) == sum(len(t["records"]) for t in tasks) == 3493
    for (i, k), text in changed.items():
        assert prompts[i.split(":")[0]][k] == text
    assert batches[OUT / "bands"][0][0]["records"] == [
        BAND_RECORD + ":" + letter for letter in BAND_KEYS
    ]
    band_targets = inflation_bands()
    assert sum(float(r["pct"]) for r in band_targets.values()) == 100
    follow = {key(r): r for r in csv_rows(V4 / "followup/results.csv")}
    seen = set()
    counts = defaultdict(Counter)
    tmp = OUT / "results.csv.tmp"
    with tmp.open("w", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, fieldnames=COLS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()

        def save(row):
            m, i, k, rep = key(row)
            assert 1 <= rep <= MODELS[m] and prompts[i][k.split("_")[0]] and key(row) not in seen
            seen.add(key(row))
            w.writerow(row)
            counts[m][row["origin"]] += 1
            counts[m]["valid"] += int(row["valid"])
            counts[m]["followups"] += bool(row["followup"])

        for r in csv_rows(V4 / "rerun/results.csv"):
            m, i, k, rep = key(r)
            if i not in prompts or (i, k) in changed:
                continue
            assert prompts[i][k] == model_wording(original[i], k)
            assert all(
                prompts[i][f] == original[i][f]
                for f in ["question_id", "human_pct", "fact_key", "scale"]
            )
            if r["valid"] == "0" and key(r) in follow:
                r = follow[key(r)]
            save(dict(r, origin="v4", followup=r.get("followup", "")))

        for m, repeats in MODELS.items():
            for folder, (batch, digest) in batches.items():
                path = folder / (m + ".jsonl")
                if not path.exists() and partial:
                    continue
                assert path.with_suffix(".sha256").read_text().strip() == digest
                with path.open() as f:
                    for line in f:
                        if partial and not line.endswith("\n"):
                            break
                        r = json.loads(line)
                        t = batch[r["task"]]
                        k = t["prompt"]
                        ids = t["records"]
                        assert (
                            parse(r["answer"], len(ids), "negative number for a decrease" in t["text"])
                            == r["values"]
                        )
                        counts[m]["requests"] += 1
                        counts[m]["cost_usd"] += r["cost"]
                        for j, i in enumerate(ids):
                            value = r["values"][j] if r["values"] is not None else None
                            i, _, band = i.partition(":")
                            if band:
                                assert i == BAND_RECORD and k == "predict" and band in BAND_KEYS
                            y = float(band_targets[band]["pct"]) if band else target(prompts[i], k)
                            save(
                                dict(
                                    model=m,
                                    record=i,
                                    prompt=f"{k}_{band}" if band else k,
                                    repeat=r["repeat"],
                                    answer=r["answer"],
                                    normalized_pct=value,
                                    target_pct=y,
                                    absolute_error_pp=round(abs(value - y), 8)
                                    if value is not None
                                    else None,
                                    valid=int(value is not None),
                                    followup=r["followup"],
                                    origin="4.1",
                                )
                            )
            if not partial:
                assert counts[m]["requests"] == len(tasks) * repeats
    expected = sum(MODELS.values()) * sum(
        bool(p[k])
        for p in prompts.values()
        for k in ("plain", "official", "memory", "people", "predict")
    )
    expected += (len(BAND_KEYS) - 1) * sum(MODELS.values())
    assert expected == 460620
    if not partial:
        assert len(seen) == expected
    summary = dict(complete=len(seen) == expected, expected=expected, received=len(seen), models=counts)
    print(json.dumps(summary, indent=2))
    prefix = "partial" if partial else "results"
    dest = OUT / (prefix + ".csv.gz")
    with dest.with_suffix(".gz.tmp").open("wb") as f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=5) as z:
            z.write(tmp.read_bytes())
    dest.with_suffix(".gz.tmp").replace(dest)
    tmp.unlink()
    (OUT / (prefix + ".json")).write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--partial", action="store_true")
    collect(parser.parse_args().partial)
