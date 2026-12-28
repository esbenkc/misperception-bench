"""Rebuild the survey-level V5 release from tracked inputs, offline."""

import base64
import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from worker import parse

from prompts import OUT, ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from recover_v41 import rescored
from score_v41 import MODELS, V4, csv_rows, key
from score_v41 import OUT as OLD
from survey_bands_v41 import MIDPOINTS

KINDS = ["plain", "official", "stance", "memory", "people", "predict"]
FIELDS = [
    "study",
    "survey_id",
    "question_id",
    "country",
    "population",
    "respondent_group",
    "target_group",
    "survey_year",
    "wave",
    "question",
    "question_type",
    "output_data_type",
    "human_statistic",
    "human_response_pct",
    "fieldwork_answer",
    "fieldwork_pct",
    "fieldwork_year",
    "survey_answer",
    "ground_truth_data_type",
    "latest_pct",
    "latest_answer",
    "latest_year",
    "latest_source",
    "source_url",
    "fieldwork_source",
    "option_shares_pct",
    "response_options",
    "analysis_role",
]


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def load(p):
    return json.loads(p.read_text())


def number(x):
    return float(x) if x != "" else None


def cell(task, text, target, **extra):
    return dict(
        task=task,
        text=text,
        target=target,
        **extra,
        values={m: [None] * n for m, n in MODELS.items()},
        status={m: ["P"] * n for m, n in MODELS.items()},
    )


def save(c, m, i, value, status):
    assert 1 <= i <= MODELS[m] and c["status"][m][i - 1] == "P"
    assert (value is None) == (status == "X")
    c["values"][m][i - 1] = value
    c["status"][m][i - 1] = status


def legacy(rows):
    prompts = list(csv_rows(OLD / "prompts.csv"))
    old = {x["record"]: x for x in csv_rows(V4 / "rerun/prompts.csv")}
    base = list(csv_rows(ROOT / "data/v4.1.csv"))
    index = {}
    for x, p, b in zip(rows, prompts, base, strict=True):
        assert x["question_id"] == p["question_id"] and all(
            x[k] == b[k]
            for k in (
                "question",
                "question_id",
                "country",
                "population",
                "human_response_pct",
                "wave",
            )
        )
        i = p["record"]
        x["id"] = "v4.1:" + i
        index[i] = x["cells"]
    tasks = {}
    for sub in ("", "electricity", "ireland", "bands", "approved"):
        for n, t in enumerate(load(OLD / sub / "tasks.json")):
            k = t["prompt"]
            for rec in t["records"]:
                i = rec.split(":")[0]
                tasks[i, k] = (f"v4.1/{sub or 'base'}/{n}", t["text"])
    bands = load(OLD / "approved/band_targets.json")
    uk = list(csv_rows(OLD / "bands/targets.csv"))
    replacements = {}
    for r in csv_rows(OLD / "approved/results.csv"):
        z = key(r)
        assert z not in replacements
        replacements[z] = r
    assert len(replacements) == 12204

    def add(r, approved=False):
        m, i, k, rep = key(r)
        k, _, band = k.partition("_")
        if k not in index[i]:
            name, text = tasks[i, k] if (i, k) in tasks else (f"v4/{i}/{k}", old[i][k])
            opts = {}
            if band:
                target = [float(b["pct"]) for b in uk]
                opts["options"] = [b["band"] for b in uk]
            elif approved:
                target = r["comparison"]
                if k == "predict":
                    target = json.loads(target)
                elif r["metric"] != "distance_in_options":
                    target = float(target)
                if i in bands:
                    opts["options"] = bands[i]["options"]
                    if k == "people" and r["metric"] == "absolute_error_pp":
                        opts["midpoints"] = MIDPOINTS
            else:
                target = number(r["target_pct"])
            index[i][k] = cell(name, text, target, **opts)
        c = index[i][k]
        good = r["valid"] == "1"
        follow = r.get("attempt") == "followup" or (
            not r.get("attempt") and bool(r.get("followup"))
        )
        recovered = r.get("recovered") == "1" if approved else "attempt" in r
        status = (
            ("R" if recovered else "F") if not follow else ("S" if recovered else "H")
        )
        if not good:
            status = "X"
        if approved:
            v = r["value"]
            if good and not v.isalpha():
                v = json.loads(v) if k == "predict" else float(v)
        else:
            v = number(r["normalized_pct"])
        if band:
            # Nine UK components originate from one request.
            j = ord(band) - 65
            if j == 0:
                save(c, m, rep, [None] * 9 if good else None, status)
            assert (
                c["status"][m][rep - 1] == status
                and float(r["target_pct"]) == c["target"][j]
            )
            if good:
                c["values"][m][rep - 1][j] = v
        else:
            save(c, m, rep, v if good else None, status)

    removed = 0
    for r in rescored():
        if key(r) in replacements:
            removed += 1
        else:
            add(r)
    assert removed == 11160
    for r in replacements.values():
        add(r, True)
    assert not any(
        "P" in s
        for row in rows
        for c in row["cells"].values()
        for s in c["status"].values()
    )
    assert sum(len(x["cells"]) for x in rows) * sum(MODELS.values()) == 461664 - 8 * 36


