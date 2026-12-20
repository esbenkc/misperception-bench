#!/usr/bin/env python3 -I
"""Build data/v2/sparkman_2022_climate/pairs.csv from the Nature Communications supplementary files.

Run from the repository root:  python3 -I data/v2/sparkman_2022_climate/build.py

Inputs (data/raw/v2/sparkman_2022_climate/, gitignored; URLs and sha256 in sources.csv):
  41467_2022_32412_MOESM4_ESM.csv   Supplementary Data File 1: participant data, 6,119 rows
  41467_2022_32412_MOESM6_ESM.csv   Supplementary Data File 3: state and national truth values used by the authors
  41467_2022_32412_MOESM8_ESM.xlsx  Source Data for every figure
  yale/ycom_us_2021_data.tsv        Yale Climate Opinion Maps 2021 release (state estimates), cross-check only
  transcription/article_p*_pass{1,2}_*.txt  pdftotext -layout / -raw text layers of article pages 2, 3 and 8

Outputs (this directory): pairs.csv, unverified.csv, transcription/*.csv, validation/*.csv, and a
validation report printed to stdout (pasted into README.md).
"""
import csv
import json
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RAW = ROOT / "data" / "raw" / "v2" / "sparkman_2022_climate"
TR = HERE / "transcription"
VAL = HERE / "validation"
VAL.mkdir(exist_ok=True)

SOURCE_ID = "sparkman_2022_climate"
WAVE = "ipsos_enation_2021"
FW_START, FW_END = "2021-04", "2021-05"
MICRO = "41467_2022_32412_MOESM4_ESM.csv"
SDF3 = "41467_2022_32412_MOESM6_ESM.csv"
SRCDATA = "41467_2022_32412_MOESM8_ESM.xlsx"

# item_id -> (microdata column for the national estimate, column for the own-state estimate, Dataset 3 column)
ITEMS = {
    "worry_climate": ("GRID_GTS1_1_GTS1", "GRID_GTS2_1_GTS2", "Worried"),
    "carbon_tax": ("GRID_GTS1_2_GTS1", "GRID_GTS2_2_GTS2", "CarbonTax"),
    "site_re_public_land": ("GRID_GTS1_3_GTS1", "GRID_GTS2_3_GTS2", "SiteRE"),
    "re100_by_2035": ("GRID_GTS1_4_GTS1", "GRID_GTS2_4_GTS2", "RE2035"),
    "green_new_deal": ("GRID_GTS1_5_GTS1", "GRID_GTS2_5_GTS2", "GND"),
}
# Figure 2 / Table 1 labels used in the Source Data workbook
FIG2_LABEL = {"worry_climate": "Worried", "carbon_tax": "Carbon Tax", "site_re_public_land": "Site RE",
              "re100_by_2035": "100% RE", "green_new_deal": "GND"}
TABLE1_LABEL = {"carbon_tax": "Carbon Tax", "site_re_public_land": "Siting RE", "re100_by_2035": "100% RE",
                "green_new_deal": "GND"}

