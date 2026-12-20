"""Build data/v3/meta_gender_equality_2020_2021.

Run from anywhere:
    uv run --with openpyxl python -I data/v3/meta_gender_equality_2020_2021/build.py
Stage 1 (only when the raw workbooks and openpyxl are present): read the Data sheets twice (openpyxl, and a
direct read of the sheet XML inside the .xlsx zip), compare every used cell, write transcription/.
Stage 2 (always): checks and pairs.csv / unverified.csv from transcription/.
"""
import csv, hashlib, os, re, zipfile
import xml.etree.ElementTree as ET

D = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(D, "..", "..", ".."))
RAW = os.path.join(REPO, "data", "raw", "v3", "meta_gender_equality_2020_2021")
F20, F21 = os.path.join(RAW, "sog_agg_country_2020.xlsx"), os.path.join(RAW, "sogeh_aggcountrydata_2021.xlsx")
SHA = {F20: "d4e0158b004723d3abb636806d8edda1770e53b8966b87d98f1bd15f6f6a598e",
       F21: "42308afa58bb88ca34c928158fb31ea4325dd994b95d983190ead4235faac3e0"}
T = os.path.join(D, "transcription")
ID20 = ["Year", "Region", "Country", "Internet_Penetration", "Gender"]
V20 = ["a1_agree", "a1_neutral", "a1_disagree", "a2_opps_other", "b4_agree", "b4_neutral", "b4_disagree",
       "b5_man_other", "c3_agree", "c3_neutral", "c3_disagree", "c4_housewife_other"]
ID21 = ["year", "region", "subregion", "gender"]
V21 = ["sog_w2_hh_tsk_eq_ag_strag_ag", "sog_w2_hh_tsk_eq_ag_neutral", "sog_w2_hh_tsk_eq_ag_strdis_dis",
       "sog_w2_hh_tsk_eq_nghbr"]
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def fmt(v):
    """Canonical text for a cell: numbers as the shortest repr, integers without '.0'."""
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        f = float(v)
        return str(int(f)) if f == int(f) else repr(f)
    s = str(v).strip()
    try:
        f = float(s)
        return str(int(f)) if f == int(f) else repr(f)
    except ValueError:
        return s


def read_openpyxl(path, idc, valc):
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["Data"]
    rows = list(ws.iter_rows(values_only=True))
    ix = {n: i for i, n in enumerate(rows[0])}
    return [[fmt(r[ix[c]]) for c in idc + valc] for r in rows[1:] if r[ix[idc[-1]]] is not None]


def read_xml(path, idc, valc):
    """Second reader: the worksheet XML itself (no spreadsheet library)."""
    z = zipfile.ZipFile(path)
    sst = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            sst.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    wbx = ET.fromstring(z.read("xl/workbook.xml"))
    rid = [s.get("{%s}id" % NS["r"]) for s in wbx.find("m:sheets", NS) if s.get("name") == "Data"][0]
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = [r.get("Target") for r in rels if r.get("Id") == rid][0]
    target = target.lstrip("/") if target.startswith("/") else "xl/" + target
    table = []
    for row in ET.fromstring(z.read(target)).iter("{%s}row" % NS["m"]):
        cells = {}
        for c in row.findall("m:c", NS):
            col = re.match(r"[A-Z]+", c.get("r")).group(0)
            n = 0
            for ch in col:
                n = n * 26 + ord(ch) - 64
            v = c.find("m:v", NS)
            if c.get("t") == "s":
                val = sst[int(v.text)]
            elif c.get("t") == "inlineStr":
                val = "".join(t.text or "" for t in c.iter("{%s}t" % NS["m"]))
            else:
                val = v.text if v is not None else None
            cells[n - 1] = val
        table.append(cells)
    ix = {v: k for k, v in table[0].items()}
    return [[fmt(r.get(ix[c])) for c in idc + valc] for r in table[1:] if r.get(ix[idc[-1]]) is not None]


