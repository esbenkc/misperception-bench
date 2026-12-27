"""Rebuild the offline question review from the versioned inventory, prompts and scores."""

import argparse
import csv
import gzip
import json
from pathlib import Path

from survey_bands_v41 import variant
from build_v41 import (
    mic_edits,
    ageing_edits,
    DATA,
    OUT,
    BAND_KEYS,
    BAND_RECORD,
    PROMPTS,
    inflation_bands,
    read,
)


def score_rows(partial):
    if partial:
        with gzip.open(OUT / "partial.csv.gz", "rt", newline="") as stream:
            yield from csv.DictReader(stream)
    else:
        from recover_v41 import rescored

        yield from rescored()


def apply_approved(data, models):
    """Replace only the exact edited conditions once the full batch is available."""
    folder = OUT / "approved"
    if not (folder / "results.csv").exists():
        return 0
    tasks = json.loads((folder / "tasks.json").read_text())
    expected = {
        (i, k): text for i, p in data.items() for k, text in p.get("approved_edits", {}).items()
    }
    assert {(t["records"][0].split(":")[0], t["prompt"]): t["text"] for t in tasks} == expected
    for (i, k), text in expected.items():
        p = data[i]
        p[k] = text
        p["fresh"] = True
        for j in range(len(models)):
            p["values"][k + str(j)] = []
    seen = set()
    for r in read(folder / "results.csv"):
        i, k, m, repeat = r["record"], r["prompt"], r["model"], int(r["repeat"])
        key = i, k, m, repeat
        assert key not in seen and (i, k) in expected
        seen.add(key)
        assert 1 <= repeat <= (1 if m.startswith("lfm") else 5)
        value = None
        if r["valid"] == "1":
            if k == "people" and "band_shares" in data[i]:
                value = r["value"]
            else:
                value = json.loads(r["value"])
        data[i]["values"][k + str(models.index(m))].append(value)
    assert len(seen) == len(expected) * sum(1 if m.startswith("lfm") else 5 for m in models)
    for p in data.values():
        if p.pop("approved_edits", None):
            p["rerun_complete"] = True
    return len(seen)


