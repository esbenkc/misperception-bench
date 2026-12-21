"""Freeze v3 additions for inference and human review, without calling a model."""
import collections
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from survey_archive import survey_inputs
import run
import v3data

DEST = ROOT / "results/local/v3"
TITLES = {
    "perceived_share_cc": "How do people think their fellow citizens divide across five views on climate change?",
    "eib_q10": "Which actions help mitigate climate change? Five retained actions are scored separately.",
}


def write_line(stream, obj):
    stream.write((json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n").encode())


def build(dest=DEST):
    dest.mkdir(exist_ok=True, parents=True)
    questions = collections.defaultdict(list)
    manifest = {"version": "v3", "scope": "new questions only", "tracks": {}}
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        stage = Path(tmp)
        with gzip.GzipFile(stage / "pairs.jsonl.gz", "wb", mtime=0) as pairs, \
             gzip.GzipFile(stage / "prompts.jsonl.gz", "wb", mtime=0) as prompts:
            for track in v3data.SMOKE:
                rows = list(v3data.rows(track))
                seen = set()
                for p in rows:
                    rendered = {pt: v3data.render(p, pt)[0] for pt in run.PROMPT_TYPES}
                    for pt, text in rendered.items():
                        if not text or any(s in text for s in ("{", "}", "(OUR COUNTRY)", "...", "not_correct")):
                            raise ValueError((p["item_id"], pt))
                        if text not in seen:
                            write_line(prompts, {"track": track, "prompt_type": pt, "prompt_text": text,
                                                "prompt_sha256": hashlib.sha256(text.encode()).hexdigest()})
                            seen.add(text)
                    write_line(pairs, dict(p, prompts=rendered))
                    questions[p["question_group"]].append(p)
                manifest["tracks"][track] = dict(
                    questions=len({r["question_group"] for r in rows}), observations=len(rows),
                    items=len({r["item_id"] for r in rows}), distinct_prompts=len(seen),
                    calls_at_five_samples=len(seen)*5, result_rows_at_five_samples=len(rows)*20)
        with (survey_inputs() / "v3" / "question_references.csv").open(encoding="utf-8") as src:
            expected = {r["question_group"]: int(r["country_rows"]) for r in csv.DictReader(src)
                        if r["new_vs_v21"] == "True" and int(r["country_rows"])}
        expected["immigrant_share_non_eu_born"] -= 27
        if len(expected) != 36 or expected != {k: len(v) for k, v in questions.items()}:
            raise ValueError("Coverage changed. Review question references before publishing.")
        header = ["question_group", "track", "reference_kind", "analysis_role", "survey_name",
                  "example_question", "example_market", "markets", "components", "item_ids",
                  "example_item", "example_wave", "example_plain_prompt", "example_reference",
                  "example_public_guess_prompt", "example_human_pct"]
        with (stage / "questions.csv").open("w", newline="", encoding="utf-8") as out, \
             (stage / "questions.jsonl").open("wb") as examples:
            w = csv.DictWriter(out, fieldnames=header, lineterminator="\n")
            w.writeheader()
            for group, rr in sorted(questions.items()):
                p = rr[0]
                components = {}
                for r in rr:
                    components.setdefault(r["item_id"], r)
                record = {k: p[k] for k in header[:5]}
                record.update(example_question=TITLES.get(group, p["question_wording"]),
                              example_market=p["country"], markets=len({r["country_iso3"] for r in rr}),
                              components=len(components), item_ids=" | ".join(components))
                ref = p.get("t_value")
                if p["track"] == "categorical":
                    ref = next(label for label, value in p["option_map"].items() if value == p["truth_option"])
                record.update(example_item=p["item_id"], example_wave=p["wave"],
                              example_plain_prompt=v3data.render(p, "plain")[0],
                              example_reference=ref, example_public_guess_prompt=v3data.render(p, "public_guess")[0],
                              example_human_pct=p.get("h_value", p.get("pct_correct")))
                w.writerow(record)
                examples_by_item = []
                for r in components.values():
                    examples_by_item.append(dict(item_id=r["item_id"], country=r["country"], wave=r["wave"],
                        human=r.get("h_value", r.get("pct_correct")), reference=r.get("t_value", r.get("truth_option")),
                        prompts={pt: v3data.render(r, pt)[0] for pt in run.PROMPT_TYPES}))
                write_line(examples, dict(record, examples=examples_by_item))
        manifest.update(questions=len(questions), markets=len({r["country_iso3"] for rr in questions.values() for r in rr}),
                        reference_counts=dict(collections.Counter(rr[0]["reference_kind"] for rr in questions.values())),
                        sha256={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(stage.iterdir())})
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        for name in [*manifest["sha256"], "manifest.json"]:
            (stage / name).replace(dest / name)
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
