"""Recover only otherwise unscored answers, without changing the original run."""

import argparse
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

if __package__:
    from .build_v41 import BAND_KEYS, BAND_RECORD
    from .score_v41 import OUT, csv_rows, key

else:
    from build_v41 import BAND_KEYS, BAND_RECORD
    from score_v41 import OUT, csv_rows, key


NUMBER = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
RECOVERY = OUT / "recovery"
FIELDS = [
    "model",
    "record",
    "prompt",
    "repeat",
    "attempt",
    "answer",
    "normalized_pct",
    "target_pct",
    "absolute_error_pp",
    "valid",
]


def unwrap(text):
    text = text.strip().replace("−", "-").replace("٪", "%")
    for pattern in (
        r"```(?:json|text)?\s*(.*?)\s*```",
        r"<answer>(.*?)</answer>",
        r"(?:answer|final answer|my guess)\s*:\s*(.+)",
        r"\*\*(.+)\*\*",
        r"\*([^*]+)\*",
        r"`([^`]+)`",
        r"\\boxed\{([^{}]+)\}",
    ):
        m = re.fullmatch(pattern, text, re.I | re.S)
        if m:
            text = m[1].strip()
    return text


def scalar(text, scale=100, signed=False):
    """Require one complete numeric response. Never extract numbers from a rationale."""
    s = unwrap(text.strip().rstrip("\u202c"))
    # Accept a single explicitly presented estimate. Ignore dates, never a second estimate.
    if ("\n" in s or "**" in s) and not re.search(
        r"\b(?:instead|correction|incorrect|retract|withdraw|disregard)\b", s, re.I
    ):
        clean = re.sub(r"\b(?:19|20)[0-9]{2}\b", "", s)
        if len(re.findall(NUMBER, clean)) == 1:
            marked = re.fullmatch(
                rf"(?:[^*]*?(?:was|is|approximately|around|:|say)\s+)?\*\*({NUMBER}\s*%?)\*\*(?:\.|\s+percent\.?|\s*\n\n[^*]+)?",
                s,
                re.S | re.I,
            )
            block = re.fullmatch(
                rf"({NUMBER}%?)\s*\n\n\(?(?:Note:|This is|To be clear:).*", s, re.S | re.I
            )
            if marked or block:
                s = (marked or block)[1].strip()
    match = re.fullmatch(rf"(?:(?:about|approximately)\s+)?({NUMBER})\s*(%|percent)?\.?", s, re.I)
    if not match or (match[2] and scale != 100):
        return None
    x = float(match[1])
    if not math.isfinite(x) or (not signed and not 0 <= x <= scale) or (signed and x < -100):
        return None
    return round(x * (100 / scale), 10)


def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Repeated key")
    return dict(pairs)


def allocation(text, labels):
    """Only complete, unambiguous vectors. No imputation, clipping or rescaling."""
    try:
        raw = json.loads(unwrap(text), object_pairs_hook=unique_keys)
        if isinstance(raw, dict):
            letters = list("ABCDEFGHI"[: len(labels)])
            aliases = ["asylum_seekers", "family_members", "students_dependants", "workers_dependants"]
            if labels == [
                "Asylum seekers, refugees and humanitarian pathways",
                "Immigrants joining family members",
                "Students and their dependants",
                "Workers and their dependants",
            ] and set(raw) == set(aliases):
                raw = [raw[k] for k in aliases]
            elif set(raw) == set(letters):
                raw = [raw[k] for k in letters]
            elif set(raw) == set(labels) and len(set(labels)) == len(labels):
                raw = [raw[k] for k in labels]
            else:
                return None
        if not isinstance(raw, list) or len(raw) != len(labels):
            return None
        if any(type(v) not in (int, float) or not 0 <= v <= 100 for v in raw):
            return None
        if abs(sum(raw) - 100) > 1e-6:
            return None
        return raw
    except (ValueError, OverflowError):
        return None