# national truth: value as used by the authors (Supplementary Data File 3 'USA' row, Table 1, Fig. 1 source
# data) and the YPCCC report it comes from (verified in the report PDFs, see README)
NATIONAL_T = {
    "worry_climate": dict(flag="ypccc_ccam_dec2020", year=2020, match="approximate",
        source="YPCCC and George Mason University, Climate Change in the American Mind, December 2020 (fieldwork 3-16 Dec 2020, 1,036 US adults 18+), PDF p.4 (summary) and p.10 (section 3.1): 66% at least 'somewhat worried' about global warming",
        note="Ipsos item asks about worry about 'climate change'; the YPCCC truth item asks 'How worried are you about global warming?' (very + somewhat worried). The authors discuss the wording difference (Methods p.7). Truth base is all adults, as the question asks."),
    "carbon_tax": dict(flag="ypccc_pgw_dec2020_rv", year=2020, match="approximate",
        source="YPCCC and George Mason University, Politics & Global Warming, December 2020 (fieldwork 3-16 Dec 2020; 949 registered voters), PDF p.5 (summary) and data table p.39: 67% strongly or somewhat support (26 + 41)",
        note="Identical policy wording in both surveys. The truth base is registered voters (PGW reports registered voters only); the question asks about 'Americans'."),
    "site_re_public_land": dict(flag="ypccc_pgw_dec2020_rv", year=2020, match="approximate",
        source="YPCCC and George Mason University, Politics & Global Warming, December 2020 (fieldwork 3-16 Dec 2020; 949 registered voters), PDF p.5 (summary) and data table p.38: 80% strongly or somewhat support (33 + 46, rounded)",
        note="Policy wording identical except 'in the U.S.' (PGW, Ipsos codebook) vs 'in the USA' (Table 2). Truth base is registered voters; the question asks about 'Americans'."),
    "re100_by_2035": dict(flag="ypccc_pgw_dec2020_rv", year=2020, match="approximate",
        source="YPCCC and George Mason University, Politics & Global Warming, December 2020 (fieldwork 3-16 Dec 2020; 949 registered voters), PDF p.5 (summary) and data table p.40: 66% strongly or somewhat support (25 + 41)",
        note="PGW wording: 'Require electric utilities to produce 100% of their electricity from wind, solar, or other renewable energy sources by the year 2035'; Ipsos wording omits 'wind, solar, or other'. Truth base is registered voters; the question asks about 'Americans'."),
    "green_new_deal": dict(flag="ypccc_pgw_dec2020_rv", year=2020, match="approximate",
        source="YPCCC and George Mason University, Politics & Global Warming, December 2020 (fieldwork 3-16 Dec 2020; 949 registered voters), PDF p.5 (summary) and data table p.50: 66% strongly or somewhat support (28 + 38)",
        note="PGW introduces the policy as 'Some members of Congress are proposing a Green New Deal ... They say that a Green New Deal will produce jobs...'; the Ipsos item uses the same description without the 'members of Congress' framing. Truth base is registered voters; the question asks about 'Americans'."),
}
STATE_T = {
    "worry_climate": dict(flag="ypccc_ycom_state_sdf3", year=2020, match="approximate",
        source="YPCCC Yale Climate Opinion Maps state estimate (MRP model) for 'worried about global warming', as supplied by the authors in Supplementary Data File 3 (column Worried); the 2021 release value is in validation/truth_crosscheck_ycom2021.csv",
        note="Ipsos item asks about 'climate change', YCOM about 'global warming'. YCOM is a modelled (MRP) estimate for adults. The YCOM release vintage is not stated by the authors; the values match no column of the 2021 release (released 2022), so the release available in spring 2021 (YCOM 2020, data through 2020) is inferred."),
    "carbon_tax": dict(flag="ypccc_ycom_state_sdf3", year=2020, match="yes",
        source="YPCCC Yale Climate Opinion Maps state estimate (MRP model) for 'require fossil fuel companies to pay a carbon tax' (reducetax), as supplied by the authors in Supplementary Data File 3 (column CarbonTax); the 2021 release value is in validation/truth_crosscheck_ycom2021.csv",
        note="Same policy wording; YCOM is a modelled (MRP) estimate for adults. Release vintage inferred as YCOM 2020 (see worry_climate note)."),
}

FIPS_USPS = {
    "1": "AL", "2": "AK", "4": "AZ", "5": "AR", "6": "CA", "8": "CO", "9": "CT", "10": "DE", "11": "DC", "12": "FL",
    "13": "GA", "15": "HI", "16": "ID", "17": "IL", "18": "IN", "19": "IA", "20": "KS", "21": "KY", "22": "LA",
    "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN", "28": "MS", "29": "MO", "30": "MT", "31": "NE",
    "32": "NV", "33": "NH", "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND", "39": "OH", "40": "OK",
    "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD", "47": "TN", "48": "TX", "49": "UT", "50": "VT",
    "51": "VA", "53": "WA", "54": "WV", "55": "WI", "56": "WY",
}