def write(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


try:
    import openpyxl  # noqa
    have = os.path.exists(F20) and os.path.exists(F21)
except ImportError:
    have = False
if have:
    for p, s in SHA.items():
        assert hashlib.sha256(open(p, "rb").read()).hexdigest() == s, "raw file hash differs: " + p
    for tag, p, idc, valc in (("2020", F20, ID20, V20), ("2021", F21, ID21, V21)):
        a, b = read_openpyxl(p, idc, valc), read_xml(p, idc, valc)
        ncell = len(a) * len(idc + valc)
        # the two readers may differ in the last float digit only
        diff = sum(1 for ra, rb in zip(a, b) for x, y in zip(ra, rb)
                   if x != y and not (x and y and re.fullmatch(r"-?[\d.e-]+", x) and re.fullmatch(r"-?[\d.e-]+", y)
                                      and abs(float(x) - float(y)) < 1e-9))
        print(f"stage 1 {tag}: openpyxl rows {len(a)}, xml rows {len(b)}, cells compared {ncell}, differing {diff}")
        assert len(a) == len(b) and diff == 0
        write(os.path.join(T, f"data_sheet_{tag}_used_columns.csv"), idc + valc, a)
    geo = openpyxl.load_workbook(F21, read_only=True, data_only=True)["Geographies"]
    g = [(r[1], r[2]) for r in list(geo.iter_rows(values_only=True))[1:] if r[1] and r[2] and "Grouped" not in str(r[2])]
    write(os.path.join(T, "geographies_2021_sample_size_bands.csv"), ["subregion", "sample_size_band"], g)
else:
    print("stage 1 skipped (raw workbooks or openpyxl missing): using the committed transcription/")

d20 = read(os.path.join(T, "data_sheet_2020_used_columns.csv"))
d21 = read(os.path.join(T, "data_sheet_2021_used_columns.csv"))
assert len(d20) == 369 and len(d21) == 345, (len(d20), len(d21))
assert {r["Year"] for r in d20} == {"2020"} and {r["year"] for r in d21} == {"2021"}

ISO = {"Afghanistan": "AFG", "Albania": "ALB", "Algeria": "DZA", "Angola": "AGO", "Argentina": "ARG", "Armenia": "ARM",
       "Australia": "AUS", "Austria": "AUT", "Azerbaijan": "AZE", "Bahrain": "BHR", "Bangladesh": "BGD",
       "Belarus": "BLR", "Belgium": "BEL", "Benin": "BEN", "Bhutan": "BTN", "Bolivia": "BOL",
       "Bosnia and Herzegovina": "BIH", "Bosnia & Herzegovina": "BIH", "Botswana": "BWA", "Brazil": "BRA",
       "Bulgaria": "BGR", "Burkina Faso": "BFA", "Cambodia": "KHM", "Cameroon": "CMR", "Canada": "CAN", "Chile": "CHL",
       "Colombia": "COL", "Costa Rica": "CRI", "Croatia": "HRV", "Czech Republic": "CZE", "Denmark": "DNK",
       "Dominican Republic": "DOM", "Ecuador": "ECU", "Egypt": "EGY", "El Salvador": "SLV", "Ethiopia": "ETH",
       "Fiji": "FJI", "Finland": "FIN", "France": "FRA", "Georgia": "GEO", "Germany": "DEU", "Ghana": "GHA",
       "Greece": "GRC", "Guatemala": "GTM", "Guinea": "GIN", "Haiti": "HTI", "Honduras": "HND", "Hong Kong": "HKG",
       "Hungary": "HUN", "India": "IND", "Indonesia": "IDN", "Iraq": "IRQ", "Ireland": "IRL", "Israel": "ISR",
       "Italy": "ITA", "Ivory Coast": "CIV", "Jamaica": "JAM", "Japan": "JPN", "Jordan": "JOR", "Kazakhstan": "KAZ",
       "Kenya": "KEN", "Kuwait": "KWT", "Kyrgyz Republic": "KGZ", "Laos": "LAO", "Latvia": "LVA", "Lebanon": "LBN",
       "Lesotho": "LSO", "Libya": "LBY", "Lithuania": "LTU", "Madagascar": "MDG", "Malawi": "MWI", "Malaysia": "MYS",
       "Mali": "MLI", "Mauritania": "MRT", "Mexico": "MEX", "Moldova": "MDA", "Mongolia": "MNG", "Morocco": "MAR",
       "Mozambique": "MOZ", "Myanmar": "MMR", "Nepal": "NPL", "Netherlands": "NLD", "New Zealand": "NZL",
       "Nicaragua": "NIC", "Nigeria": "NGA", "North Macedonia": "MKD", "Norway": "NOR", "Oman": "OMN",
       "Pakistan": "PAK", "Palestine": "PSE", "Panama": "PAN", "Papua New Guinea": "PNG", "Paraguay": "PRY",
       "Peru": "PER", "Philippines": "PHL", "Poland": "POL", "Portugal": "PRT", "Puerto Rico": "PRI", "Qatar": "QAT",
       "Russia": "RUS", "Rwanda": "RWA", "Saudi Arabia": "SAU", "Senegal": "SEN", "Serbia": "SRB", "Singapore": "SGP",
       "Slovakia": "SVK", "Slovenia": "SVN", "South Africa": "ZAF", "South Korea": "KOR", "Spain": "ESP",
       "Sweden": "SWE", "Switzerland": "CHE", "Taiwan": "TWN", "Tanzania": "TZA", "Thailand": "THA",
       "Trinidad and Tobago": "TTO", "Tunisia": "TUN", "Turkey": "TUR", "Uganda": "UGA",
       "United Arab Emirates": "ARE", "United Kingdom": "GBR", "United States of America": "USA", "Uruguay": "URY",
       "Uzbekistan": "UZB", "Vietnam": "VNM", "Zambia": "ZMB", "Zimbabwe": "ZWE"}
assert all(re.fullmatch(r"[A-Z]{3}", v) for v in ISO.values())

ITEMS20 = [("equal_opportunities_neighbors_2020", "a1", "a2_opps_other", "A.1/A.2",
            "men and women should have equal opportunities (e.g. in education, jobs, household decision-making)"),
           ("man_household_expenses_neighbors_2020", "b4", "b5_man_other", "B.4/B.5",
            "household expenses are the responsibility of the man, even if his wife can help him"),
           ("woman_role_home_neighbors_2020", "c3", "c4_housewife_other", "C.3/C.4",
            "a woman's most important role is to take care of her home and children")]
COLS = ("source_id,wave,unit_type,unit_id,unit_name,item_id,h_value,h_stat,h_mean,h_median,h_n,pct_dk,"
        "t_value,t_flag,t_source,t_reference_year,truth_type,definition_match,definition_note,"
        "fieldwork_start,fieldwork_end,source_file,source_page_or_table,"
        "h_raw_out_of_10,t_neutral_pct,t_disagree_pct,h_female,h_male,t_female,t_male,internet_penetration_band,"
        "sample_size_band,sample_note").split(",")
SAMPLE = ("NOT nationally representative: Facebook (2021: Facebook and Instagram) users who opted in, weighted to the "
          "country's ONLINE population only (file Readme/FAQ)")
rows, unv = [], []


def pct(x, scale):
    return f"{float(x) * scale:.2f}".rstrip("0").rstrip(".") if x != "" else ""


def by_gender(data, namecol, gencol):
    out = {}
    for r in data:
        out.setdefault(r[namecol], {})[r[gencol]] = r
    return out


def hull_gap(c, f, m):
    lo, hi = sorted((f, m))
    return max(lo - c, c - hi, 0.0)


# ---- 2020 ----------------------------------------------------------------------------------------
g20 = by_gender(d20, "Country", "Gender")
assert len(g20) == 123 and all(set(v) == {"Female", "Male", "Combined"} for v in g20.values())
countries20 = sorted(n for n in g20 if not n.startswith("Rest of"))
assert len(countries20) == 117 and all(n in ISO for n in countries20), [n for n in countries20 if n not in ISO]
small_dev = []
for name in countries20:
    c, f, m = g20[name]["Combined"], g20[name]["Female"], g20[name]["Male"]
    for item_id, q, hvar, qno, stmt in ITEMS20:
        a, n_, dis, h = (float(c[q + "_agree"]), float(c[q + "_neutral"]), float(c[q + "_disagree"]), float(c[hvar]))
        problems = []
        if not 98 <= a + n_ + dis <= 102:
            problems.append(f"Combined {q} shares agree/neutral/disagree = {c[q + '_agree']}/{c[q + '_neutral']}/"
                            f"{c[q + '_disagree']} sum to {a + n_ + dis:g}, not 100 (+-2)")
        gt = hull_gap(a, float(f[q + "_agree"]), float(m[q + "_agree"]))
        if gt > 1.01:
            problems.append(f"Combined {q}_agree {c[q + '_agree']} lies outside Female {f[q + '_agree']} / Male "
                            f"{m[q + '_agree']}")
        gh = hull_gap(h, float(f[hvar]), float(m[hvar]))
        if gh > 0.1:
            problems.append(f"Combined {hvar} {c[hvar]} lies outside Female {f[hvar]} / Male {m[hvar]} by more than "
                            "0.1 (out of 10)")
        elif gh > 0.011:
            small_dev.append(f"{name} {hvar} C {c[hvar]} F {f[hvar]} M {m[hvar]}")
        if problems:
            unv.append(dict(unit_id=ISO[name], item_id=item_id, reason="Dropped, internally inconsistent cell in "
                            "sog_agg_country_2020.xlsx (Data sheet): " + "; ".join(problems)))
            continue
        rows.append(dict(
            source_id="meta_gender_equality_2020_2021", wave="sogeh_2020", unit_type="country", unit_id=ISO[name],
            unit_name=name, item_id=item_id, h_value=pct(c[hvar], 10), h_stat="mean", h_mean=pct(c[hvar], 10),
            h_median="", h_n="", pct_dk="", t_value=pct(c[q + "_agree"], 1), t_flag="same_survey_agree_share_online_population",
            t_source=f"Same survey and file: variable {q}_agree, weighted percent answering Strongly Agree/Agree to "
                     f"question {qno.split('/')[0]} (base: all who answered the question, including Don't know / "
                     "Prefer not to respond), Combined gender row",
            t_reference_year="2020", truth_type="same_survey", definition_match="approximate",
            definition_note=f"Belief question asks about 'Out of 10 of your neighbors' who believe that {stmt}; H is "
                            "the country mean of the 0-10 answers times 10. Truth is the share of the same country's "
                            "respondents who strongly agree or agree with the statement (a Neutral option exists and "
                            "is not counted as agreement). Reference group is neighbours, not the country, and both H "
                            "and T describe the online population (Facebook users, weighted), so the match is "
                            "approximate.",
            fieldwork_start="2020-07", fieldwork_end="2020-07", source_file="sog_agg_country_2020.xlsx",
            source_page_or_table=f"sheet Data, Gender = Combined, columns {q}_agree and {hvar} (questions {qno}); "
                                 "wording from sheet Codebook",
            h_raw_out_of_10=c[hvar], t_neutral_pct=c[q + "_neutral"], t_disagree_pct=c[q + "_disagree"],
            h_female=pct(f[hvar], 10), h_male=pct(m[hvar], 10), t_female=f[q + "_agree"], t_male=m[q + "_agree"],
            internet_penetration_band="" if c["Internet_Penetration"] == "." else c["Internet_Penetration"],
            sample_size_band="", sample_note=SAMPLE))
for name in sorted(n for n in g20 if n.startswith("Rest of")):
    unv.append(dict(unit_id="", item_id="all 2020 items", reason=f"Not built: '{name}' is a pooled group of "
                    "countries with too few responses (2020 file), not a country"))

# ---- 2021 ----------------------------------------------------------------------------------------
g21 = by_gender(d21, "subregion", "gender")
assert len(g21) == 115 and all(set(v) == {"Female", "Male", "Combined"} for v in g21.values())
countries21 = sorted(n for n in g21 if not n.startswith("Rest of"))
assert len(countries21) == 109 and all(n in ISO for n in countries21), [n for n in countries21 if n not in ISO]
band = {r["subregion"]: r["sample_size_band"] for r in read(os.path.join(T, "geographies_2021_sample_size_bands.csv"))} \
    if os.path.exists(os.path.join(T, "geographies_2021_sample_size_bands.csv")) else {}
I21 = "share_household_tasks_neighbors_2021"
for name in countries21:
    c, f, m = g21[name]["Combined"], g21[name]["Female"], g21[name]["Male"]
    a, n_, dis, h = (c[v] for v in V21)
    if h == "" or a == "":
        unv.append(dict(unit_id=ISO[name], item_id=I21, reason="Dropped: sog_w2_hh_tsk_eq_nghbr is blank for the "
                        "Combined row in sogeh_aggcountrydata_2021.xlsx (values are withheld when a question got "
                        "fewer than 100 responses)"))
        continue
    problems = []
    if not 0.98 <= float(a) + float(n_) + float(dis) <= 1.02:
        problems.append("agreement shares do not sum to 1")
    if f[V21[0]] != "" and m[V21[0]] != "" and hull_gap(float(a), float(f[V21[0]]), float(m[V21[0]])) > 0.0101:
        problems.append(f"Combined agree share {a} outside Female {f[V21[0]]} / Male {m[V21[0]]}")
    if f[V21[3]] != "" and m[V21[3]] != "" and hull_gap(float(h), float(f[V21[3]]), float(m[V21[3]])) > 0.1:
        problems.append(f"Combined neighbour mean {h} outside Female {f[V21[3]]} / Male {m[V21[3]]}")
    if problems:
        unv.append(dict(unit_id=ISO[name], item_id=I21, reason="Dropped, internally inconsistent cell in "
                        "sogeh_aggcountrydata_2021.xlsx: " + "; ".join(problems)))
        continue
    rows.append(dict(
        source_id="meta_gender_equality_2020_2021", wave="sogeh_2021", unit_type="country", unit_id=ISO[name],
        unit_name=name, item_id=I21, h_value=pct(h, 10), h_stat="mean", h_mean=pct(h, 10), h_median="", h_n="",
        pct_dk="", t_value=pct(a, 100), t_flag="same_survey_agree_share_online_population_h_skip_pattern",
        t_source="Same survey and file: variable sog_w2_hh_tsk_eq_ag_strag_ag, weighted proportion answering Strongly "
                 "Agree/Agree to sog_w2_hh_tsk_eq_ag, Combined gender row (times 100)",
        t_reference_year="2021", truth_type="same_survey", definition_match="approximate",
        definition_note="Belief question asks about 'Out of 10 of your neighbors' who believe that girls and boys "
                        "should share household tasks equally; H is the country mean of the 0-10 answers times 10. "
                        "SKIP PATTERN: per the file's Questionnaire sheet the neighbour question was shown only to "
                        "respondents who answered Strongly Agree, Agree or Neither to the own-view question, so H "
                        "excludes people who disagree while T is over all respondents. Reference group is neighbours, "
                        "not the country; online population only (Facebook and Instagram users, weighted).",
        fieldwork_start="2021-08-01", fieldwork_end="2021-08-17", source_file="sogeh_aggcountrydata_2021.xlsx",
        source_page_or_table="sheet Data, gender = Combined, columns sog_w2_hh_tsk_eq_ag_strag_ag and "
                             "sog_w2_hh_tsk_eq_nghbr; wording from sheets Codebook and Questionnaire; dates from sheet FAQ",
        h_raw_out_of_10=h, t_neutral_pct=pct(n_, 100), t_disagree_pct=pct(dis, 100),
        h_female=pct(f[V21[3]], 10), h_male=pct(m[V21[3]], 10), t_female=pct(f[V21[0]], 100),
        t_male=pct(m[V21[0]], 100), internet_penetration_band="", sample_size_band=band.get(name, ""),
        sample_note=SAMPLE))
for name in sorted(n for n in g21 if n.startswith("Rest of")):
    unv.append(dict(unit_id="", item_id=I21, reason=f"Not built: '{name}' is a pooled group of countries (2021 "
                    "file), not a country"))

rows.sort(key=lambda x: (x["wave"], x["item_id"], x["unit_id"]))
keys = [(x["wave"], x["unit_id"], x["item_id"]) for x in rows]
assert len(keys) == len(set(keys)), "duplicate rows"
for x in rows:
    assert 0 <= float(x["h_value"]) <= 100 and 0 <= float(x["t_value"]) <= 100, x
    assert abs(float(x["h_value"]) - 10 * float(x["h_raw_out_of_10"])) < 0.006

# alignment check: the 2020 and 2021 files come from separate surveys; if the country labels are attached to the
# right rows in both, the perceived-neighbour norms must correlate across countries.
def corr(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
h20 = {x["unit_id"]: float(x["h_value"]) for x in rows if x["item_id"] == "equal_opportunities_neighbors_2020"}
h21 = {x["unit_id"]: float(x["h_value"]) for x in rows if x["item_id"] == I21}
common = sorted(set(h20) & set(h21))
r = corr([h20[k] for k in common], [h21[k] for k in common])
print(f"alignment check: corr(H equal opportunities 2020, H share tasks 2021) over {len(common)} common countries = {r:.2f}")
assert r > 0.5

with open(os.path.join(D, "pairs.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
with open(os.path.join(D, "unverified.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["unit_id", "item_id", "reason"], lineterminator="\n")
    w.writeheader()
    w.writerows(unv)
print(f"VALIDATION: rows={len(rows)} units={len(set(x['unit_id'] for x in rows))} items={len(set(x['item_id'] for x in rows))}"
      f" unverified/dropped lines={len(unv)}")
for it in sorted(set(x["item_id"] for x in rows)):
    hv = [float(x["h_value"]) for x in rows if x["item_id"] == it]
    tv = [float(x["t_value"]) for x in rows if x["item_id"] == it]
    print(f"  {it}: n={len(hv)} H {min(hv)}-{max(hv)} T {min(tv)}-{max(tv)} H<T in {sum(a < b for a, b in zip(hv, tv))}")
print(f"  kept with a small Combined-outside-Female/Male deviation (0.011 to 0.1 out of 10): {len(small_dev)}: {small_dev}")
