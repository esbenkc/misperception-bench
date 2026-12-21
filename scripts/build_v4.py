"""Build the cumulative v4 input release offline, preserving the original releases."""
import csv
import gzip
import hashlib
import json
import sys
import tempfile
from contextlib import contextmanager
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from survey_archive import survey_inputs
import v2data
from scripts import build_v3, v3_public_guess
from scripts.verify_baseline import DATA, V4_DATASET, key, rows, verify
from scripts.v3_reference_groups import group_id, reference

OUT = V4_DATASET
# Original gzip digest in the archived rerun manifest. The content checks below
# use the uncompressed records so a different gzip implementation is harmless.
MATCHED_SHA256 = "51437233bb7a265f9a925d5f79dc1f8e897b55020f6fae9005fccebee073ac85"


@contextmanager
def source_archives():
    """Regenerate the two archived prompt sets offline, outside the active release."""
    with tempfile.TemporaryDirectory() as tmp:
        additions = Path(tmp) / "additions"
        rerun = Path(tmp) / "rerun"
        build_v3.build(additions)
        v3_public_guess.export(rerun)
        matched = rerun / "prompts.jsonl.gz"
        expected = {
            additions / "pairs.jsonl.gz": "867a9f7f54b160aa7eb956550b68b5f6d76ec8ef025cb29dd2d9255676052586",
            matched: "979e3463f8fd6a58fed727ec8c737db78c2b10f6c1ca92a35f31f9f84777b93b",
        }
        for path, sha in expected.items():
            with gzip.open(path, "rb") as stream:
                if digest(stream.read()) != sha:
                    raise ValueError(f"Rebuilt {path.name} differs from the archive branch")
        yield {"v2.1": DATA["v2.1"], "v3": additions}, matched


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(r):
    return (r["source_id"], *key(r))


def survey_id(r):
    """One release per study, even when the source directory pools surveys."""
    if r["source_id"] in ("inflation_perceived_2025", "moreincommon_2022_2023"):
        return r["wave"]
    if r["source_id"] == "ipsos_homicide_2024":
        return "ipsos_perils_2024_report"
    return r["source_id"]


def place_id(r):
    """Separate demographic estimates from physical places, retaining regional codes."""
    unit = r["unit_id"]
    if r["unit_type"] == "group":
        if unit.startswith("US_"):
            return "USA"
        return unit.split(":")[0]
    return "USA" if unit == "US" else unit


def runnable(inputs, matched_path):
    matched = {identity(p): p for p in rows(matched_path)}
    if len(matched) != 2164:
        raise ValueError("Incomplete matched prompt archive")
    for version, folder in inputs.items():
        path = folder / "pairs.jsonl.gz"
        verify(path, json.loads((folder / "manifest.json").read_text())["sha256"][path.name])
        for p in rows(path):
            if version == "v3":
                text = matched.pop(identity(p))
                if (text["question_group"] != p["question_group"] or
                        digest(p["prompts"]["public_guess"].encode()) != text["original_prompt_sha256"] or
                        digest(text["prompt_text"].encode()) != text["prompt_sha256"]):
                    raise ValueError(identity(p))
                p["prompts"]["public_guess"] = text["prompt_text"]
            else:
                kind = reference(p) if p["track"] == "numeric" else "Answer key"
                p.update(question_group=p["item_id"], analysis_role="main", reference_kind=kind)
            p.update(source_version=version, benchmark_version="v4")
            yield p
    if matched:
        raise ValueError("Unmatched public-guess prompts")


def source_records():
    data = survey_inputs()
    paths = [data / "pairs.csv", data / "pairs_categorical.csv", data / "categorical/pairs_categorical_v1.csv"]
    for path in paths + sorted(data.glob("v[23]/*/pairs*.csv")):
        version = "v3" if path.parent.parent.name == "v3" else "v2.1"
        dictionary = path.parent / "items.yaml"
        items = v2data.read_items_yaml(dictionary) if path not in paths and dictionary.exists() else {}
        track = "categorical" if path.name.startswith("pairs_categorical") else "numeric"
        with path.open(encoding="utf-8", newline="") as stream:
            for r in csv.DictReader(stream):
                item = r["item_id"]
                if path == data / "pairs_categorical.csv" and item == "homicide_trend":
                    # The v1 loader split the homicide extract from the Ipsos report.
                    r["source_id"] = "ipsos_homicide_2024"
                r.update(track=track, question_group=group_id(item) if version == "v3" else item, source_version=version,
                         unit_id=r.get("unit_id") or r["country_iso3"],
                         unit_type=r.get("unit_type") or "country", reference_kind=reference(r))
                if items.get(item, {}).get("include_in_main") == "false":
                    reason = "source_exclusion"
                elif version == "v3" and r["unit_type"] == "region":
                    reason = "regional_breakdown"
                elif r["source_id"] in ("oecd_infe_2020", "oecd_infe_cis_2021"):
                    reason = "additional_oecd_wave"
                elif item == "immigrant_share_non_eu_born_band":
                    reason = "alternate_encoding"
                else:
                    reason = None
                yield r, reason


def assemble():
    with source_archives() as (inputs, matched):
        pairs = list(runnable(inputs, matched))
    selected = {identity(p): p for p in pairs}
    extra = []
    for r, reason in source_records():
        if reason:
            extra.append(dict(r, analysis_role="supplement", exclusion_reason=reason))
            continue
        p = selected.pop(identity(r))
        if p["question_group"] != r["question_group"]:
            raise ValueError(identity(r))
        # Restore provenance omitted by historical runners without changing any target.
        for field in ("fieldwork_start", "fieldwork_end", "definition_match", "definition_note",
                      "t_source", "t_reference_year", "truth_source", "truth_flag", "truth_note",
                      "source_file", "source_page_or_sheet", "source_page_or_table"):
            if r.get(field):
                p.setdefault(field, r[field])
    all_rows = pairs + extra
    if selected or len({identity(p) for p in all_rows}) != len(all_rows) or len(all_rows) != 11214:
        raise ValueError("Source records do not partition cleanly")
    for p in all_rows:
        p.update(survey_id=survey_id(p), place_id=place_id(p))
    return pairs, extra


def build(folder=OUT):
    pairs, extra = assemble()
    folder.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name, records in (("pairs.jsonl.gz", pairs), ("supplement.jsonl.gz", extra)):
        path = folder / name
        with gzip.GzipFile(path, "wb", mtime=0) as stream:
            for record in records:
                line = json.dumps(record, ensure_ascii=False, allow_nan=False)
                stream.write((line + "\n").encode())
        hashes[name] = digest(path.read_bytes())

    def counts(records):
        return dict(records=len(records), questions=len({p["question_group"] for p in records}),
                    sources=len({p["source_id"] for p in records}),
                    surveys=len({p["survey_id"] for p in records}),
                    waves=len({p["wave"] for p in records}),
                    places=len({p["place_id"] for p in records}),
                    question_places=len({(p["question_group"], p["place_id"]) for p in records}))

    manifest = dict(version="v4", scope="Cumulative survey inputs, no model outputs",
                    all_records=counts(pairs + extra), runnable=counts(pairs),
                    inputs={v: counts([p for p in pairs if p["source_version"] == v]) for v in DATA},
                    tracks={t: counts([p for p in pairs if p["track"] == t]) for t in ("numeric", "categorical")},
                    roles=Counter(p["analysis_role"] for p in pairs),
                    supplement=Counter(p["exclusion_reason"] for p in extra),
                    public_guess="v2.1 original and v3-public-guess-v21 rerun",
                    matched_archive_sha256=MATCHED_SHA256, sha256=hashes)
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
