"""Build reproducible cumulative releases from the frozen archives, without inference."""
import collections
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run
import v2data

SOURCES = {"v0": "v0/results.jsonl", "v1": "v1/results.jsonl.gz", "v2": "v2/results.jsonl.gz"}
MODELS = {"qwen3.5-9b", "qwen3.8-27b", "gpt-oss-20b"}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def pair_id(p):
    return p.get("track", "numeric"), p["wave"], p["item_id"], p["country_iso3"]


def encode(row):
    return (json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n").encode()


def build(version):
    dest = ROOT / "results/v3/raw_runs/cumulative" / version
    if not all((ROOT / "results" / f).is_file() for f in SOURCES.values()):
        raise FileNotFoundError("The v0–v2 source runs are on the archive branch. "
                                "Use scripts/build_cumulative_v3.py for the active dataset.")
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        stage = Path(tmp)
        pairs = {}
        prompts = {}
        with gzip.GzipFile(stage / "pairs.jsonl.gz", "wb", mtime=0) as out:
            for track, expected in [("numeric", 1238), ("categorical", 1451)]:
                rows, templates, meta = run.cumulative_track(version, track)
                require(len(rows) == expected, (track, len(rows)))
                for p in rows:
                    key = pair_id(p)
                    require(key not in pairs, ("ambiguous pair", key))
                    pairs[key] = p
                    texts = {pt: run.render_any(templates, pt, p, meta)[0] for pt in run.PROMPT_TYPES}
                    prompts[key] = texts
                    out.write(encode(dict(p, prompts=texts)))
        primary, preliminary = set(), set()
        counts = collections.Counter()
        with gzip.GzipFile(stage / "results.jsonl.gz", "wb", mtime=0, compresslevel=5) as out:
            for origin, relpath in SOURCES.items():
                path = ROOT / "results" / relpath
                with (gzip.open if path.suffix == ".gz" else open)(path, "rb") as stream:
                    for line in stream:
                        r = json.loads(line)
                        key = pair_id(r)
                        p = pairs[key]
                        require(p["origin_version"] == ("v1" if origin == "v0" else origin), key)
                        require(r.get("source_id", p["source_id"]) == p["source_id"], key)
                        pt = r["prompt_type"]
                        require(r["prompt_text"] == prompts[key][pt], ("prompt drift", origin, key, pt))
                        require(r["model_id"] in MODELS and r["sample_idx"] in range(5), key)
                        require(r.get("prompt_variant", "v1") == "v1", key)
                        cell = (key, r["model_id"], pt, r["sample_idx"])
                        seen = preliminary if origin == "v0" else primary
                        require(cell not in seen, ("duplicate", cell))
                        seen.add(cell)
                        r.update(v2data.row_fields(p))
                        r.update(benchmark_version=version, origin_version=origin, analysis_included=origin != "v0",
                                 track=p["track"], prompt_variant="v1")
                        if origin == "v0":
                            r["prompt_sha256"] = hashlib.sha256(r["prompt_text"].encode()).hexdigest()
                        if p["source_id"] == "oecd_infe_2023":
                            truth = r["truth_set_original"] if version == "v2" else r["truth_set"]
                            require(truth == p["truth_set"], ("OECD scoring mismatch", key))
                            r.update(truth_set=truth, truth_option=p["truth_option"],
                                     truth_answer_text=p["truth_answer_text"])
                            if r["answer_kind"] == "option" and r["parse_status"] == "ok":
                                r["is_correct"] = r["parsed_value"] in truth
                        counts[origin] += 1
                        out.write(encode(r))
        require(counts == {"v0": 5400, "v1": 75120, "v2": 86220}, counts)
        require(preliminary <= primary, "Missing v0 cells")
        require(len(primary) == len(pairs) * len(MODELS) * 4 * 5, "Incomplete grid")
        summary = dict(version=version, survey_rows=len(pairs), archived_responses=sum(counts.values()),
                       analysis_responses=len(primary), by_origin=counts, filter="analysis_included == true",
                       oecd_scoring="historical, for replication only" if version == "v2" else "corrected",
                       sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(stage.glob("*.gz"))})
        (stage / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n")
        for name in ("pairs.jsonl.gz", "results.jsonl.gz", "manifest.json"):
            (stage / name).replace(dest / name)
        print(version, counts, len(primary), "analysis rows")


if __name__ == "__main__":
    for release in ("v2", "v2.1"):
        build(release)
