#!/usr/bin/env python3
"""Build data/v3/meta_yale_climate_2022_2023 from the HDX aggregate files (stdlib only).

Run from anywhere:  /usr/bin/python3 -I data/v3/meta_yale_climate_2022_2023/build.py
Reads   data/raw/v3/meta_yale_climate_2022_2023/ (see sources.csv; sha256 asserted below)
Writes  pairs_categorical.csv, items.yaml,
        transcription/ccos_2022_cells.csv, transcription/ccos_2023_cells.csv (every cell as read, unrounded)
Deterministic: no clock, no network, sorted output.
"""
import csv
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "raw" / "v3" / "meta_yale_climate_2022_2023"
SOURCE_ID = "meta_yale_climate_2022_2023"

F2022 = "climate_change_opinion_survey_2022_aggregated.xlsx"
F2023 = "climate_change_opinion_survey_2023_aggregated.xlsx.csv"
FCODE = "climate_change_opinion_survey_complete_codebooks_2021to2023.xlsx"
SHA = {
    F2022: "ef21a68c90571a5b1206edf4fc248097ac6043780a67e507c5828c0f53304590",
    F2023: "75d54c64bd42ab6a6b1fef1ef9728760b6578916e7ef2b3d65d20b0186c83451",
    FCODE: "785d9aa74242c490637983bfb6801bba1a26d928b5659383b5fcb585b6c85a8d",
}

# Fieldwork: HDX resource descriptions ("fielded on Facebook between March 25, 2022 and April 14, 2022";
# "fielded on Facebook August 3 - September 3, 2023") and the Yale report pages ("Interview dates: ...").
WAVES = {
    "ccos_2022": {"start": "2022-03-25", "end": "2022-04-14", "file": F2022},
    "ccos_2023": {"start": "2023-08-03", "end": "2023-09-03", "file": F2023},
}

SAMPLE_NOTE = {
    "ccos_2022": ("NOT nationally representative: Facebook monthly active users aged 18+, surveyed on Facebook; "
                  "weighted by Meta to the demographics of the country's population (file Readme: 'the sample was "
                  "limited to monthly active Facebook users'). Shares are weighted percent of all respondents, "
                  "refusals in the base. n_country = '(Unweighted Base)' row."),
    "ccos_2023": ("NOT nationally representative: Facebook monthly active users aged 18+, surveyed on Facebook; "
                  "weighted by Meta (same design as 2022; the 2023 CSV has no Readme). Shares are the file's 'pct' "
                  "(weighted, 'No response' in the base). n_country = column 'N' rounded to an integer; the file "
                  "does not say whether N is the unweighted base."),
}

IPCC = ("IPCC (2021), Climate Change 2021: The Physical Science Basis, Working Group I contribution to the Sixth "
        "Assessment Report, Summary for Policymakers, statement A.1 (p. 4), "
        "https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_SPM.pdf")

