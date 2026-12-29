"""Produce a sparse, portable supplement for previously invalid shared V5 results."""

import collections
import csv
import gzip
import hashlib
import json
import re

from worker import parse, selected

from prompts import OUT


def recover(text, task):
    # Only accept complete answers. Never search prose for a plausible number.
    s = text.strip()
    if "letters" not in task and "size" not in task and len(s) < 600:
        final = re.search(
            r"(?i)(?:\b(?:is|was|approximately|about|estimate|guess)[: ]*|:\s*)\s*\*\*(\d+(?:\.\d+)?%?)\*\*%?\.?$",
            s,
        )
        if final and not re.search(
            r"(?i)\b(?:or|between|to)\s+\d|<think>|^We (?:need|are)", s
        ):
            s = final[1]
    for _ in range(3):
        wrap = re.fullmatch(r"(\*\*|__|`|\*)\s*(.*?)\s*\1", s, re.DOTALL)
        if wrap:
            s = wrap[2].strip()
        s = re.sub(r"^(?:final answer|answer|estimate)\s*[:=]\s*", "", s, flags=re.IGNORECASE)
    if len(s) > 1500 or "\n" in s and "size" not in task:
        return
    if "letters" in task:
        for letter, label in zip(task["letters"], task["options"]):
            if re.fullmatch(
                re.escape(letter) + r"[.):]\s*" + re.escape(label.strip()), s, re.IGNORECASE
            ):
                return [letter]
        if not re.fullmatch(r"\(?[a-zA-Z][.)]?", s):
            return
    elif "size" in task:
        try:
            a = json.loads(s)
        except ValueError:
            a = None
        if (
            isinstance(a, list)
            and len(a) == task["size"]
            and all(type(v) in (float, int) and 0 <= v < 1 for v in a)
            and abs(sum(a) - 1) < 1e-10
        ):
            return parse(json.dumps([round(v * 100, 10) for v in a]), task)
        s = re.sub(r"^\[\s*(.*?)\s*,?\s*\]$", r"[\1]", s, flags=re.DOTALL)
        if re.fullmatch(r"\[\s*\d+(?:\.\d+)?%(?:\s*,\s*\d+(?:\.\d+)?%)*\s*\]", s):
            s = s.replace("%", "")
        if not re.fullmatch(r"\[[0-9.,\s]+\]", s):
            return
    else:
        s = s.replace(r"\%", "%")
        s = re.sub(r"(?i)\s*percent\.?$", "%", s)
        if not re.fullmatch(r"\d+(?:\.\d+)?\s*%?\.?", s):
            return
        s = s.removesuffix(".")
    return parse(s, task)


def main():
    raw = (OUT / "tasks.json").read_bytes()
    tasks = json.loads(raw)
    digest = hashlib.sha256(raw).hexdigest()
    recovered = []
    counts = collections.Counter()
    for path in sorted((OUT / "checkpoints").glob("*.jsonl.gz")):
        with gzip.open(path, "rt") as f:
            h = json.loads(next(f))
            assert h["tasks_sha256"] == digest
            missing = {
                (x["task"], x["repeat"])
                for x in map(json.loads, f)
                if x["values"] is None
            }
        p = OUT / (h["model"] + ".jsonl")
        assert p.with_suffix(".sha256").read_text().strip() == digest
        with p.open() as f:
            for x in map(json.loads, f):
                key = x["task"], x["repeat"]
                if key not in missing:
                    continue
                missing.remove(key)
                t = tasks[key[0]]
                assert selected(x, t)[0] is None
                attempts = (
                    [(1, x["first"]), (2, x["answer"])]
                    if x["followup"]
                    else [(1, x["answer"])]
                )
                for a, s in attempts:
                    value = recover(s, t)
                    if value is not None:
                        recovered.append(
                            [
                                h["model"],
                                *key,
                                a,
                                json.dumps(value, separators=(",", ":")),
                                digest,
                            ]
                        )
                        counts["recovered"] += 1
                        break
                else:
                    s = x["answer"].strip()
                    if re.search(
                        r"(?i)I[’']m sorry|I (?:can[’']t|cannot|don[’']t have)", s
                    ):
                        counts["refusal or unavailable"] += 1
                    elif "size" in t and s.startswith("["):
                        counts["invalid distribution"] += 1
                    else:
                        counts["other"] += 1
        assert not missing
    with (OUT / "recovered.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "task", "repeat", "attempt", "values", "tasks_sha256"])
        w.writerows(sorted(recovered))
    print(counts)


if __name__ == "__main__":
    main()