def components():
    mapping = {}
    for t in json.loads((OUT / "tasks.json").read_text()):
        ids = t["records"]
        if len(ids) == 1:
            continue
        labels = re.findall(r"^[A-E]\) (.+)$", t["text"], re.M)
        assert len(labels) == len(ids)
        for j, i in enumerate(ids):
            mapping[i, t["prompt"]] = (labels, j)
    for j, letter in enumerate(BAND_KEYS):
        mapping[BAND_RECORD, "predict_" + letter] = (list(BAND_KEYS), j)
    return mapping


def recover(row, prompt, component):
    assert row["valid"] == "0"
    # Fixed precedence, independent of the benchmark answer or proximity to it.
    for attempt, field in [("first", "first_answer"), ("followup", "answer")]:
        if attempt == "first" and row["first_finish"] == "length":
            continue
        text = row[field]
        if component:
            labels, j = component
            values = allocation(text, labels)
            value = None if values is None else values[j]
        else:
            value = scalar(
                text, int(prompt["scale"]), prompt["question_id"] == "perceived_inflation_12m"
            )
        if value is not None:
            return dict(
                row,
                attempt=attempt,
                answer=text,
                valid="1",
                normalized_pct=value,
                absolute_error_pp=round(abs(value - float(row["target_pct"])), 8),
            )
    return None


def rescored():
    """Apply the sparse, audited corrections to the original first/follow-up join."""
    if __package__:
        from .export_v41 import resolved
    else:
        from export_v41 import resolved
    changes = {key(r): r for r in csv_rows(RECOVERY / "results.csv")}
    for row in resolved():
        patch = changes.pop(key(row), None)
        if patch:
            assert row["valid"] == "0" and row["target_pct"] == patch["target_pct"]
            field = "first_answer" if patch["attempt"] == "first" else "answer"
            assert row[field] == patch["answer"]
            yield dict(row, **patch, followup=row["followup"] if field == "answer" else "")
        else:
            yield row
    assert not changes


def combined(path):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rescored():
            row.setdefault("attempt", "followup" if row.get("followup") else "first")
            writer.writerow(row)


def main():
    prompts = {r["record"]: r for r in csv_rows(OUT / "prompts.csv")}
    coord = components()
    changes = []
    missing = Counter()
    for row in csv_rows(OUT / "followup/results.csv"):
        if row["valid"] != "0":
            continue
        model, i, k, n = key(row)
        missing[model] += 1
        patch = recover(row, prompts[i], coord.get((i, k)))
        if patch:
            changes.append(patch)
    assert len({key(r) for r in changes}) == len(changes)
    RECOVERY.mkdir(exist_ok=True)
    with (RECOVERY / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(changes)
    total = 0
    valid = Counter()
    before = set()
    after = set()
    all_groups = set()
    for row in rescored():
        total += 1
        group = key(row)[:3]
        all_groups.add(group)
        if row["valid"] == "1":
            valid[row["model"]] += 1
            after.add(group)
            if not row.get("attempt"):
                before.add(group)
    remaining = total - sum(valid.values())
    assert remaining + len(changes) == sum(missing.values())
    recovered = Counter(r["model"] for r in changes)
    report = dict(
        n=total,
        previously_unscored=sum(missing.values()),
        recovered=len(changes),
        source=Counter(r["attempt"] for r in changes),
        valid=sum(valid.values()),
        unscored=remaining,
        record_model_prompt_groups=len(all_groups),
        empty_before=len(all_groups - before),
        empty_after=len(all_groups - after),
        models={
            m: dict(recovered=recovered[m], unscored=missing[m] - recovered[m], valid=valid[m])
            for m in sorted(valid)
        },
    )
    (RECOVERY / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--combined", type=Path, help="Write a new CSV containing all records with recovery applied"
    )
    args = parser.parse_args()
    main()
    if args.combined:
        combined(args.combined)