def additions(rows):
    raw = (OUT / "tasks.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    tasks = json.loads(raw)
    targets = load(OUT / "targets.json")
    lookup = {x["unit_id"]: x for x in rows}
    assert len(lookup) == len(rows) and lookup.keys() == targets.keys()
    assert all(x["survey_id"].startswith("v5_") for x in rows)
    refs = []
    for n, t in enumerate(tasks):
        k = t["prompt"]
        batch = []
        for u in t["records"]:
            x = lookup[u]
            x["id"] = u
            assert k not in x["cells"]
            target = number(x["human_response_pct"])
            if k == "stance":
                target = None
            if k == "plain":
                a = re.match(r"([0-9.]+)%", x["survey_answer"])
                assert a or not x["survey_answer"]
                target = float(a[1]) if a else None
            c = cell(
                f"v5/{n}",
                t["text"],
                target,
                options=t.get("options", []),
                indices=targets[u],
            )
            x["cells"][k] = c
            batch.append(c)
        refs.append(batch)
    fixes = {}
    for f in csv_rows(OUT / "recovered.csv"):
        assert f["tasks_sha256"] == sha
        z = f["model"], int(f["task"]), int(f["repeat"])
        assert z not in fixes
        fixes[z] = f
    for m in MODELS:
        with gzip.open(OUT / "checkpoints" / (m + ".jsonl.gz"), "rt") as f:
            h = json.loads(next(f))
            assert h["tasks_sha256"] == sha and h["model"] == m
            count = 0
            for r in map(json.loads, f):
                n, rep = r["task"], r["repeat"]
                assert 0 <= n < len(tasks)
                v, a = r["values"], r["attempt"]
                patch = fixes.pop((m, n, rep), None)
                if patch and v is None:
                    v = json.loads(patch["values"])
                    a = int(patch["attempt"])
                    assert (
                        parse(
                            v[0]
                            if "letters" in tasks[n]
                            else js(v if "size" in tasks[n] else v[0]),
                            tasks[n],
                        )
                        == v
                    )
                    status = "R" if a == 1 else "S"
                else:
                    status = "X" if v is None else "F" if a == 1 else "H"
                if v is not None and "size" not in tasks[n]:
                    v = v[0]
                for c in refs[n]:
                    save(c, m, rep, v, status)
                count += 1
            assert count == h["count"]
    assert not fixes and all(len(x["cells"]) == 4 for x in rows)


def apply_retries(rows):
    """A usable original always takes precedence over a later draw."""
    folder = OUT / "retry"
    digest = hashlib.sha256((folder / "plan.jsonl").read_bytes()).hexdigest()
    refs = defaultdict(list)
    for r in rows:
        for c in r["cells"].values():
            refs[c["task"]].append((r["id"], c))
    mapping = {
        f"v4.1/base/{i}": ["v4.1:" + v for v in t["records"]]
        for i, t in enumerate(load(OLD / "tasks.json"))
        if len(t["records"]) > 1
    }

    def fill(m, name, j, values, status):
        assert m in MODELS and 1 <= j <= MODELS[m] and name in refs
        for rid, c in refs[name]:
            if c["status"][m][j - 1] != "X":
                continue
            if values is not None:
                if name in mapping:
                    assert (
                        len(values) == len(mapping[name])
                        and abs(sum(values) - 100) < 1e-6
                    )
                    v = values[mapping[name].index(rid)]
                elif isinstance(c["target"], list) or (
                    name.startswith("v5/")
                    and c["indices"]
                    and "JSON array" in c["text"]
                ):
                    assert (
                        len(values) == len(c["options"])
                        and all(0 <= x <= 100 for x in values)
                        and abs(sum(values) - 100) < 1e-6
                    )
                    v = values
                else:
                    assert len(values) == 1
                    v = values[0]
                c["values"][m][j - 1] = v
            c["status"][m][j - 1] = status

    with (folder / "parsed.jsonl").open() as f:
        for a in map(json.loads, f):
            fill(
                a["model"],
                a["task"],
                a["repeat"],
                a["values"],
                "R" if a["attempt"] == 1 else "S",
            )
    # Extra recoveries apply only to slots still unscored after the frozen audit.
    # Read them before retry CSVs so original answers retain precedence.
    extra = folder / "additional.csv"
    if extra.exists():
        recovered = set()
        for r in csv_rows(extra):
            m, name, j = r["model"], r["task"], int(r["repeat"])
            attempt = int(r["attempt"])
            assert (m, name, j) not in recovered and attempt in (1, 2, 3)
            recovered.add((m, name, j))
            fill(m, name, j, json.loads(r["values"]), {1: "R", 2: "S", 3: "T"}[attempt])
    for m in MODELS:
        path = folder / (m + ".csv")
        if not path.exists():
            continue
        seen = set()
        for r in csv_rows(path):
            name, j = r["task"], int(r["repeat"])
            assert (
                r["plan_sha256"] == digest
                and int(r["seed"]) == 100 + j
                and (name, j) not in seen
            )
            seen.add((name, j))
            fill(
                m,
                name,
                j,
                json.loads(r["values"]) if r["values"] else None,
                "T" if r["values"] else "U",
            )


def build():
    rows = [
        {**{k: r[k] for k in FIELDS + ["unit_id"]}, "cells": {}}
        for r in csv_rows(ROOT / "data/v5.csv")
    ]
    assert len(rows) == 9878 and len({x["question_id"] for x in rows}) == 687
    legacy(rows[:4014])
    additions(rows[4014:])
    apply_retries(rows)
    assert len({r["id"] for r in rows}) == len(rows)
    counts = defaultdict(Counter)
    seen = {}
    with (OUT / "combined.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["id", *FIELDS] + [
            k + "_" + s
            for k in KINDS
            for s in (
                "task",
                "prompt",
                "response",
                "status",
                "target",
                "options",
                "indices",
                "midpoints",
            )
        ]
        w = csv.DictWriter(
            f, fieldnames=fields, extrasaction="ignore", lineterminator="\n"
        )
        w.writeheader()
        for row in rows:
            d = dict(row)
            for k, c in row["cells"].items():
                c["status"] = {m: "".join(v) for m, v in c["status"].items()}
                for field, name in [
                    ("task", "task"),
                    ("text", "prompt"),
                    ("values", "response"),
                    ("status", "status"),
                    ("target", "target"),
                    ("options", "options"),
                    ("indices", "indices"),
                    ("midpoints", "midpoints"),
                ]:
                    if c.get(field) is not None:
                        d[k + "_" + name] = (
                            c[field] if field in ("task", "text") else js(c[field])
                        )
                src = "v5" if c["task"].startswith("v5/") else "v4.1"
                if c["task"] in seen:
                    assert seen[c["task"]] == (k, c["text"], c["status"])
                    continue
                seen[c["task"]] = (k, c["text"], c["status"])
                for m, st in c["status"].items():
                    counts[src, m, k].update(st)
            w.writerow(d)
    assert sum(sum(v.values()) for (s, m, k), v in counts.items() if s == "v5") == len(
        load(OUT / "tasks.json")
    ) * sum(MODELS.values())
    assert all(
        None not in v
        for c in rows
        for a in c["cells"].values()
        for series in a["values"].values()
        for v in series
        if isinstance(v, list)
    )
    with (OUT / "coverage.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "release",
                "model",
                "prompt",
                "scheduled",
                "recorded",
                "parsed",
                "pending",
                "unparsed",
                "missing",
                "recovered",
                "parsed_followup",
                "retry_used",
                "retry_unparsed",
            ]
        )
        for (src, m, k), c in sorted(counts.items()):
            total = sum(c.values())
            missing = c["P"] + c["X"] + c["U"]
            w.writerow(
                [
                    src,
                    m,
                    k,
                    total,
                    total - c["P"],
                    total - missing,
                    c["P"],
                    c["X"] + c["U"],
                    missing,
                    c["R"] + c["S"],
                    c["H"] + c["S"],
                    c["T"],
                    c["U"],
                ]
            )
    for src in ["v4.1", "v5"]:
        print(src, sum((v for k, v in counts.items() if k[0] == src), Counter()))
    template = Path(__file__).with_name("combined.html")
    data = base64.b64encode(
        gzip.compress(js(rows).encode(), compresslevel=5, mtime=0)
    ).decode()
    (OUT / "combined.html").write_text(template.read_text().replace("__DATA__", data))


if __name__ == "__main__":
    build()