ITEMS = [
    {
        "item_id": "ccos_climate_change_happening",
        "var_2022": "climate_happening",
        "var_2023": "cc_hap",
        "response_format": "single choice, three options; refusal / no response kept in the base by the publisher",
        "options_substantive": ["Yes", "No", "Don't know"],
        "truth_option": "Yes",
        "dk_option": "Don't know",
        "near_miss_option": "",
        "truth_flag": "scientific_consensus",
        "truth_type": "scientific_consensus",
        "truth_reference_year": 2021,
        "definition_match": "yes",
        "include_in_main": True,
        "truth_source": IPCC,
        "truth_note": ("IPCC AR6 WG1 SPM A.1: 'It is unequivocal that human influence has warmed the atmosphere, "
                       "ocean and land. Widespread and rapid changes in the atmosphere, ocean, cryosphere and "
                       "biosphere have occurred.' The question defines climate change as past warming over 150 "
                       "years plus future warming and resulting climate change; the observed part is settled, the "
                       "future part is a projection (AR6 SPM B.1), so 'Yes' is keyed."),
    },
    {
        "item_id": "ccos_climate_change_cause",
        "var_2022": "climate_beliefs",
        "var_2023": "cc_cause",
        "response_format": ("single choice, five options, asked of all respondents ('Assuming climate change is "
                            "happening'); no don't-know option; refusal / no response kept in the base"),
        "options_substantive": [
            "Caused mostly by human activities",
            "Caused mostly by natural changes in the environment",
            "Caused about equally by human activities and natural changes",
            "Other",
            "None of the above because climate change isn't happening",
        ],
        "truth_option": "Caused mostly by human activities",
        "dk_option": "",
        "near_miss_option": "Caused about equally by human activities and natural changes",
        "truth_flag": "scientific_consensus",
        "truth_type": "scientific_consensus",
        "truth_reference_year": 2021,
        "definition_match": "yes",
        "include_in_main": True,
        "truth_source": IPCC + "; statement A.1.3 for the size of the human share",
        "truth_note": ("IPCC AR6 WG1 SPM A.1.3: 'The likely range of total human-caused global surface temperature "
                       "increase from 1850-1900 to 2010-2019 is 0.8°C to 1.3°C, with a best estimate of 1.07°C. "
                       "[...] natural drivers changed global surface temperature by -0.1°C to +0.1°C'. So 'mostly "
                       "by human activities' is the one correct option. 'Caused about equally by human activities "
                       "and natural changes' is a near miss and is scored NOT correct (its share is in "
                       "pct_near_miss); 'Other' and 'None of the above because climate change isn't happening' "
                       "are not correct."),
    },
]

