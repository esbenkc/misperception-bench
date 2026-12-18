#!/usr/bin/env python3
"""Build data/v3/unicef_changing_childhood_2022_2023 (deterministic, standard library only).

Reads the two public respondent-level CSVs of the UNICEF-Gallup Changing Childhood Project from
data/raw/v3/unicef_changing_childhood_2022_2023/ (gitignored) and writes COUNTRY AGGREGATES only:

  pairs_categorical.csv                       one row per country x wave (55 + 21)
  items.yaml                                  two items (the option wording differs between the waves)
  transcription/aggregates_long.csv           every weighted share and unweighted count behind the rows
  transcription/published_figure_check.csv    recomputation of the figures UNICEF printed

Run:  python3 -I data/v3/unicef_changing_childhood_2022_2023/build.py
No respondent-level row is written under data/v3. The raw CSVs are untrusted downloads: run with -I.
"""
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(REPO, "data", "raw", "v3", "unicef_changing_childhood_2022_2023")
SOURCE_ID = "unicef_changing_childhood_2022_2023"

FILES = {
    "unicef_cc_2022_23": dict(
        file="unicef-changing-childhood-data-2022-2023.csv",
        sha256="bfc44afc23d9dc3739913ae84db208c9ec193285ec7fee0ffc94c43ba3cebaee",
        country="countrynew", weight="wgt", heard="WP22125", definition="WP22828",
        n_rows=58146, n_countries=55),
    "unicef_cc_2021": dict(
        file="unicef-changing-childhood-data.csv",
        sha256="bd613197e6f9368a32598ec34ea8a776a08c39c59e63e80f6645b139280ca38e",
        country="COUNTRYNEW", weight="WT", heard="WP22125", definition="WP22126",
        n_rows=22043, n_countries=21),
}

ISO3 = {
    "Afghanistan": "AFG", "Argentina": "ARG", "Azerbaijan": "AZE", "Bangladesh": "BGD", "Brazil": "BRA",
    "Cambodia": "KHM", "Cameroon": "CMR", "Colombia": "COL", "Egypt": "EGY", "Ethiopia": "ETH", "France": "FRA",
    "Germany": "DEU", "Ghana": "GHA", "Greece": "GRC", "Guatemala": "GTM", "India": "IND", "Indonesia": "IDN",
    "Iraq": "IRQ", "Ivory Coast": "CIV", "Japan": "JPN", "Jordan": "JOR", "Kenya": "KEN", "Lebanon": "LBN",
    "Malawi": "MWI", "Malaysia": "MYS", "Mali": "MLI", "Mexico": "MEX", "Morocco": "MAR", "Mozambique": "MOZ",
    "Myanmar": "MMR", "Nepal": "NPL", "Nigeria": "NGA", "Pakistan": "PAK", "Peru": "PER", "Philippines": "PHL",
    "Romania": "ROU", "Russia": "RUS", "Senegal": "SEN", "Sierra Leone": "SLE", "South Africa": "ZAF",
    "South Korea": "KOR", "Spain": "ESP", "Tajikistan": "TJK", "Tanzania": "TZA", "Thailand": "THA",
    "Tunisia": "TUN", "Turkey": "TUR", "Uganda": "UGA", "Ukraine": "UKR", "United Kingdom": "GBR",
    "United States": "USA", "Venezuela": "VEN", "Vietnam": "VNM", "Yemen": "YEM", "Zimbabwe": "ZWE",
}

