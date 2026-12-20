"""Audit response formats independently of ground truth. Never change the archived replies."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
from statistics import mean, median

DECLINE = re.compile(r"\bI (?:do not|don.t|cannot|can.t|am unable|have no)\b", re.I)
SINGLE = re.compile(r"(?:≈\s*)?([+\-−‐‑‒–—]?\s*\d+(?:\.\d+)?)\s*%?\.?")
MINUS = str.maketrans("−‐‑‒–—", "------")
LETTER = re.compile(r"\(?([A-La-l])\)?[.)]?")
IDENTITY = ("source_id","item_id","wave","unit_id","estimator","target","prompt_type")


def classify(r):
    t = r["raw_text"].strip()
    old = r["parse_status"]
    explicit = bool(DECLINE.search(t))
    if old != "ok":
        return old, None, explicit
    if explicit:
        return "review_decline", None, True
    if r.get("answer_kind") == "option":
        if LETTER.fullmatch(t) or any(t.casefold()==label.casefold() for _, label, _ in r["choices"]):
            return "clean", r["parsed_value"], False
        return "review_option", None, False
    match = SINGLE.fullmatch(t)
    if not match:
        return "review_number", None, False
    value = float("".join(match[1].translate(MINUS).split()))
    if r["kind"] != "rate" and not 0 <= value <= 100:
        return "review_number", None, False
    return ("clean" if value == r["parsed_value"] else "corrected_sign"), value, False


def write(folder,name,records):
    with (folder/name).open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def describe(rows):
    cells = defaultdict(list)
    for r in rows:
        cells[tuple(r[k] for k in IDENTITY)].append(r)
    assert all(len(c)==5 and {r["sample_idx"] for r in c}==set(range(5)) for c in cells.values())
    unique = {r["cache_key"]:r for r in rows}
    items = defaultdict(list)
    for r in rows:
        items[(r["source_id"],r["item_id"])].append(r)
    n = len(rows)
    strict = lambda r: r["strict"] is not None
    ok = lambda r: r["parse_status"]=="ok"
    errors = []
    original = []
    for c in cells.values():
        if c[0].get("answer_kind") == "option":
            continue
        target = (c[0]["pct_correct"] if c[0]["track"]=="categorical" else
                  c[0]["t_value"] if c[0]["prompt_type"] in ("plain","official") else c[0]["h_value"])
        vals = [r["strict"] for r in c if strict(r)]
        baseline = [r["parsed_value"] for r in c if ok(r)]
        if vals and baseline:
            errors.append(abs(median(vals)-target))
            original.append(abs(median(baseline)-target))
    return dict(rows=n,parsed=sum(map(ok,rows)),parsed_pct=round(100*mean(map(ok,rows)),2),
                calls=len(unique),parsed_calls=sum(map(ok,unique.values())),
                parsed_calls_pct=round(100*mean(map(ok,unique.values())),2),
                truncated=sum(r["parse_status"]=="truncated" for r in rows),
                explicit_decline=sum(r["explicit"] for r in rows),
                accepted_declines=sum(ok(r) and r["explicit"] for r in rows),
                accepted_years=sum(ok(r) and r.get("kind")=="rate" and r["parsed_value"] in (2024,2025) for r in rows),
                corrected_signs=sum(r["flag"]=="corrected_sign" for r in rows),
                strict=sum(map(strict,rows)),strict_pct=round(100*mean(map(strict,rows)),2),
                items=len(items),items_no_parse=sum(not any(map(ok,g)) for g in items.values()),
                items_no_strict=sum(not any(map(strict,g)) for g in items.values()),
                macro_strict_pct=round(100*mean(mean(map(strict,g)) for g in items.values()),2),
                cells=len(cells),cells_no_parse=sum(not any(map(ok,c)) for c in cells.values()),
                cells_no_strict=sum(not any(map(strict,c)) for c in cells.values()),
                cells_three_strict=sum(sum(map(strict,c))>=3 for c in cells.values()),
                strict_zero=sum(r["strict"]==0 for r in rows),
                zero_medians=sum(median(v)==0 for g in cells.values() if (v:=[r["strict"] for r in g if strict(r) and r.get("answer_kind")!="option"])),
                paired_numeric_cells=len(errors),
                paired_original_mae=round(mean(original),3) if original else "",
                paired_strict_mae=round(mean(errors),3) if errors else "")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths",nargs="+")
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    totals, prompts, items, issues, rates = [], [], [], [], []
    for path in args.paths:
        models=defaultdict(list)
        with gzip.open(path,"rt") as src:
            for r in map(json.loads,src):
                if not r["analysis_included"]: continue
                r["flag"],r["strict"],r["explicit"]=classify(r)
                models[r["model_id"]].append(r)
        for model, rr in models.items():
            if any(r["model"]==model for r in totals): raise ValueError("Duplicate model")
            totals.append(dict(model=model,**describe(rr)))
            buckets=defaultdict(list)
            by_item=defaultdict(list)
            seen=set()
            for r in rr:
                key=(r["track"],r["prompt_type"])
                buckets[key].append(r)
                by_item[(*key,r["source_id"],r["item_id"])].append(r)
                if r["flag"]!="clean" and r["cache_key"] not in seen:
                    issues.append(dict(model=model,track=key[0],prompt=key[1],cache_key=r["cache_key"],
                        item=r["item_id"],flag=r["flag"],explicit_decline=r["explicit"],
                        original=r["parsed_value"],strict=r["strict"]))
                seen.add(r["cache_key"])
            for (track,pt),group in sorted(buckets.items()):
                prompts.append(dict(model=model,track=track,prompt=pt,**describe(group)))
                if track=="numeric":
                    rates.append(dict(model=model,prompt=pt,**describe([r for r in group if r["kind"]=="rate"])))
            for (track,pt,source,item),group in sorted(by_item.items()):
                items.append(dict(model=model,track=track,prompt=pt,source=source,item=item,**describe(group)))
    for name,records in (("models",totals),("prompts",prompts),("items",items),("inflation",rates),("review",issues)):
        if records: write(args.out,name+".csv",records)


if __name__=="__main__":
    main()