# ISO 3166-1 alpha-2 (as in the 2023 file, lower case) -> alpha-3. Kosovo has no ISO code: 'xk' -> XKX is the
# user-assigned code used by the World Bank and the EU. Hong Kong, Taiwan and Puerto Rico have ISO codes but are
# territories; all four are flagged in unit_note.
ISO3 = {
    "ae": "ARE", "al": "ALB", "am": "ARM", "ao": "AGO", "ar": "ARG", "at": "AUT", "au": "AUS", "az": "AZE",
    "ba": "BIH", "bd": "BGD", "be": "BEL", "bf": "BFA", "bg": "BGR", "bj": "BEN", "bo": "BOL", "br": "BRA",
    "bw": "BWA", "ca": "CAN", "cd": "COD", "ch": "CHE", "ci": "CIV", "cl": "CHL", "cm": "CMR", "co": "COL",
    "cr": "CRI", "cy": "CYP", "cz": "CZE", "de": "DEU", "dk": "DNK", "do": "DOM", "dz": "DZA", "ec": "ECU",
    "eg": "EGY", "es": "ESP", "fi": "FIN", "fr": "FRA", "gb": "GBR", "gh": "GHA", "gr": "GRC", "gt": "GTM",
    "hk": "HKG", "hn": "HND", "hr": "HRV", "ht": "HTI", "hu": "HUN", "id": "IDN", "ie": "IRL", "il": "ISR",
    "in": "IND", "iq": "IRQ", "it": "ITA", "jm": "JAM", "jo": "JOR", "jp": "JPN", "ke": "KEN", "kh": "KHM",
    "kr": "KOR", "kw": "KWT", "la": "LAO", "lb": "LBN", "lk": "LKA", "lt": "LTU", "ly": "LBY", "ma": "MAR",
    "mk": "MKD", "mw": "MWI", "mx": "MEX", "my": "MYS", "mz": "MOZ", "ng": "NGA", "ni": "NIC", "nl": "NLD",
    "no": "NOR", "np": "NPL", "nz": "NZL", "om": "OMN", "pa": "PAN", "pe": "PER", "ph": "PHL", "pk": "PAK",
    "pl": "POL", "pr": "PRI", "pt": "PRT", "py": "PRY", "qa": "QAT", "ro": "ROU", "rs": "SRB", "sa": "SAU",
    "se": "SWE", "sg": "SGP", "sk": "SVK", "sn": "SEN", "sv": "SLV", "th": "THA", "tn": "TUN", "tr": "TUR",
    "tt": "TTO", "tw": "TWN", "tz": "TZA", "us": "USA", "uy": "URY", "uz": "UZB", "vn": "VNM",
    "xk": "XKX", "ye": "YEM", "za": "ZAF", "zm": "ZMB",
}
# One display name per ISO3 (used as country_name / unit_name in both waves).
NAME = {
    "ARE": "United Arab Emirates", "ALB": "Albania", "ARM": "Armenia", "AGO": "Angola", "ARG": "Argentina",
    "AUT": "Austria", "AUS": "Australia", "AZE": "Azerbaijan", "BIH": "Bosnia and Herzegovina",
    "BGD": "Bangladesh", "BEL": "Belgium", "BFA": "Burkina Faso", "BGR": "Bulgaria", "BEN": "Benin",
    "BOL": "Bolivia", "BRA": "Brazil", "BWA": "Botswana", "CAN": "Canada",
    "COD": "Democratic Republic of the Congo", "CHE": "Switzerland", "CIV": "Côte d'Ivoire", "CHL": "Chile",
    "CMR": "Cameroon", "COL": "Colombia", "CRI": "Costa Rica", "CYP": "Cyprus", "CZE": "Czechia",
    "DEU": "Germany", "DNK": "Denmark", "DOM": "Dominican Republic", "DZA": "Algeria", "ECU": "Ecuador",
    "EGY": "Egypt", "ESP": "Spain", "FIN": "Finland", "FRA": "France", "GBR": "United Kingdom", "GHA": "Ghana",
    "GRC": "Greece", "GTM": "Guatemala", "HKG": "Hong Kong", "HND": "Honduras", "HRV": "Croatia",
    "HTI": "Haiti", "HUN": "Hungary", "IDN": "Indonesia", "IRL": "Ireland", "ISR": "Israel", "IND": "India",
    "IRQ": "Iraq", "ITA": "Italy", "JAM": "Jamaica", "JOR": "Jordan", "JPN": "Japan", "KEN": "Kenya",
    "KHM": "Cambodia", "KOR": "South Korea", "KWT": "Kuwait", "LAO": "Laos", "LBN": "Lebanon",
    "LKA": "Sri Lanka", "LTU": "Lithuania", "LBY": "Libya", "MAR": "Morocco", "MKD": "North Macedonia",
    "MWI": "Malawi", "MEX": "Mexico", "MYS": "Malaysia", "MOZ": "Mozambique", "NGA": "Nigeria",
    "NIC": "Nicaragua", "NLD": "Netherlands", "NOR": "Norway", "NPL": "Nepal", "NZL": "New Zealand",
    "OMN": "Oman", "PAN": "Panama", "PER": "Peru", "PHL": "Philippines", "PAK": "Pakistan", "POL": "Poland",
    "PRI": "Puerto Rico", "PRT": "Portugal", "PRY": "Paraguay", "QAT": "Qatar", "ROU": "Romania",
    "SRB": "Serbia", "SAU": "Saudi Arabia", "SWE": "Sweden", "SGP": "Singapore", "SVK": "Slovakia",
    "SEN": "Senegal", "SLV": "El Salvador", "THA": "Thailand", "TUN": "Tunisia", "TUR": "Türkiye",
    "TTO": "Trinidad and Tobago", "TWN": "Taiwan", "TZA": "Tanzania", "USA": "United States",
    "URY": "Uruguay", "UZB": "Uzbekistan", "VNM": "Vietnam", "XKX": "Kosovo", "YEM": "Yemen",
    "ZAF": "South Africa", "ZMB": "Zambia",
}
UNIT_NOTE = {
    "XKX": "Kosovo: no ISO 3166-1 code; XKX is the user-assigned code (World Bank / EU usage)",
    "HKG": "territory (Hong Kong SAR, China), ISO 3166-1 code HKG",
    "TWN": "Taiwan, ISO 3166-1 code TWN",
    "PRI": "territory of the United States (Puerto Rico), ISO 3166-1 code PRI",
}
# 2022 sheet column label (verbatim, typos kept) -> alpha-2. Labels equal to the 2023 'country' label are
# resolved through the 2023 file; this table lists only the labels that differ.
ALIAS_2022 = {
    "Bolivia (Plurinational State of)": "bo",
    "Congo (Democratic Republic of the)": "cd",
    "Cote d'Ivoire": "ci",
    "Czechia": "cz",
    "Lao People's Democratic Republic": "la",
    "North MAcedonia": "mk",
    "Turkey": "tr",
    "United States": "us",
}
GROUPS_2022 = {"Asian & Pacific Islands", "Caribbean", "Sub-Saharan Africa"}
GROUPS_2023 = {"api": "Asian & Pacific Islands", "crb": "Other Caribbean", "ssa": "Other Sub-Saharan Africa"}

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_xlsx(path):
    """Minimal stdlib xlsx reader: {sheet name: [(row number, {column letters: text})]}."""
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find(NS + "sheets"):
        target = rels[s.get(RNS + "id")].lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).iter(NS + "row"):
            cells = {}
            for c in row.findall(NS + "c"):
                col = re.match(r"[A-Z]+", c.get("r")).group()
                v = c.find(NS + "v")
                if c.get("t") == "s":
                    val = shared[int(v.text)]
                elif c.get("t") == "inlineStr":
                    val = "".join(t.text or "" for t in c.iter(NS + "t"))
                else:
                    val = v.text if v is not None else ""
                cells[col] = val
            rows.append((int(row.get("r")), cells))
        out[s.get("name")] = rows
    return out