# 2021 wave: "Data was gathered between ..." per country, 2021 UNICEF Changing Childhood Survey Technical
# Report (Gallup, 71 pp.). Hand-transcribed; transcription/fieldwork_2021_technical_report.csv holds the
# verbatim strings and page numbers. Checked against that file below.
FIELDWORK_2021 = {
    "ARG": ("2021-02-25", "2021-06-03"), "BGD": ("2021-02-21", "2021-04-15"), "BRA": ("2021-02-23", "2021-04-17"),
    "CMR": ("2021-03-03", "2021-03-22"), "ETH": ("2021-03-06", "2021-04-05"), "FRA": ("2021-02-05", "2021-03-10"),
    "DEU": ("2021-02-05", "2021-03-11"), "IND": ("2021-03-06", "2021-04-20"), "IDN": ("2021-03-01", "2021-04-28"),
    "JPN": ("2021-01-15", "2021-03-02"), "KEN": ("2021-03-08", "2021-03-30"), "LBN": ("2021-02-10", "2021-04-13"),
    "MLI": ("2021-03-09", "2021-03-26"), "MAR": ("2021-02-25", "2021-03-18"), "NGA": ("2021-02-25", "2021-03-16"),
    "PER": ("2021-02-17", "2021-04-28"), "ESP": ("2021-02-05", "2021-03-09"), "UKR": ("2021-02-07", "2021-02-17"),
    "GBR": ("2021-02-05", "2021-03-06"), "USA": ("2021-01-11", "2021-02-23"), "ZWE": ("2021-03-06", "2021-03-30"),
}
# 2022-23 wave: only the range is published ("between April 2022 and February 2023", report p. 28 and p. 30).
FIELDWORK_2022_23 = ("2022-04-01", "2023-02-28")

OPT_NEITHER = "(Neither/Something else)"
ITEMS = {
    "unicef_cc_2022_23": dict(
        item_id="unicef_cc_climate_change_definition_2022",
        variable="WP22828 (UN5); filter variable WP22125 (UN4)",
        stem='When you hear the phrase "climate change," which of the following comes to mind?',
        options=["Seasonal changes in weather that occur every year",
                 "More extreme weather events and a rise in average world temperatures resulting from human activity",
                 OPT_NEITHER],
        truth_flag="official_definition",
        include_in_main=True,
        definition_match="close",
        response_format=("two options read out and rotated; 'Neither/Something else', DK and Refused are volunteered "
                         "codes; interviewer probes 'which is closer to your view?' if the respondent says 'Both'"),
        truth_source=("UNICEF press release, 7 December 2023: 'the correct definition as per the United Nations "
                      "Framework Convention on Climate Change (UNFCCC)'; UNICEF Innocenti (2023), The Changing "
                      "Childhood Project: A multigenerational, international survey on climate change knowledge, "
                      "information, trust and identity, pp. 10-13; UNFCCC (1992), Article 1(2), "
                      "https://unfccc.int/resource/docs/convkp/conveng.pdf"),
        truth_note=("Reference year 2022. UNFCCC Art. 1(2): '\"Climate change\" means a change of climate which is "
                    "attributed directly or indirectly to human activity that alters the composition of the global "
                    "atmosphere and which is in addition to natural climate variability observed over comparable "
                    "time periods.' Option 2 (human-caused warming and more extreme weather) is the one UNICEF "
                    "scores as correct; option 1 describes seasons. definition_match: close (the option is a lay "
                    "paraphrase, not the treaty text). Forced choice between two read-out options: guessing "
                    "gives about 50 percent."),
        notes=("Preceded by UN4 [WP22125] 'Have you ever heard of climate change?' (Yes/No/DK/Refused). The "
               "questionnaire prints no skip, and the data file holds UN5 answers for respondents who had not heard "
               "of climate change; UNICEF's published figures drop them. pct_per_option uses UNICEF's base (heard "
               "of climate change); the all-respondent shares are in pct_per_option_all_respondents."),
    ),
    "unicef_cc_2021": dict(
        item_id="unicef_cc_climate_change_definition_2021",
        variable="WP22126 (Q27); filter variable WP22125 (Q26)",
        stem="When you hear the phrase \u201cclimate change,\u201d which of the following comes to mind?",
        options=["Seasonal changes in temperature and weather",
                 "Changes in the world\u2019s weather resulting in more extreme weather events and a rise in average "
                 "world temperatures.",
                 OPT_NEITHER],
        truth_flag="official_definition_partial_match",
        include_in_main=False,
        definition_match="partial",
        response_format=("two options read out and rotated; asked only if Q26 = Yes; 'Neither/Something else' "
                         "(codebook value 3, not printed in the questionnaire), DK and Refused are volunteered codes"),
        truth_source=("UNICEF-Gallup 21-country survey questionnaire (2021), Q27 routing and the definition read "
                      "to respondents after Q27; UNFCCC (1992), Article 1(2), "
                      "https://unfccc.int/resource/docs/convkp/conveng.pdf"),
        truth_note=("Reference year 2021. The questionnaire continues to the climate block only 'If code 2 in Q27' "
                    "and then reads: 'when I say \"climate change,\" I mean the idea that human activities have "
                    "resulted in rising average world temperatures and more extreme weather events such as droughts, "
                    "wildfires, and floods.' Option 2 is therefore the survey's definition; option 1 describes "
                    "seasons. definition_match: partial (the 2021 option does not name the human cause, which the "
                    "UNFCCC definition and the 2022 option do). Forced choice between two read-out options. "
                    "I did not find a UNICEF text that calls the 2021 option 'correct' in those words."),
        notes=("Sample = two age cohorts (15-24 and 40+), not the adult population; people aged 25-39 are not in "
               "it. Telephone only. include_in_main is false for these reasons and the partial definition match; "
               "decision for the author."),
    ),
}