COLS = ["source_id", "wave", "unit_type", "unit_id", "unit_name", "estimator", "target", "item_id", "h_value",
        "h_stat", "h_mean", "h_median", "h_n", "pct_dk", "t_value", "t_flag", "t_source", "t_reference_year",
        "truth_type", "definition_match", "definition_note", "fieldwork_start", "fieldwork_end", "source_file",
        "source_page_or_table"]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def wmean(vals, w):
    return sum(v * x for v, x in zip(vals, w)) / sum(w)


def wmedian(vals, w):
    pairs = sorted(zip(vals, w))
    half = sum(w) / 2
    acc = 0.0
    for v, x in pairs:
        acc += x
        if acc >= half:
            return v


def party(r):
    """Fig. 2 groups: partisans plus leaners (reproduces N = 2777 / 1022 / 2320 and every Fig. 2 mean)."""
    if r["QPID1"] == "1" or r["QPID_I"] == "1":
        return "dem"
    if r["QPID1"] == "2" or r["QPID_I"] == "2":
        return "rep"
    if r["QPID_I"] == "3":
        return "ind"
    return None


# ---------------------------------------------------------------- transcription passes of the PDF numbers
def parse_table1(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"\s*(Carbon Tax|Siting RE|100% RE|GND)\s+(\d+)\s+(\d+\.\d)\s", line)
        if m:
            out[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return out


def parse_worry(text):
    flat = re.sub(r"\s+", " ", text)
    est = re.search(r"Mest\s*=\s*(\d+\.\d)", flat)
    real = re.search(r"Mreal\s*=\s*(\d+)", flat)
    return (float(real.group(1)) if real else None, float(est.group(1)) if est else None)


def transcription_passes():
    p3_1 = (TR / "article_p3_pass1_layout.txt").read_text()
    p3_2 = (TR / "article_p3_pass2_raw.txt").read_text()
    t1 = {1: parse_table1(p3_1), 2: parse_table1(p3_2)}
    w = {1: parse_worry(p3_1), 2: parse_worry(p3_2)}
    rows = []
    for k, lab in [("worry_climate", "worry text p.3")] + [(k, "Table 1 p.3") for k in TABLE1_LABEL]:
        for p in (1, 2):
            if k == "worry_climate":
                real, est = w[p]
            else:
                real, est = t1[p][TABLE1_LABEL[k]]
            rows.append({"item_id": k, "location": lab, "pass": p,
                         "method": "pdftotext -layout" if p == 1 else "pdftotext -raw",
                         "actual_printed": real, "perceived_printed": est})
    with open(TR / "article_numbers_two_passes.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)
    return rows


# ---------------------------------------------------------------- main build
def main():
    micro = list(csv.DictReader(open(RAW / MICRO, newline="")))
    sdf3 = list(csv.DictReader(open(RAW / SDF3, newline="")))
    nat3 = next(r for r in sdf3 if r["Population"] == "USA")
    states3 = {r["Code"]: r for r in sdf3 if r["Code"] != "NA"}
    assert len(micro) == 6119 and len(states3) == 51
    assert all(num(r["Weight"]) is not None for r in micro)
    for col in [c for v in ITEMS.values() for c in v[:2]]:
        assert all(num(r[col]) is not None and 0 <= num(r[col]) <= 100 for r in micro), col

    wb = openpyxl.load_workbook(RAW / SRCDATA, read_only=True)
    fig1 = [r for r in wb["Figure 1"].iter_rows(values_only=True)]
    fig1_nat = dict(zip(fig1[2][7:12], fig1[3][7:12]))  # Worried, CarbonTax, SiteRE, RE2035, GND
    fig2 = [r for r in wb["Figure 2"].iter_rows(values_only=True)][2:]
    fig2 = [r for r in fig2 if r[0] is not None]
    fig4 = [r for r in wb["Figure 4"].iter_rows(values_only=True)][3:]
    fig4a = {r[1]: (r[0], r[2]) for r in fig4 if r[1]}
    sup = {}
    for sheet, panels in [("Supplemental Figure 2", ("carbon_tax", "site_re_public_land")),
                          ("Supplemental Figure 3", ("re100_by_2035", "green_new_deal")),
                          ("Supplemental Figure 4", ("worry_climate_state", "carbon_tax_state"))]:
        rows = [r for r in wb[sheet].iter_rows(values_only=True)]
        # the 'Supplemental Figure 3' sheet is offset by 21 blank columns: locate the two 'State' header cells
        header = rows[2]
        state_cols = [i for i, v in enumerate(header) if v == "State"]
        assert len(state_cols) == 2, (sheet, state_cols)
        for panel, c in zip(panels, state_cols):
            sup[panel] = {r[c]: (r[c - 1], r[c + 1]) for r in rows[3:] if r[c]}
            assert len(sup[panel]) == 51, (sheet, panel, len(sup[panel]))
    sup["worry_climate"] = fig4a

    # Figure 2 source data -> transcription/source_data_fig2.csv
    with open(TR / "source_data_fig2.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["party", "policy", "norm", "estimate", "lower_ci", "upper_ci"])
        for r in fig2:
            wr.writerow([r[3], r[4], r[5], r[0], r[1], r[2]])

    passes = transcription_passes()
    report = []
    # two-pass agreement and agreement with the machine-readable files
    pass_ok = True
    for k in ITEMS:
        p1 = [r for r in passes if r["item_id"] == k and r["pass"] == 1][0]
        p2 = [r for r in passes if r["item_id"] == k and r["pass"] == 2][0]
        same = (p1["actual_printed"], p1["perceived_printed"]) == (p2["actual_printed"], p2["perceived_printed"])
        sdf3_t = float(nat3[ITEMS[k][2]])
        fig1_t = float(fig1_nat[ITEMS[k][2]])
        ok = same and p1["actual_printed"] == sdf3_t == fig1_t
        pass_ok &= ok
        report.append(f"   {k}: pass1 {p1['actual_printed']}/{p1['perceived_printed']} pass2 {p2['actual_printed']}/{p2['perceived_printed']} "
                      f"SDF3 actual {sdf3_t} Fig1 source data {fig1_t} -> {'agree' if ok else 'DISAGREE'}")

    pairs = []
    unverified = []
    sd = f"{MICRO} (Supplementary Data File 1, participant data)"

    def row(unit_type, unit_id, unit_name, estimator, target, item_id, vals, w, weighted, t, page):
        mean = wmean(vals, w) if weighted else st.mean(vals)
        med = wmedian(vals, w) if weighted else st.median(vals)
        return {"source_id": SOURCE_ID, "wave": WAVE, "unit_type": unit_type, "unit_id": unit_id,
                "unit_name": unit_name, "estimator": estimator, "target": target, "item_id": item_id,
                "h_value": round(mean, 2), "h_stat": "mean (weighted, Ipsos weights)" if weighted else "mean (unweighted)",
                "h_mean": round(mean, 2), "h_median": med, "h_n": len(vals), "pct_dk": "",
                "t_value": t["value"], "t_flag": t["flag"], "t_source": t["source"], "t_reference_year": t["year"],
                "truth_type": "same_survey", "definition_match": t["match"], "definition_note": t["note"],
                "fieldwork_start": FW_START, "fieldwork_end": FW_END, "source_file": sd, "source_page_or_table": page}

    # national rows
    W = [num(r["Weight"]) for r in micro]
    for k, (col, _, c3) in ITEMS.items():
        vals = [num(r[col]) for r in micro]
        t = dict(NATIONAL_T[k], value=float(nat3[c3]))
        pairs.append(row("country", "US", "United States", "US adults", "US adults", k + "_us", vals, W, True, t,
                         "Table 1 p.3 (policies) / text p.3 (worry); recomputed from participant data"))
    # party rows
    groups = defaultdict(list)
    for r in micro:
        p = party(r)
        if p:
            groups[p].append(r)
    assert {k: len(v) for k, v in groups.items()} == {"dem": 2777, "rep": 2320, "ind": 1022}
    pname = {"dem": "Democrats (including leaners)", "rep": "Republicans (including leaners)", "ind": "Independents (no lean)"}
    fig2_actual = {(r[3], r[4]): r[0] for r in fig2 if r[5] == "Actual"}
    for p in ("dem", "ind", "rep"):
        sub = groups[p]
        w = [num(r["Weight"]) for r in sub]
        for k, (col, _, c3) in ITEMS.items():
            vals = [num(r[col]) for r in sub]
            t = dict(NATIONAL_T[k], value=float(nat3[c3]))
            act = fig2_actual.get(({"dem": "Democrat", "rep": "Republican", "ind": "Independent"}[p], FIG2_LABEL[k] + " US"))
            note = t["note"] + (f" Fig. 2 source data also prints the actual support among {pname[p].split(' (')[0]} from the same YPCCC poll: {round(float(act), 1)}%." if isinstance(act, (int, float)) else "")
            pairs.append(row("group", f"US_{p}_estimating_all", f"{pname[p]} estimating US adults", pname[p], "US adults",
                             k + "_us", vals, w, True, dict(t, note=note), "Fig. 2 p.4 (source data sheet 'Figure 2'); recomputed from participant data"))
    # state rows
    by_state = defaultdict(list)
    for r in micro:
        by_state[r["MRK_STATE1"]].append(r)
    assert set(by_state) == set(states3)
    state_means = []
    for fips in sorted(states3, key=lambda c: states3[c]["Population"]):
        sub = by_state[fips]
        name = states3[fips]["Population"]
        usps = FIPS_USPS[fips]
        w = [num(r["Weight"]) for r in sub]
        small = f" Small state sample (n={len(sub)})." if len(sub) < 30 else ""
        rec = {"state": name, "usps": usps, "fips": fips, "n": len(sub)}
        for k, (col, scol, c3) in ITEMS.items():
            vals = [num(r[col]) for r in sub]
            svals = [num(r[scol]) for r in sub]
            rec[k + "_us_mean"] = round(st.mean(vals), 3)
            rec[k + "_us_wmean"] = round(wmean(vals, w), 3)
            rec[k + "_us_median"] = st.median(vals)
            rec[k + "_state_mean"] = round(st.mean(svals), 3)
            rec[k + "_state_wmean"] = round(wmean(svals, w), 3)
            rec[k + "_state_median"] = st.median(svals)
            # published pluralistic-ignorance figure (real - perceived, unweighted) for the national item
            pub = sup[k][name][0]
            rec[k + "_us_pub_gap"] = round(pub, 3)
            rec[k + "_us_gap_check"] = round(float(nat3[c3]) - st.mean(vals), 3)
            t = dict(NATIONAL_T[k], value=float(nat3[c3]))
            page = {"worry_climate": "Fig. 4A p.6", "carbon_tax": "Suppl. Fig. 2A", "site_re_public_land": "Suppl. Fig. 2B",
                    "re100_by_2035": "Suppl. Fig. 3A", "green_new_deal": "Suppl. Fig. 3B"}[k]
            pairs.append(row("state", f"US_{usps}", name, f"residents of {name}", "US adults", k + "_us", vals, w, False,
                             dict(t, note=t["note"] + " State mean is unweighted, as in the published state figures." + small),
                             page + " (source data; recomputed from participant data)"))
            if k in STATE_T:
                tv = float(states3[fips][c3])
                pub_s = sup[k + "_state"][name][0]
                rec[k + "_state_pub_gap"] = round(pub_s, 3)
                rec[k + "_state_gap_check"] = round(tv - st.mean(svals), 3)
                ts = dict(STATE_T[k], value=tv)
                pairs.append(row("state", f"US_{usps}", name, f"residents of {name}", f"residents of {name}", k + "_state",
                                 svals, w, False, dict(ts, note=ts["note"] + " State mean is unweighted, as in the published state figures." + small),
                                 ("Suppl. Fig. 4A" if k == "worry_climate" else "Suppl. Fig. 4B") + " (source data; recomputed from participant data); truth from Supplementary Data File 3"))
        state_means.append(rec)
    with open(TR / "state_means.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(state_means[0].keys()))
        wr.writeheader()
        wr.writerows(state_means)

    # unverified: own-state estimates for the three policies without a state truth; party x state items
    for k in ("site_re_public_land", "re100_by_2035", "green_new_deal"):
        scol = ITEMS[k][1]
        vals = [num(r[scol]) for r in micro]
        unverified.append({"source_id": SOURCE_ID, "item_id": k + "_state", "unit_scope": "51 states (own-state estimate)",
                           "h_summary": f"all-respondent weighted mean {wmean(vals, W):.1f}, unweighted {st.mean(vals):.1f}; per-state means computable from {MICRO}",
                           "reason": "no per-state truth: Supplementary Data File 3 prints NA for this policy at state level and YCOM carries no matching item"})
    for k in ITEMS:
        unverified.append({"source_id": SOURCE_ID, "item_id": k + "_state", "unit_scope": "party groups (Fig. 2 'State' bars)",
                           "h_summary": "Fig. 2 source data: party means of own-state estimates (transcription/source_data_fig2.csv)",
                           "reason": "truth varies with each respondent's state; no single t_value for a national party group"})
    with open(HERE / "unverified.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["source_id", "item_id", "unit_scope", "h_summary", "reason"])
        wr.writeheader()
        wr.writerows(unverified)

    # YCOM 2021 cross-check of the state truths
    ycom = list(csv.DictReader(open(RAW / "yale" / "ycom_us_2021_data.tsv", newline=""), delimiter="\t"))
    ycom_state = {r["GeoName"]: r for r in ycom if r["GeoType"] == "State"}
    ycom_nat = next(r for r in ycom if r["GeoType"] == "National")
    xrows = []
    for fips, r in sorted(states3.items(), key=lambda kv: kv[1]["Population"]):
        y = ycom_state[r["Population"]]
        xrows.append({"state": r["Population"], "usps": FIPS_USPS[fips], "worried_sdf3": r["Worried"], "worried_ycom2021": y["worried"],
                      "carbontax_sdf3": r["CarbonTax"], "reducetax_ycom2021": y["reducetax"]})
    with open(VAL / "truth_crosscheck_ycom2021.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(xrows[0].keys()))
        wr.writeheader()
        wr.writerows(xrows)
    n_match_w = sum(round(float(x["worried_ycom2021"])) == int(x["worried_sdf3"]) for x in xrows)
    n_match_t = sum(round(float(x["reducetax_ycom2021"])) == int(x["carbontax_sdf3"]) for x in xrows)
    dw = [float(x["worried_ycom2021"]) - int(x["worried_sdf3"]) for x in xrows]
    dt = [float(x["reducetax_ycom2021"]) - int(x["carbontax_sdf3"]) for x in xrows]

    with open(HERE / "pairs.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=COLS)
        wr.writeheader()
        wr.writerows(pairs)

    # ---------------------------------------------------------------- validation report
    counts = defaultdict(int)
    for r in pairs:
        counts[(r["unit_type"], r["item_id"])] += 1
    print(f"1. Rows: {len(pairs)} in pairs.csv; by unit_type: "
          + ", ".join(f"{u} {sum(v for (uu, _), v in counts.items() if uu == u)}" for u in ("country", "group", "state"))
          + f"; items: {sorted(set(r['item_id'] for r in pairs))}")
    hs = [r["h_value"] for r in pairs]
    ts = [r["t_value"] for r in pairs]
    print(f"   h_value range {min(hs)}-{max(hs)}; t_value range {min(ts)}-{max(ts)}; outside [0,100]: "
          f"{sum(not 0 <= x <= 100 for x in hs + ts)}; blank t_value: {sum(r['t_value'] in ('', None) for r in pairs)}; "
          f"blank h: {sum(r['h_value'] in ('', None) for r in pairs)}; h_n range {min(r['h_n'] for r in pairs)}-{max(r['h_n'] for r in pairs)}")
    print(f"   state rows with n < 30: {sorted((r['unit_name'], r['h_n']) for r in pairs if r['unit_type'] == 'state' and r['h_n'] < 30 and r['item_id'].endswith('_us') and r['item_id'].startswith('worry'))}")
    print("2. Two-pass transcription of the PDF numbers (actual/perceived) against Supplementary Data File 3 and the Fig. 1 source data:")
    print("\n".join(report))
    print(f"   all agree: {pass_ok}")
    nat_rows = {r["item_id"]: r for r in pairs if r["unit_type"] == "country"}
    print("3. Recomputed weighted national means vs Table 1 / text (pass 1):")
    for k in ITEMS:
        p1 = [r for r in passes if r["item_id"] == k and r["pass"] == 1][0]
        print(f"   {k}: recomputed {nat_rows[k + '_us']['h_mean']} printed {p1['perceived_printed']} -> {'agree' if round(nat_rows[k + '_us']['h_mean'], 1) == p1['perceived_printed'] else 'DISAGREE'}")
    print("4. Party rows vs Fig. 2 source data (weighted means, partisans plus leaners):")
    fig2_perc = {(r[3], r[4]): r[0] for r in fig2 if r[5] == "Perceived"}
    bad = 0
    for r in pairs:
        if r["unit_type"] == "group":
            p = {"US_dem_estimating_all": "Democrat", "US_rep_estimating_all": "Republican", "US_ind_estimating_all": "Independent"}[r["unit_id"]]
            k = r["item_id"][:-3]
            ref = fig2_perc[(p, FIG2_LABEL[k] + " US")]
            if abs(ref - r["h_mean"]) > 0.01:
                bad += 1
    print(f"   15 party rows, {15 - bad} agree within 0.01, {bad} differ")
    print("5. State rows vs the published state figures (real minus unweighted state mean; Fig. 4A, Suppl. Figs 2-4):")
    nb = defaultdict(int)
    nt = 0
    for rec in state_means:
        for k in ITEMS:
            nt += 1
            nb[k + "_us"] += abs(rec[k + "_us_pub_gap"] - rec[k + "_us_gap_check"]) > 0.01
            if k in STATE_T:
                nt += 1
                nb[k + "_state"] += abs(rec[k + "_state_pub_gap"] - rec[k + "_state_gap_check"]) > 0.01
    print(f"   {nt} state figure values checked, {nt - sum(nb.values())} agree within 0.01; differing, by panel: {dict(nb) or 'none'}")
    # the 100% RE panel (Suppl. Fig. 3A) reproduces from the siting-RE column instead
    sre = sum(abs(sup["re100_by_2035"][rec["state"]][0] - (66 - rec["site_re_public_land_us_mean"])) < 0.01 for rec in state_means)
    print(f"   Suppl. Fig. 3A ('100% RE') equals 66 minus the unweighted state mean of the siting-RE column (GRID_GTS1_3) in {sre}/51 states: "
          "the published panel was computed from the wrong column; pairs.csv uses the 100% RE column (GRID_GTS1_4) with truth 66")
    print("6. State truths (Supplementary Data File 3) vs YCOM 2021 release (validation/truth_crosscheck_ycom2021.csv):")
    print(f"   worried: {n_match_w}/51 states match after rounding; YCOM2021 minus SDF3 mean {st.mean(dw):+.2f} (range {min(dw):+.1f} to {max(dw):+.1f})")
    print(f"   carbon tax: {n_match_t}/51 match; YCOM2021 minus SDF3 mean {st.mean(dt):+.2f} (range {min(dt):+.1f} to {max(dt):+.1f})")
    print(f"   YCOM 2021 national: worried {ycom_nat['worried']}, reducetax {ycom_nat['reducetax']} (truth used: 66 and 67 from the Dec 2020 national surveys)")
    print(f"7. unverified.csv: {len(unverified)} rows")


if __name__ == "__main__":
    main()