def norm(s):
    """Straighten curly apostrophes so option labels match across the 2022 sheets, 2023 CSV and codebook."""
    return s.replace("\u2019", "'").strip()


def wording_2022(wb, var):
    for _, d in wb["Codebook"]:
        if d.get("A") == var:
            q = re.sub(r"\s*\n\s*", " ", d["B"]).strip()
            opts = [norm(o) for o in d["C"].split("\n")]
            return q, opts
    raise KeyError(var)


def wording_2023(cb, var):
    qs = {norm(re.sub(r"\s+", " ", d.get("E", ""))) for _, d in cb["All Questions"] if d.get("A") == var}
    assert len(qs) == 1, (var, qs)
    levels = [(int(d["C"]), norm(d["B"])) for _, d in cb["Response Levels"] if d.get("A") == var]
    return qs.pop(), [lab for _, lab in sorted(levels)]


def read_2022(wb, var, item):
    """-> {alpha2 or group label: {'label':..., 'n': int, 'shares': {option: float}}}, cells list."""
    rows = wb[var]
    head = rows[0][1]
    assert head["A"] == var
    labels = {r[1]["A"]: r for r in rows[1:]}
    expected = item["options_substantive"] + ["Refused", "(Unweighted Base)"]
    assert [norm(k) for k in labels] == expected, list(labels)
    by_norm = {norm(k): v for k, v in labels.items()}
    units, cells = {}, []
    for col, name in head.items():
        if col == "A":
            continue
        shares = {}
        for opt in item["options_substantive"] + ["Refused"]:
            rown, d = by_norm[opt]
            raw = d.get(col, "")
            if raw == "":
                # empty cell: only seen in the 'Refused' row (no refusals); checked by the sum assert below
                assert opt == "Refused", (var, name, opt)
                val, derived = 0.0, "empty cell read as 0"
            else:
                val, derived = float(raw), ""
            shares[opt] = val
            cells.append(["ccos_2022", var, name, opt, raw, f"sheet {var}, cell {col}{rown}", derived])
        rown, d = by_norm["(Unweighted Base)"]
        n = d[col]
        assert re.fullmatch(r"\d+", n), (name, n)
        cells.append(["ccos_2022", var, name, "(Unweighted Base)", n, f"sheet {var}, cell {col}{rown}", ""])
        assert abs(sum(shares.values()) - 100) < 1e-6, (var, name, sum(shares.values()))
        units[name] = {"n": int(n), "n_raw": n, "shares": shares, "ref": f"sheet {var}, column {col} ({name})"}
    return units, cells


