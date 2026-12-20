#!/usr/bin/env python3
"""Checks every data/v3/<source>/ folder. Reads only the committed CSVs. Exit code 1 on a hard error.

Run from the repo root:  python3 data/v3/validate.py
"""
import csv, glob, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(10**9)
NUM_CORE = ["source_id", "wave", "unit_type", "unit_id", "unit_name", "item_id", "h_value", "h_stat", "h_mean",
            "h_median", "h_n", "pct_dk", "t_value", "t_flag", "t_source", "t_reference_year", "truth_type",
            "definition_match", "definition_note", "fieldwork_start", "fieldwork_end", "source_file",
            "source_page_or_table"]
CAT_CORE = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options",
            "pct_per_option", "pct_dk", "pct_correct", "public_majority_option", "truth_option", "truth_source",
            "truth_note", "fieldwork_start", "fieldwork_end", "n_country", "source_file"]
errors, rows_out = [], []


def f(x):
    try:
        return float(x)
    except Exception:
        return None


def numeric(name, path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    hdr = list(rows[0].keys())
    if hdr[:len(NUM_CORE)] != NUM_CORE:
        errors.append(f"{name}: pairs.csv core columns differ from v2")
    keys = Counter((r["wave"], r["unit_type"], r["unit_id"], r["item_id"]) for r in rows)
    dup = sum(1 for v in keys.values() if v > 1)
    bad = sum(1 for r in rows if f(r["h_value"]) is None or f(r["t_value"]) is None)
    rng = sum(1 for r in rows for c in ("h_value", "t_value") if f(r[c]) is not None and not 0 <= f(r[c]) <= 100)
    pre = sum(1 for r in rows if r["fieldwork_start"][:4] < "2020")
    if dup: errors.append(f"{name}: {dup} duplicate keys in pairs.csv")
    if bad: errors.append(f"{name}: {bad} rows without numeric h_value or t_value")
    return len(rows), len({r['item_id'] for r in rows}), len({r['unit_id'] for r in rows}), rng, pre


def categorical(name, path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    hdr = list(rows[0].keys())
    if hdr[:len(CAT_CORE)] != CAT_CORE:
        errors.append(f"{name}: pairs_categorical.csv core columns differ from v2")
    kcols = [c for c in ("wave", "country_iso3", "unit_type", "unit_id", "item_id") if c in hdr]
    keys = Counter(tuple(r[c] for c in kcols) for r in rows)
    dup = sum(1 for v in keys.values() if v > 1)
    notin = badsum = 0
    for r in rows:
        try:
            opts, pct = json.loads(r["options"]), json.loads(r["pct_per_option"])
        except Exception:
            errors.append(f"{name}: options or pct_per_option is not JSON"); break
        if r["truth_option"] not in opts:
            notin += 1
        vals = [v for v in pct.values() if isinstance(v, (int, float))]
        tot = sum(vals)  # some sources list "Don't know" as an option and repeat it in pct_dk
        if vals and len(vals) == len(opts) and not (97 <= tot <= 103 or 97 <= tot + (f(r["pct_dk"]) or 0) <= 103):
            badsum += 1
    pre = sum(1 for r in rows if r["fieldwork_start"][:4] < "2020")
    if dup: errors.append(f"{name}: {dup} duplicate keys in pairs_categorical.csv")
    if notin: errors.append(f"{name}: truth_option not among options in {notin} rows")
    return len(rows), len({r['item_id'] for r in rows}), len({r['country_iso3'] for r in rows}), badsum, pre


print(f"{'source':42} {'track':11} {'rows':>5} {'items':>5} {'units':>5} {'flag':>5} {'pre2020':>7}  files missing")
for d in sorted(glob.glob(os.path.join(HERE, "*/"))):
    name = os.path.basename(d.rstrip("/"))
    miss = [x for x in ("README.md", "sources.csv", "items.yaml", "unverified.csv", "build.py")
            if not os.path.exists(os.path.join(d, x))]
    done = False
    for fn, fun, track in (("pairs.csv", numeric, "numeric"), ("pairs_categorical.csv", categorical, "categorical")):
        p = os.path.join(d, fn)
        if os.path.exists(p):
            n, items, units, flag, pre = fun(name, p)
            print(f"{name:42} {track:11} {n:5d} {items:5d} {units:5d} {flag:5d} {pre:7d}  {', '.join(miss) or '-'}")
            done = True
    if not done:
        print(f"{name:42} {'no rows':11} {'':5} {'':5} {'':5} {'':5} {'':7}  {', '.join(miss) or '-'}")
print("\nflag = numeric: values outside 0-100; categorical: rows where the option shares (with or without pct_dk) are not 97-103")
if errors:
    print("\nERRORS"); [print(" -", e) for e in errors]; sys.exit(1)
print("\nno hard errors")