def build(partial=False):
    prefix = "partial" if partial else "summary"
    summary = json.loads((OUT / (prefix + ".json")).read_text())
    if not partial and not summary["complete"]:
        raise ValueError("Complete results required")
    config = json.loads((OUT / "review.json").read_text())
    models = config["models"]
    old = {p["record"]: p for p in read(OUT.parent / "v4/rerun/prompts.csv")}
    data = {}
    for p, r in zip(read(OUT / "prompts.csv"), read(DATA / "v4.1.csv"), strict=True):
        i = p["record"]
        assert p["question_id"] == r["question_id"] and p["country"] == r["country"]
        original = old.get(i, {})
        sent = {
            k: original[k]
            for k in PROMPTS
            if " [READ LIST]" in original.get(k, "") or " Write in " in original.get(k, "")
        }
        for key in (
            "study",
            "ground_truth_data_type",
            "fieldwork_answer",
            "fieldwork_year",
            "fieldwork_match",
            "survey_year",
            "fieldwork_start",
            "mode",
            "response_option",
            "wave",
            "survey_name",
            "wording_status",
        ):
            p[key] = r[key]
        notes = (
            r["sample_note"] if not original else r["fieldwork_notes"] or r["survey_source_detail"]
        )
        if p["output_data_type"] == "Percentage allocation":
            notes = "One joint response, scored by category. " + notes
        if p["output_data_type"] == "Multi-select":
            p["question"] += " [" + r["response_option"] + "]"
        if i == BAND_RECORD:
            p["bands"] = inflation_bands()
        p.update(
            sent=sent,
            values={},
            notes=notes,
            group=r["respondent_group"],
            response_options=json.loads(r["response_options"] or "[]"),
            review=[],
            status=0 if i in config["priority"] else 1,
            fresh=any(
                p[k] != original.get(k, "") and k not in sent and (i, k) != (BAND_RECORD, "predict")
                for k in PROMPTS
            ),
        )
        if p["survey_id"] == "moreincommon":
            # Approved for future runs. Keep the scored prompts intact.
            year, p["approved_edits"] = mic_edits(p, r)
            p["notes"] += f" The approved prompt uses {year} as a time cue. Exact wave unconfirmed."
        if edits := ageing_edits(p):
            p["approved_edits"] = edits
        bands = variant(p, r)
        if bands:
            p["approved_edits"] = {k: bands[k] for k in ("people", "predict")}
            p["response_options"] = bands["options"]
            p["band_shares"] = bands["shares"]
        data[i] = p
    for flag, ids in config["flags"].items():
        for i in ids:
            item = data[str(i)]
            if flag == "Alternate answer" and item["question_id"] == "oecd_qk3_time_value_money":
                item["notes"] += (
                    " The model predicts option C. OECD also credits a spontaneous"
                    " ‘it depends’ response that respondents were not shown."
                    " The published share correct may therefore exceed the share choosing C."
                )
                continue
            if flag == "Follow-up" and item["question_id"] == "men_born_abroad_share":
                item["notes"] += " The standalone model adaptation was retained as reviewed."
                continue
            if flag == "Age threshold" and "approved_edits" in item:
                continue
            if flag == "Bands" and "band_shares" in item:
                continue
            if item["survey_id"] == "moreincommon" and flag in {"US context", "Dates"}:
                continue
            if flag in {
                "Reference year",
                "Approximate comparison",
                "Political identity",
                "Irish proxy",
                "Anchor",
                "Linked items",
                "Blank field",
            } or (flag == "Bands" and i == 433):
                message = config["concerns"][flag]
                if flag == "Blank field":
                    message = "The published inflation item contains a numeric entry field."
                if flag == "Bands":
                    message = "UK People uses a number. Predict covers the original response bands."
                item["notes"] = (item["notes"] + " " + message).strip()
            else:
                item["review"].append(flag)
    n = recovered = 0
    band_values = {}
    for row in score_rows(partial):
        n += 1
        prompt, _, band = row["prompt"].partition("_")
        recovered += bool(row.get("attempt"))
        p = data[row["record"]]
        value = None
        if row["valid"] == "1":
            value = float(row["normalized_pct"])
        if band:
            parts = band_values.setdefault((row["model"], row["repeat"]), {})
            parts[band] = value
            if len(parts) < len(BAND_KEYS):
                continue
            value = [parts[label] for label in BAND_KEYS]
            if None in value:
                assert all(v is None for v in value)
                value = None
        p["values"].setdefault(prompt + str(models.index(row["model"])), []).append(value)
    assert n == summary["received" if partial else "n"]
    calls = (
        sum(m.get("requests", 0) for m in summary["models"].values())
        if partial
        else summary["requests"]
    )
    updated = apply_approved(data, models) if not partial else 0
    payload = json.dumps(
        [list(data.values()), models, PROMPTS, config["concerns"]],
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")
    template = Path(__file__).with_suffix(".html").read_text()
    if updated:
        template = template.replace(
            "__COUNT__ of 118,260 new model calls loaded",
            f"{updated:,} approved rerun calls loaded",
        )
    if recovered:
        template = template.replace(
            "new model calls loaded",
            f"new model calls loaded · {recovered:,} previously unscored entries recovered",
        )
    inventory = next(
        line
        for line in (DATA / "v4.1.html").read_text().splitlines()
        if line.startswith("let rows=")
    )
    return (
        template.replace("__INVENTORY__", inventory)
        .replace("__COUNT__", f"{calls:,}")
        .replace("__PAYLOAD__", payload)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--output", type=Path, default=OUT / "review.html")
    args = parser.parse_args()
    args.output.write_text(build(args.partial))
