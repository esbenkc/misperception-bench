#!/usr/bin/env bash
# Run on the Pod once the detached GGUF queue has acquired job.lock.
set -euo pipefail
cd /workspace/misperception
d=runs/v2.1-gguf
test -d "$d"
partition=${1:-full}
case "$partition" in full|primary|nemotron|qwen4) ;; *) exit 2;; esac
exec 9>"$d/postprocess.lock"
flock -n 9
exec 8>>job.lock
flock 8
if [[ ! -s "$d/SHA256SUMS" ]]; then
  echo "Incomplete queue. Resuming missing checkpoints once."
  flock -u 8
  if [[ "$partition" == full ]]; then
    .venv/bin/python -u study/scripts/run_gguf.py --start >> "$d/job.log" 2>&1
  else
    .venv/bin/python -u study/scripts/resume_partition.py "$partition" >> "$d/job.log" 2>&1
  fi
  flock 8
fi
(cd "$d" && sha256sum -c SHA256SUMS)
.venv/bin/python - "$partition" <<'PY'
from pathlib import Path
import gzip, json, collections, csv, shutil, sys
d = Path("runs/v2.1-gguf")
settings = json.loads((d / "settings.json").read_text())
expected = {"primary": {"sea-lion-v5-9b", "lfm2.5-24b-a2b"},
            "nemotron": {"nemotron-3.5-bolt-e4b"}, "qwen4": {"qwen4-35b-a3b"}}
expected["full"] = set.union(*expected.values())
assert {m["model_id"] for m in settings["models"]} == expected[sys.argv[1]]
assert len(settings["models"]) == len(expected[sys.argv[1]])
with (d / "quality.csv.tmp").open("w") as stats, (d / "results.jsonl.gz.tmp").open("wb") as combined:
    w = csv.writer(stats)
    w.writerow(["model", "track", "prompt", "rows", "parsed", "truncated", "other_unparsed"])
    for m in settings["models"]:
        for track, (n, distinct) in settings["tracks"].items():
            path = d / (m["model_id"] + "-" + track + ".jsonl.gz")
            keys, seen, counts = set(), set(), collections.defaultdict(collections.Counter)
            with gzip.open(path) as f:
                for r in map(json.loads, f):
                    assert r["model_id"] == m["model_id"] and r["benchmark_version"] == "v2.1"
                    assert r["track"] == track and r["analysis_included"]
                    assert r["settings"]["revision"] == m["revision"]
                    assert r["sample_idx"] in range(5) and r["settings"]["seed"] == 1000 + r["sample_idx"]
                    assert r["replayed_from_cache"] == (r["cache_key"] in keys)
                    keys.add(r["cache_key"])
                    identity = tuple(r[k] for k in ("wave", "item_id", "country_iso3", "prompt_type", "sample_idx"))
                    assert identity not in seen
                    seen.add(identity)
                    counts[r["prompt_type"]][r["parse_status"]] += 1
            assert len(seen) == n and len(keys) == distinct
            assert set(counts) == {"plain", "official", "public_guess", "memory_check"}
            for pt, c in sorted(counts.items()):
                assert sum(c.values()) == n // 4
                w.writerow([m["model_id"], track, pt, n // 4, c["ok"], c["truncated"], n // 4 - c["ok"] - c["truncated"]])
            with path.open("rb") as f:
                shutil.copyfileobj(f, combined)
for name in ("quality.csv", "results.jsonl.gz"):
    (d / (name + ".tmp")).replace(d / name)
print("Verified", 53780 * len(settings["models"]), "model responses")
PY
cd study
out=../"$d"
../.venv/bin/python metrics_v2.py --results "$out/results.jsonl.gz" --out "$out/metrics.md"
../.venv/bin/python metrics_categorical.py --results "$out/results.jsonl.gz" --out "$out/metrics_categorical.md"
cd "$out"
sha256sum results.jsonl.gz quality.csv settings.json metrics.md metrics_categorical.md > REPORTS.sha256.tmp
mv REPORTS.sha256.tmp REPORTS.sha256
echo "FINISHED"