def read_2023(path, var, item):
    units, cells = {}, []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            if r["variable"] != var:
                continue
            u = units.setdefault(r["country_code"], {"label": r["country"], "shares": {}, "Ns": set(), "lines": []})
            assert u["label"] == r["country"]
            opt = norm(r["response"])
            assert opt not in u["shares"], (var, r["country_code"], opt)
            pct = float(r["pct"])
            assert abs(pct - 100 * float(r["prop"])) < 1e-9 and abs(float(r["freq"]) / float(r["N"]) - float(r["prop"])) < 1e-9
            u["shares"][opt] = pct
            u["Ns"].add(r["N"])
            u["lines"].append(i)
            cells.append(["ccos_2023", var, r["country"], opt, r["pct"], f"line {i}", f"N={r['N']}"])
    allowed = item["options_substantive"] + ["No response"]
    for code, u in units.items():
        assert set(u["shares"]) <= set(allowed) and set(item["options_substantive"]) <= set(u["shares"]), (var, code)
        u["shares"].setdefault("No response", 0.0)  # row absent when nobody skipped; sum assert covers it
        assert abs(sum(u["shares"].values()) - 100) < 1e-6, (var, code)
        ns = {float(x) for x in u["Ns"]}
        assert max(ns) - min(ns) < 1e-6, (var, code, u["Ns"])
        u["n_float"] = sorted(ns)[0]
        u["n"] = int(round(u["n_float"]))
        u["ref"] = f"variable {var}, country_code {code}, lines {min(u['lines'])}-{max(u['lines'])}"
    return units, cells


def majority(pct):
    top = max(pct, key=pct.get)
    return top if pct[top] > 50 else "no_majority"