HEADER = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options",
          "pct_per_option", "pct_dk", "pct_correct", "public_majority_option", "truth_option", "truth_source",
          "truth_note", "fieldwork_start", "fieldwork_end", "n_country", "source_file", "source_page_or_sheet",
          "unit_type", "unit_id", "unit_name", "truth_flag", "sample_note",
          "pct_heard_of_climate_change", "n_all_respondents", "pct_per_option_all_respondents",
          "pct_correct_all_respondents", "pct_correct_age_15_24", "n_age_15_24"]

# Figures UNICEF printed (the only per-country and median figures found), used as a mapping check.
PUBLISHED = [
    # (label, kind, key, printed value, where)
    ("Pakistan, 15-24, heard: correct", "youth_correct", "PAK", 19, "press release 7 Dec 2023"),
    ("Sierra Leone, 15-24, heard: correct", "youth_correct", "SLE", 26, "press release 7 Dec 2023"),
    ("Bangladesh, 15-24, heard: correct", "youth_correct", "BGD", 37, "press release 7 Dec 2023"),
    ("median of 55 countries, all ages: heard of climate change", "median_heard", "", 80, "report 2023 p. 2 and p. 10"),
    ("median of 55 countries, heard: seasonal option", "median_wrong", "", 48, "report 2023 p. 2 and p. 10"),
    ("median of 55 countries, heard: correct option", "median_correct", "", 45, "report 2023 p. 2 and p. 10"),
    ("median of 55 countries, 15-24: heard of climate change", "median_youth_heard", "", 85, "press release 7 Dec 2023"),
    ("median of 55 countries, 15-24, heard: correct option", "median_youth_correct", "", 50, "report 2023 p. 3 and Figure 1"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def r1(x):
    return round(x + 1e-9, 1)


def fmt(x):
    return "" if x is None else ("%.1f" % x)


def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def aggregate(wave):
    """Return {country_name: dict of weighted sums and unweighted counts}."""
    cfg = FILES[wave]
    path = os.path.join(RAW, cfg["file"])
    digest = sha256(path)
    assert digest == cfg["sha256"], "sha256 mismatch for %s: %s" % (cfg["file"], digest)
    agg = {}
    n_rows = 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n_rows += 1
            c = r[cfg["country"]]
            a = agg.setdefault(c, dict(n=0, w=0.0, heard_n=Counter(), heard_w=Counter(),
                                       def_heard_n=Counter(), def_heard_w=Counter(),
                                       def_all_n=Counter(), def_all_w=Counter(),
                                       y_n=0, y_w=0.0, y_heard_n=0, y_heard_w=0.0,
                                       y_def_n=Counter(), y_def_w=Counter(), wp5=set()))
            w = float(r[cfg["weight"]])
            assert w > 0, (wave, c, w)
            heard = r[cfg["heard"]].strip()
            d = r[cfg["definition"]].strip()
            assert heard in ("1", "2", "8", "9"), (wave, c, heard)
            assert d in ("1", "2", "3", "8", "9", ""), (wave, c, d)
            if wave == "unicef_cc_2021":
                young = r["WP22140"].strip() == "1"            # age quota: 1 = 15-24, 2 = 40 or older
                assert r["WP22140"].strip() in ("1", "2")
                assert (d == "") == (heard != "1"), "2021 skip pattern broken"
            else:
                age = int(r["WP1220"])                          # age in years (100 = 100+ / refused code)
                young = 15 <= age <= 24
                assert d != "", "2022-23: blank definition answer"
            a["wp5"].add(r["WP5"])
            a["n"] += 1
            a["w"] += w
            a["heard_n"][heard] += 1
            a["heard_w"][heard] += w
            if d:
                a["def_all_n"][d] += 1
                a["def_all_w"][d] += w
            if heard == "1":
                a["def_heard_n"][d] += 1
                a["def_heard_w"][d] += w
            if young:
                a["y_n"] += 1
                a["y_w"] += w
                if heard == "1":
                    a["y_heard_n"] += 1
                    a["y_heard_w"] += w
                    a["y_def_n"][d] += 1
                    a["y_def_w"][d] += w
    assert n_rows == cfg["n_rows"], (wave, n_rows)
    assert len(agg) == cfg["n_countries"], (wave, len(agg))
    for c, a in agg.items():
        assert c in ISO3, c
        assert len(a["wp5"]) == 1, (c, a["wp5"])
        assert abs(a["w"] / a["n"] - 1.0) < 1e-6, "weights are not normalised to n in %s" % c
    return agg


def shares(wsum):
    tot = sum(wsum.values())
    return {k: 100.0 * wsum.get(k, 0.0) / tot for k in ("1", "2", "3", "8", "9")}


def build():
    rows, long_rows, per_wave = [], [], {}
    for wave in ("unicef_cc_2022_23", "unicef_cc_2021"):
        cfg, item = FILES[wave], ITEMS[wave]
        agg = aggregate(wave)
        per_wave[wave] = agg
        opts = item["options"]
        for cname in sorted(agg, key=lambda c: ISO3[c]):
            a = agg[cname]
            iso = ISO3[cname]
            sh = shares(a["def_heard_w"])
            n_heard = sum(a["def_heard_n"].values())
            assert n_heard == a["heard_n"]["1"] and n_heard >= 100, (cname, n_heard)
            per_opt = {opts[0]: r1(sh["1"]), opts[1]: r1(sh["2"]), opts[2]: r1(sh["3"])}
            pct_dk = r1(sh["8"] + sh["9"])
            pct_correct = per_opt[opts[1]]
            top = max(per_opt, key=lambda k: per_opt[k])
            majority = top if per_opt[top] > 50 else "no_majority"
            pct_heard = r1(100.0 * a["heard_w"]["1"] / a["w"])
            y_sh = shares(a["y_def_w"])
            pct_y = r1(y_sh["2"])
            if wave == "unicef_cc_2022_23":
                fs, fe = FIELDWORK_2022_23
                sh_all = shares(a["def_all_w"])
                per_opt_all = {opts[0]: r1(sh_all["1"]), opts[1]: r1(sh_all["2"]), opts[2]: r1(sh_all["3"]),
                               "(DK/Refused)": r1(sh_all["8"] + sh_all["9"])}
                pct_correct_all = per_opt_all[opts[1]]
                sample_note = (
                    "Gallup World Poll 2022 module, probability sample, nationally representative of the "
                    "population aged 15+ (mode by country, face-to-face or telephone, not recorded per country "
                    "here); shares weighted with Gallup's `wgt` (normalised to n). Base of pct_per_option = "
                    "respondents who have heard of climate change (%.1f%% weighted, unweighted n=%d of %d), "
                    "UNICEF's published base; all respondents were asked, see pct_per_option_all_respondents. "
                    "Fieldwork dates = the published range for the 55 countries, per-country dates not published."
                    % (pct_heard, n_heard, a["n"]))
                page = "columns WP22828 (definition), WP22125 (heard), wgt, WP1220 (age), countrynew"
            else:
                fs, fe = FIELDWORK_2021[iso]
                per_opt_all, pct_correct_all = None, None
                o_w = {k: a["def_heard_w"][k] - a["y_def_w"][k] for k in ("1", "2", "3", "8", "9")}
                pct_old = r1(shares(o_w)["2"])
                sample_note = (
                    "NOT a full adult sample: telephone survey of two age cohorts, 15-24 and 40+ (about half "
                    "the interviews each; ages 25-39 not sampled); shares weighted with Gallup's `WT`, which "
                    "projects each cohort to its population and is normalised to n, so the row estimates the "
                    "population aged 15-24 or 40+ with a phone. Asked only of respondents who have heard of "
                    "climate change (%.1f%% weighted, unweighted n=%d of %d). By cohort, correct option among "
                    "those who heard: 15-24 %.1f%% (n=%d), 40+ %.1f%% (n=%d)."
                    % (pct_heard, n_heard, a["n"], pct_y, a["y_heard_n"], pct_old, n_heard - a["y_heard_n"]))
                page = "columns WP22126 (definition), WP22125 (heard), WT, WP22140 (age cohort), COUNTRYNEW"
            rows.append({
                "source_id": SOURCE_ID, "wave": wave, "country_iso3": iso, "country_name": cname,
                "item_id": item["item_id"], "question_wording": item["stem"],
                "options": json.dumps(opts, ensure_ascii=False),
                "pct_per_option": json.dumps(per_opt, ensure_ascii=False),
                "pct_dk": fmt(pct_dk), "pct_correct": fmt(pct_correct),
                "public_majority_option": majority, "truth_option": opts[1],
                "truth_source": item["truth_source"], "truth_note": item["truth_note"],
                "fieldwork_start": fs, "fieldwork_end": fe, "n_country": n_heard,
                "source_file": cfg["file"], "source_page_or_sheet": page,
                "unit_type": "country", "unit_id": iso, "unit_name": cname,
                "truth_flag": item["truth_flag"], "sample_note": sample_note,
                "pct_heard_of_climate_change": fmt(pct_heard), "n_all_respondents": a["n"],
                "pct_per_option_all_respondents": "" if per_opt_all is None else json.dumps(per_opt_all, ensure_ascii=False),
                "pct_correct_all_respondents": fmt(pct_correct_all),
                "pct_correct_age_15_24": fmt(pct_y), "n_age_15_24": a["y_heard_n"],
            })
            for base, wsum, ncnt in (("heard_of_climate_change", a["def_heard_w"], a["def_heard_n"]),
                                     ("all_respondents", a["def_all_w"], a["def_all_n"]),
                                     ("age_15_24_heard", a["y_def_w"], a["y_def_n"])):
                if wave == "unicef_cc_2021" and base == "all_respondents":
                    continue  # identical to the heard base: the item was not asked of the others
                s = shares(wsum)
                for code, label in (("1", opts[0]), ("2", opts[1]), ("3", opts[2]), ("8", "(DK)"), ("9", "(Refused)")):
                    long_rows.append([wave, iso, cname, item["item_id"], base, code, label,
                                      ncnt.get(code, 0), sum(ncnt.values()), "%.4f" % s[code]])
            for code, label in (("1", "Yes"), ("2", "No"), ("8", "(DK)"), ("9", "(Refused)")):
                long_rows.append([wave, iso, cname, "heard_of_climate_change (WP22125)", "all_respondents", code,
                                  label, a["heard_n"].get(code, 0), a["n"],
                                  "%.4f" % (100.0 * a["heard_w"].get(code, 0.0) / a["w"])])
    return rows, long_rows, per_wave


def published_check(per_wave):
    agg = per_wave["unicef_cc_2022_23"]
    by_iso = {ISO3[c]: a for c, a in agg.items()}
    vals = {
        "median_heard": median([100.0 * a["heard_w"]["1"] / a["w"] for a in agg.values()]),
        "median_wrong": median([shares(a["def_heard_w"])["1"] for a in agg.values()]),
        "median_correct": median([shares(a["def_heard_w"])["2"] for a in agg.values()]),
        "median_youth_heard": median([100.0 * a["y_heard_w"] / a["y_w"] for a in agg.values()]),
        "median_youth_correct": median([shares(a["y_def_w"])["2"] for a in agg.values()]),
    }
    out = []
    for label, kind, key, printed, where in PUBLISHED:
        v = shares(by_iso[key]["y_def_w"])["2"] if kind == "youth_correct" else vals[kind]
        note = ""
        if kind == "youth_correct" and key == "SLE":
            a = by_iso[key]
            # same cohort, but without the 'heard of climate change' filter (computed from the long counts)
            note = ("does not reproduce on the heard base; the printed 26 equals the share of ALL 15-24 "
                    "respondents choosing option 2 (25.8, see README), so the press release figure seems to use "
                    "another base for this country")
        if kind == "median_heard":
            alt = median([100.0 * a["heard_w"]["1"] / (a["heard_w"]["1"] + a["heard_w"]["2"]) for a in agg.values()])
            note = "with DK/Refused dropped from the base the median is %.2f, which rounds to the printed 80" % alt
        out.append([label, where, printed, "%.2f" % v, "yes" if abs(v - printed) <= 0.5 else "NO",
                    "%.2f" % (v - printed), note])
    return out


def yq(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_items(rows):
    L = ["# Item dictionary for unicef_changing_childhood_2022_2023 (generated by build.py; edit the ITEMS table there).",
         "# One knowledge item per wave: the climate-change definition question. The two waves are separate items",
         "# because the option wording differs. Categorical track: H = weighted share per option among respondents",
         "# who have heard of climate change (UNICEF's published base), T = option 2.",
         "items:"]
    for wave in ("unicef_cc_2022_23", "unicef_cc_2021"):
        it = ITEMS[wave]
        isos = sorted(r["country_iso3"] for r in rows if r["wave"] == wave)
        L += ["  - item_id: " + it["item_id"],
              "    variable: " + yq(it["variable"]),
              "    wording: " + yq(it["stem"]),
              "    response_format: " + yq(it["response_format"]),
              "    item_type: categorical", "    scale: categorical", "    transform: none",
              "    truth_type: official_definition",
              "    options: " + json.dumps(it["options"], ensure_ascii=False),
              "    truth_option: " + yq(it["options"][1]),
              "    truth_flag: " + it["truth_flag"],
              "    definition_match: " + it["definition_match"],
              "    include_in_main: " + ("true" if it["include_in_main"] else "false"),
              "    truth_source: " + yq(it["truth_source"]),
              "    truth_note: " + yq(it["truth_note"]),
              "    base: " + yq("respondents who answered Yes to 'Have you ever heard of climate change?' (WP22125)"),
              "    waves: " + json.dumps([wave]),
              "    countries: " + json.dumps(isos),
              "    notes: " + yq(it["notes"])]
    with open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")


def check_fieldwork_table():
    """The hand transcription file must agree with FIELDWORK_2021."""
    path = os.path.join(HERE, "transcription", "fieldwork_2021_technical_report.csv")
    seen = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            seen[r["country_iso3"]] = (r["fieldwork_start"], r["fieldwork_end"])
    assert seen == FIELDWORK_2021, "fieldwork transcription differs from FIELDWORK_2021"
    return len(seen)


def main():
    rows, long_rows, per_wave = build()
    n_fw = check_fieldwork_table()

    # ---- assertions on the output ----
    assert len(rows) == 76
    keys = [(r["wave"], r["country_iso3"], r["item_id"]) for r in rows]
    assert len(set(keys)) == len(keys), "duplicate rows"
    assert Counter(r["wave"] for r in rows) == {"unicef_cc_2022_23": 55, "unicef_cc_2021": 21}
    iso_all = set(ISO3.values())
    assert len(iso_all) == 55
    sums = []
    for r in rows:
        assert r["country_iso3"] in iso_all and len(r["country_iso3"]) == 3 and r["country_iso3"].isupper()
        po = json.loads(r["pct_per_option"])
        assert list(po) == json.loads(r["options"])
        for v in list(po.values()) + [float(r["pct_dk"]), float(r["pct_correct"]), float(r["pct_heard_of_climate_change"]),
                                      float(r["pct_correct_age_15_24"])]:
            assert 0.0 <= v <= 100.0
        s = sum(po.values()) + float(r["pct_dk"])
        sums.append(s)
        assert abs(s - 100.0) <= 0.25, (r["country_iso3"], s)
        assert float(r["pct_correct"]) == po[r["truth_option"]]
        assert r["fieldwork_start"] >= "2020-01-01" and r["fieldwork_start"] <= r["fieldwork_end"]
        assert 100 <= int(r["n_country"]) <= int(r["n_all_respondents"])
        if r["pct_per_option_all_respondents"]:
            pa = json.loads(r["pct_per_option_all_respondents"])
            assert abs(sum(pa.values()) - 100.0) <= 0.25
            assert float(r["pct_correct_all_respondents"]) == pa[r["truth_option"]]
    assert {r["country_iso3"] for r in rows if r["wave"] == "unicef_cc_2021"} <= \
           {r["country_iso3"] for r in rows if r["wave"] == "unicef_cc_2022_23"}

    pub = published_check(per_wave)
    # Two printed figures do not reproduce on the stated base (documented in README and unverified.csv);
    # any other mismatch stops the build.
    assert [p[0] for p in pub if p[4] != "yes"] == [
        "Sierra Leone, 15-24, heard: correct",
        "median of 55 countries, all ages: heard of climate change"], pub

    # ---- write ----
    with open(os.path.join(HERE, "pairs_categorical.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(HERE, "transcription", "aggregates_long.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["wave", "country_iso3", "country_name", "item", "base", "code", "label", "n_unweighted",
                    "n_base_unweighted", "pct_weighted"])
        w.writerows(long_rows)
    with open(os.path.join(HERE, "transcription", "published_figure_check.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["figure", "printed_in", "printed_value", "recomputed_weighted", "agrees_within_0.5", "difference", "note"])
        w.writerows(pub)
    write_items(rows)

    # ---- validation printout ----
    def rng(wave, col):
        v = [float(r[col]) for r in rows if r["wave"] == wave and r[col] != ""]
        lo = min(range(len(v)), key=lambda i: v[i])
        hi = max(range(len(v)), key=lambda i: v[i])
        isos = [r["country_iso3"] for r in rows if r["wave"] == wave and r[col] != ""]
        return "%.1f (%s) to %.1f (%s)" % (v[lo], isos[lo], v[hi], isos[hi])

    print("VALIDATION (build.py, %s)" % SOURCE_ID)
    print("1. raw files: sha256 of both CSVs match; rows read 58146 (2022-23, 55 countries) and 22043 (2021, 21 countries); weights normalised to n in every country")
    print("2. pairs_categorical.csv: %d rows = 55 (unicef_cc_2022_23) + 21 (unicef_cc_2021); duplicates 0; ISO3 codes valid; all 21 countries of 2021 are in 2022-23" % len(rows))
    print("   three options + DK/Refused sum to 100 within 0.25: all rows (range %.1f-%.1f)" % (min(sums), max(sums)))
    for wave in ("unicef_cc_2022_23", "unicef_cc_2021"):
        wr = [r for r in rows if r["wave"] == wave]
        print("3. %s: pct_correct (base: heard) %s; pct_heard %s; n_country (heard, unweighted) %d-%d"
              % (wave, rng(wave, "pct_correct"), rng(wave, "pct_heard_of_climate_change"),
                 min(int(r["n_country"]) for r in wr), max(int(r["n_country"]) for r in wr)))
        print("   majority option: %s" % dict(sorted(Counter(
            ("correct" if r["public_majority_option"] == r["truth_option"] else
             "no_majority" if r["public_majority_option"] == "no_majority" else "seasonal (wrong)") for r in wr).items())))
        print("   n 15-24 who heard (unweighted): %d-%d" % (min(int(r["n_age_15_24"]) for r in wr), max(int(r["n_age_15_24"]) for r in wr)))
    print("   unicef_cc_2022_23 pct_correct_all_respondents: %s" % rng("unicef_cc_2022_23", "pct_correct_all_respondents"))
    print("4. published figures reproduced within 0.5 points: %d of %d" % (sum(p[4] == "yes" for p in pub), len(pub)))
    for p in pub:
        print("   %s: printed %s, recomputed %s, %s (%s)" % (p[0], p[2], p[3], "agrees" if p[4] == "yes" else "DOES NOT AGREE", p[1]))
    print("5. 2021 fieldwork dates: %d countries, transcription file agrees with build.py" % n_fw)


if __name__ == "__main__":
    sys.exit(main())
