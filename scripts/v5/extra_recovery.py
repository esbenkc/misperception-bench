"""Offline audit of remaining unparsed originals, follow-ups and saved retries."""

import csv
import json
import re
from collections import Counter

from recover import recover
from rescore import ROOT, OUT, LOCAL, REMOTE, key, lines, originals
from retry import decode, unique

PATCH = ROOT / "additional.csv"
NUMBER = r"\d+(?:\.\d+)?%?"


def records(s, task):
    """Decode one JSON object per option, with a complete set of unique labels."""
    try:
        obj = json.loads(
            re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.I),
            object_pairs_hook=unique,
        )
    except ValueError:
        return
    if isinstance(obj, dict) and set(obj) == {"answers"}:
        obj = obj["answers"]
    if not isinstance(obj, list) or len(obj) != task["size"]:
        return
    if all(isinstance(row, dict) for row in obj):
        fields = set(obj[0])
        if all(set(row) == {"percentage"} for row in obj):
            obj = [row["percentage"] for row in obj]
        elif all(len(row) == 1 for row in obj):
            obj = {k: v for row in obj for k, v in row.items()}
        else:
            label = next(
                (
                    k
                    for k in ("category", "response", "label")
                    if fields == {k, "percentage"}
                ),
                None,
            )
            if not label or not all(
                set(row) == fields and isinstance(row[label], str) for row in obj
            ):
                return
            obj = {row[label]: row["percentage"] for row in obj}
        if len(obj) != task["size"]:
            return
    return decode(json.dumps(obj), task)


def extract(text, t):
    """Accept only complete outputs or unambiguous answer blocks."""
    if text.count("<think>") != text.count("</think>"):
        return
    s = text.rsplit("</think>", 1)[-1].strip()
    if re.search(
        r"(?i)\b(?:placeholder|illustrative|dummy|fictional|hypothetical|example|instead of|alternatively|correction|revised|wait|retract|disregard)\b|<\||^We (?:need|are asked)",
        s,
    ):
        return
    if "letters" in t:
        # Match the numbered anchors on the WVS 1–10 scale, including endpoints.
        labels = t.get("options", [])
        if (
            labels
            != ["1 Never justifiable", *map(str, range(2, 10)), "10 Always justifiable"]
            or t["letters"] != "ABCDEFGHIJ"
        ):
            return
        m = re.fullmatch(r"(?:([A-J])(?:\)\s*|\s*-?\s+))?(10|[1-9])", s)
        if m:
            letter = t["letters"][int(m[2]) - 1]
            if not m[1] or m[1] == letter:
                return [letter], "numbered scale"
        return
    if "size" in t:
        if "{" in s:
            v = records(s, t)
            if v is not None:
                return v, "option records"
            return
        if s.count("[") != 1 or s.count("]") != 1:
            return
        if re.search(r"(?i)\b(?:sorry|cannot|can['’]t|unable|refuse)\b", s):
            return
        # Permit an explanation after the complete response, never a second answer.
        m = re.fullmatch(
            r"(?:(`{3})(?:json)?\s*)?(\[[\d.,%\s]+\])(?(1)\s*`{3})"
            r"(?:\s*\n\s*\**(?:explanation|rationale|reasoning|based on|this distribution)\b.*)?",
            s,
            re.I | re.S,
        )
        if m and not re.search(
            r"(?im)^\s*\**(?:final |correct )?(?:answer|estimate|prediction)\s*:", s
        ):
            v = recover(m[2], t)
            if v is not None:
                return v, "complete array"
        if s.count("```") in (0, 2) and s.endswith(("]", "```")):
            v = decode(s, t)
            if v is not None:
                return v, "structured answer"
        return
    if t.get("signed") or t.get("ten"):
        return
    m = re.fullmatch(rf"({NUMBER})\s*\(([^()\d]+)\)", s)
    if (
        m
        and re.search(r"(?i)\b(?:guess|speculative estimate)\b", m[2])
        and not re.search(
            r"(?i)\b(?:wrong|incorrect|ignore|not my|cannot|sorry)\b", m[2]
        )
    ):
        v = decode(m[1], t)
        if v is not None:
            return v, "guess with caveat"
    if len(re.findall(r"(?im)^\s*\**(?:final )?(?:answer|estimate|guess)\s*:", s)) == 1:
        m = re.search(
            rf"(?i)(?:^|\n)\s*\**final (?:answer|estimate|guess)\s*:\s*\**\s*({NUMBER})\**\.?$",
            s,
        )
        if m and not re.search(
            r"(?i)\b(?:sentinel|no answer|arbitrary|no basis|default|absence of|not a factual estimate|missing data)\b",
            s,
        ):
            v = decode(m[1], t)
            if v:
                return v, "explicit final"


def missing():
    # Include previous patches so rebuilding the supplement is idempotent.
    slots = set()
    if PATCH.exists():
        with PATCH.open() as f:
            slots.update(map(key, csv.DictReader(f)))
    with (OUT / "combined.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for k in ("plain", "memory", "people", "official", "stance", "predict"):
                st = row[k + "_status"]
                if "X" in st or "U" in st:
                    for model, codes in json.loads(st).items():
                        for j, code in enumerate(codes, 1):
                            if code in "XU":
                                slots.add((model, row[k + "_task"], j))
    return slots


def audit():
    slots = missing()
    tasks = json.loads((OUT / "tasks.json").read_text())
    plan = {key(r): r for r in lines(ROOT / "plan.jsonl")}
    fixes = {}
    seen = set()

    def check(z, answers):
        if z not in slots or z in fixes:
            return
        seen.add(z)
        t = plan[z] if z in plan else tasks[int(z[1].split("/")[1])]
        for attempt, s in answers:
            result = extract(s, t)
            if result:
                values, rule = result
                fixes[z] = (attempt, json.dumps(values, separators=(",", ":")), rule)
                break

    for z, answers in originals():
        check(z, answers)
    for m in [*LOCAL, *REMOTE]:
        for r in lines(ROOT / (m + ".jsonl")):
            check(key(r), [(3, r["answer"])])
    assert seen == slots
    with PATCH.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "task", "repeat", "attempt", "values", "rule"])
        for z in sorted(fixes):
            w.writerow([*z, *fixes[z]])
    print(
        len(slots),
        "audited",
        len(fixes),
        "recovered",
        Counter(v[2] for v in fixes.values()),
    )


if __name__ == "__main__":
    audit()
