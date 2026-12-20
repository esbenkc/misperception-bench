"""Validation for data/v2/douenne_2023_netherlands. Run: python3 -I data/v2/douenne_2023_netherlands/validate.py"""
import csv, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
COLS = ("source_id,wave,unit_type,unit_id,unit_name,item_id,h_value,h_stat,h_mean,h_median,h_n,pct_dk,"
        "t_value,t_flag,t_source,t_reference_year,truth_type,definition_match,definition_note,"
        "fieldwork_start,fieldwork_end,source_file,source_page_or_table").split(",")
ok = True

def fail(msg):
    global ok
    ok = False
    print("FAIL", msg)

with open(os.path.join(D, "pairs.csv"), newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
    header = list(rows[0].keys()) if rows else []
print(f"1. pairs.csv: {len(rows)} rows; columns match the shared schema: {header == COLS}")
if header != COLS:
    fail(f"columns differ: {header}")
for r in rows:
    for c in ("h_value", "h_mean", "h_median", "t_value"):
        v = float(r[c])
        if not 0 < v < 100:
            fail(f"{r['item_id']} {c}={v} outside (0,100)")
    if r["t_value"] in ("", "0", "0.5"):
        fail(f"{r['item_id']} t_value blank or placeholder")
    if r["h_value"] != r["h_mean"] or r["h_stat"] != "mean":
        fail(f"{r['item_id']} h_value/h_stat inconsistent")
    if not r["h_n"].isdigit():
        fail(f"{r['item_id']} h_n not an integer")
    if r["pct_dk"] != "":
        fail(f"{r['item_id']} pct_dk should be blank (slider, no don't-know)")
print("   ranges 0-100, no blank t_value, h_stat = mean, pct_dk blank:", "ok" if ok else "see FAIL lines")
print("   items:", {r["item_id"]: (r["h_value"], r["h_median"], r["h_n"], r["t_value"], r["t_reference_year"], r["definition_match"]) for r in rows})

def load(name):
    with open(os.path.join(D, "transcription", name), newline="", encoding="utf-8") as f:
        return {r["field"]: r["value"] for r in csv.DictReader(f)}
p1, p2 = load("pass1_layout.csv"), load("pass2_raw.csv")
diff = [k for k in p1 if p1[k] != p2.get(k)]
missing = sorted(set(p1) ^ set(p2))
print(f"2. two-pass comparison: {len(p1)} fields in pass 1 (layout), {len(p2)} in pass 2 (raw); "
      f"disagreements: {diff or 'none'}; fields in one pass only: {missing or 'none'}")
if diff or missing:
    fail("two-pass disagreement")

expect = {
    "income_top10_share": {"h_mean": "income_top10_mean", "h_median": "income_top10_median", "h_n": "n_income_arm", "t_value": "truth_income_top10"},
    "wealth_top10_share": {"h_mean": "wealth_top10_mean", "h_median": "wealth_top10_median", "h_n": "n_wealth_arm", "t_value": "truth_wealth_top10_excl_pensions"},
}
for r in rows:
    for col, field in expect[r["item_id"]].items():
        if float(r[col]) != float(p1[field]):
            fail(f"{r['item_id']} {col}={r[col]} != transcription {field}={p1[field]}")
print("3. pairs.csv values equal the transcribed fields (h_mean, h_median, h_n, t_value):", "ok" if ok else "see FAIL lines")

with open(os.path.join(D, "items.yaml"), encoding="utf-8") as f:
    txt = f.read()
ids = re.findall(r"^\s*- item_id: (\S+)", txt, re.M)
wordings = dict(zip(ids, re.findall(r'^\s*wording: "(.*)"', txt, re.M)))
print(f"4. items.yaml item_ids {ids} == pairs.csv item_ids: {ids == [r['item_id'] for r in rows]}")
for iid, key in (("income_top10_share", "wording_q1a"), ("wealth_top10_share", "wording_q1b")):
    if wordings.get(iid) != p1[key]:
        fail(f"{iid} wording in items.yaml differs from transcription")
print("   wording in items.yaml equals the transcribed appendix text for both items:", "ok" if ok else "see FAIL lines")

with open(os.path.join(D, "unverified.csv"), newline="", encoding="utf-8") as f:
    unv = list(csv.DictReader(f))
print(f"5. unverified.csv: {len(unv)} rows")
print("RESULT:", "all checks passed" if ok else "FAILURES above")
sys.exit(0 if ok else 1)