def yq(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    for fn, h in SHA.items():
        assert sha256(RAW / fn) == h, f"sha256 mismatch for {fn}"
    wb = load_xlsx(RAW / F2022)
    cb = load_xlsx(RAW / FCODE)

    # 2023 code book: alpha-2 -> label
    with open(RAW / F2023, encoding="utf-8-sig", newline="") as f:
        code_label_2023 = {r["country_code"]: r["country"] for r in csv.DictReader(f)}
    assert len(code_label_2023) == 110
    assert set(code_label_2023) - set(GROUPS_2023) <= set(ISO3), set(code_label_2023) - set(GROUPS_2023) - set(ISO3)
    assert {code_label_2023[g] for g in GROUPS_2023} == set(GROUPS_2023.values())
    label_to_code = {lab: c for c, lab in code_label_2023.items() if c not in GROUPS_2023}

    out, cells22, cells23, wording = [], [], [], {}
    for item in ITEMS:
        q22, o22 = wording_2022(wb, item["var_2022"])
        q23, o23 = wording_2023(cb, item["var_2023"])
        # options: 2022 Codebook sheet == ITEMS; 2023 Response Levels are lower-cased + 'no response'
        assert o22 == item["options_substantive"], o22
        assert o23 == [o.lower() for o in item["options_substantive"]] + ["no response"], o23
        assert norm(q22) == q23, (q22, q23)  # same question text in both waves after whitespace/apostrophe norm
        wording[item["item_id"]] = norm(q22)

        u22, c22 = read_2022(wb, item["var_2022"], item)
        u23, c23 = read_2023(RAW / F2023, item["var_2023"], item)
        cells22 += c22
        cells23 += c23
        assert len(u22) == 110 and len(u23) == 110

        per_wave = {"ccos_2022": {}, "ccos_2023": {}}
        for label, u in u22.items():
            if label in GROUPS_2022:
                continue
            code = ALIAS_2022.get(label) or label_to_code.get(label)
            assert code, f"2022 label not mapped: {label!r}"
            assert code not in per_wave["ccos_2022"], label
            per_wave["ccos_2022"][code] = dict(u, label=label, nonresp="Refused")
        for code, u in u23.items():
            if code in GROUPS_2023:
                continue
            per_wave["ccos_2023"][code] = dict(u, nonresp="No response")
        assert len(per_wave["ccos_2022"]) == 107 and len(per_wave["ccos_2023"]) == 107
        assert set(per_wave["ccos_2022"]) == set(per_wave["ccos_2023"])  # same 107 countries/territories

        for wave, units in per_wave.items():
            for code, u in units.items():
                iso3 = ISO3[code]
                opts = item["options_substantive"] + [u["nonresp"]]
                pct = {o: round(u["shares"][o], 1) for o in opts}
                assert all(0 <= v <= 100 for v in pct.values())
                assert abs(sum(pct.values()) - 100) <= 0.31, (wave, code, sum(pct.values()))
                note = SAMPLE_NOTE[wave]
                if wave == "ccos_2023" and abs(u["n_float"] - u["n"]) > 0.01:
                    note += f" N as printed for this unit is not an integer ({u['n_float']:.2f})."
                if iso3 in UNIT_NOTE:
                    note += " Unit: " + UNIT_NOTE[iso3] + "."
                near = item["near_miss_option"]
                out.append({
                    "source_id": SOURCE_ID,
                    "wave": wave,
                    "country_iso3": iso3,
                    "country_name": NAME[iso3],
                    "item_id": item["item_id"],
                    "question_wording": wording[item["item_id"]],
                    "options": json.dumps(opts, ensure_ascii=False),
                    "pct_per_option": json.dumps(pct, ensure_ascii=False),
                    "pct_dk": pct[item["dk_option"]] if item["dk_option"] else "",
                    "pct_correct": pct[item["truth_option"]],
                    "public_majority_option": majority(pct),
                    "truth_option": item["truth_option"],
                    "truth_source": item["truth_source"],
                    "truth_note": item["truth_note"],
                    "fieldwork_start": WAVES[wave]["start"],
                    "fieldwork_end": WAVES[wave]["end"],
                    "n_country": u["n"],
                    "source_file": WAVES[wave]["file"],
                    "source_page_or_sheet": u["ref"],
                    "unit_type": "country",
                    "unit_id": iso3,
                    "unit_name": NAME[iso3],
                    "truth_flag": item["truth_flag"],
                    "sample_note": note,
                    "pct_no_response": pct[u["nonresp"]],
                    "pct_near_miss": pct[near] if near else "",
                    "source_unit_label": u["label"],
                    "truth_reference_year": item["truth_reference_year"],
                    "definition_match": item["definition_match"],
                })

    out.sort(key=lambda r: (r["item_id"], r["wave"], r["country_iso3"]))

    # ---- checks ----
    assert len(out) == 2 * 2 * 107 == 428, len(out)
    keys = [(r["wave"], r["country_iso3"], r["item_id"]) for r in out]
    assert len(set(keys)) == len(keys), "duplicate unit x item x wave"
    for r in out:
        assert re.fullmatch(r"[A-Z]{3}", r["country_iso3"]) and r["country_iso3"] == r["unit_id"]
        assert 0 <= r["pct_correct"] <= 100 and 200 <= r["n_country"] <= 5000, r
        assert r["fieldwork_start"] >= "2020-01-01"
    assert len({r["country_iso3"] for r in out}) == 107 and set(NAME) == set(ISO3.values()) and len(ISO3) == 107
    assert len({ISO3[c] for c in code_label_2023 if c not in GROUPS_2023}) == 107

    cols = list(out[0].keys())
    with open(HERE / "pairs_categorical.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    (HERE / "transcription").mkdir(exist_ok=True)
    for name, cells, extra in (("ccos_2022_cells.csv", cells22, "note"), ("ccos_2023_cells.csv", cells23, "n_column")):
        keep = {i["var_2022"] for i in ITEMS} | {i["var_2023"] for i in ITEMS}
        with open(HERE / "transcription" / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["wave", "variable", "unit_label_as_printed", "response", "value_as_read", "location", extra])
            w.writerows(c for c in cells if c[1] in keep)

    # ---- items.yaml ----
    lines = [
        f"# Item dictionary for {SOURCE_ID} (generated by build.py; edit the ITEMS table there).",
        "# Two fact items of the Meta / Yale Climate Change Opinion Survey, waves 2022 and 2023 (HDX aggregate files, CC0).",
        "# Categorical track: H is the weighted share per option (non-response in the base), T is the keyed option.",
        "# Wording verbatim from the 2022 file's Codebook sheet; identical (after whitespace and apostrophe",
        "# normalisation) to the 2021-2023 codebook's 'All Questions' sheet, asserted in build.py.",
        "items:",
    ]
    for item in ITEMS:
        n_rows = sum(1 for r in out if r["item_id"] == item["item_id"])
        lines += [
            f"  - item_id: {item['item_id']}",
            f"    variable_2022: {item['var_2022']}",
            f"    variable_2023: {item['var_2023']}",
            f"    wording: {yq(wording[item['item_id']])}",
            f"    response_format: {yq(item['response_format'])}",
            "    item_type: categorical",
            "    scale: categorical",
            "    transform: none",
            f"    truth_type: {item['truth_type']}",
            f"    options: {json.dumps(item['options_substantive'], ensure_ascii=False)}",
            '    non_response_label: {"ccos_2022": "Refused", "ccos_2023": "No response"}',
            f"    truth_option: {yq(item['truth_option'])}",
            f"    near_miss_option: {yq(item['near_miss_option'])}",
            f"    truth_flag: {item['truth_flag']}",
            f"    truth_reference_year: {item['truth_reference_year']}",
            f"    definition_match: {yq(item['definition_match'])}",
            f"    include_in_main: {'true' if item['include_in_main'] else 'false'}",
            f"    truth_source: {yq(item['truth_source'])}",
            f"    truth_note: {yq(item['truth_note'])}",
            '    waves: ["ccos_2022", "ccos_2023"]',
            f"    rows: {n_rows}",
        ]
    (HERE / "items.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- summary ----
    print(f"pairs_categorical.csv: {len(out)} rows, {len({r['country_iso3'] for r in out})} units, "
          f"{len(ITEMS)} items, 2 waves")
    for item in ITEMS:
        for wave in WAVES:
            rr = [r for r in out if r["item_id"] == item["item_id"] and r["wave"] == wave]
            pc = sorted(r["pct_correct"] for r in rr)
            maj = sum(1 for r in rr if r["public_majority_option"] == item["truth_option"])
            lo = min(rr, key=lambda r: r["pct_correct"])
            hi = max(rr, key=lambda r: r["pct_correct"])
            print(f"  {item['item_id']} {wave}: n={len(rr)} pct_correct min {pc[0]} ({lo['country_iso3']}) "
                  f"median {pc[len(pc) // 2]} max {pc[-1]} ({hi['country_iso3']}); majority on truth in {maj}; "
                  f"max no-response {max(r['pct_no_response'] for r in rr)}")
    n22 = sum(1 for c in cells22 if c[6])
    print(f"  2022 empty 'Refused' cells read as 0: {n22} (all units incl. groups, both items)")
    print(f"  transcription cells: 2022 {len(cells22)}, 2023 {len(cells23)}")


if __name__ == "__main__":
    main()
