#!/usr/bin/env python3
"""Build data/v3/eib_climate_2023_knowledge from the EIB Climate Survey, 6th edition (2023-2024) knowledge test.

Step 2 of 2 (step 1 = convert_xlsx.py, which reads the workbook with openpyxl and writes
transcription/xlsx_cells_openpyxl.csv; verify_xml.py re-reads every one of those cells from the raw XML).

Run from the repo root (stdlib only):
    /usr/bin/python3 -I data/v3/eib_climate_2023_knowledge/build.py

Reads : transcription/xlsx_cells_openpyxl.csv, transcription/eib_results_page_us_figures.csv,
        data/raw/v3/eib_climate_2023_knowledge/ (sha256 of the workbook only)
Writes: pairs_categorical.csv, items.yaml, unverified.csv, transcription/region_columns.csv
Deterministic: no dates, no random numbers, fixed ordering.
"""
import csv
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "v3", "eib_climate_2023_knowledge")
XLSX_NAME = "eib_climate_survey_6_dataset_all_countries.xlsx"
XLSX_SHA256 = "006407856d704d2e1f56ef3bc7cdc9ba842f3fececafa082858d883f527a8c22"
CELLS = os.path.join(HERE, "transcription", "xlsx_cells_openpyxl.csv")
WEB = os.path.join(HERE, "transcription", "eib_results_page_us_figures.csv")

SOURCE_ID = "eib_climate_2023_knowledge"
WAVE = "eib_climate_survey_6_2023"
FIELDWORK = ("2023-08-07", "2023-09-04")  # methodology PDF p1: "from August 7th to September 4th, 2023"
MIN_BASE_BUILD = 30   # region columns with an unweighted base below this are not built (listed in unverified.csv)
SMALL_BASE = 50       # built region rows below this are flagged base_lt_50; below 100 base_50_99

# sheet name -> (ISO3, country name, sample size printed in the methodology PDF pp1-2)
COUNTRIES = OrderedDict([
    ("Austria", ("AUT", "Austria", 1000)), ("Belgium", ("BEL", "Belgium", 1003)),
    ("Bulgaria", ("BGR", "Bulgaria", 1009)), ("Croatia", ("HRV", "Croatia", 1000)),
    ("Cyprus", ("CYP", "Cyprus", 444)), ("Czech Republic", ("CZE", "Czech Republic", 1000)),
    ("Denmark", ("DNK", "Denmark", 1000)), ("Estonia", ("EST", "Estonia", 502)),
    ("Finland", ("FIN", "Finland", 1000)), ("France", ("FRA", "France", 1000)),
    ("Germany", ("DEU", "Germany", 1000)), ("Greece", ("GRC", "Greece", 1009)),
    ("Hungary", ("HUN", "Hungary", 1000)), ("Ireland", ("IRL", "Ireland", 1011)),
    ("Italy", ("ITA", "Italy", 1009)), ("Latvia", ("LVA", "Latvia", 500)),
    ("Lithuania", ("LTU", "Lithuania", 500)), ("Luxembourg", ("LUX", "Luxembourg", 513)),
    ("Malta", ("MLT", "Malta", 210)), ("Netherlands", ("NLD", "Netherlands", 1004)),
    ("Poland", ("POL", "Poland", 1009)), ("Portugal", ("PRT", "Portugal", 1000)),
    ("Romania", ("ROU", "Romania", 1001)), ("Slovakia", ("SVK", "Slovakia", 500)),
    ("Slovenia", ("SVN", "Slovenia", 500)), ("Spain", ("ESP", "Spain", 1005)),
    ("Sweden", ("SWE", "Sweden", 1000)), ("Canada", ("CAN", "Canada", 1000)),
    ("China", ("CHN", "China", 1000)), ("India", ("IND", "India", 1007)),
    ("Japan", ("JPN", "Japan", 1000)), ("South Korea", ("KOR", "South Korea", 1000)),
    ("UAE", ("ARE", "United Arab Emirates", 509)), ("UK", ("GBR", "United Kingdom", 1000)),
    ("USA", ("USA", "United States", 1000)),
])
UE27_LABEL_TO_SHEET = {"The Netherlands": "Netherlands"}

# SD4 columns that are sums of other SD4 columns of the same sheet (hand-coded from the labels; build.py
# asserts that the remaining 'leaf' columns add up to the national unweighted base).
AGGREGATES = {
    "Austria": ["Ostösterreich", "Südösterreich", "Westösterreich"],
    "Belgium": ["Vlaams Gewest", "Région Wallonne"],
    "Bulgaria": ["Severna I Yugoiztochna Bulgaria", "Yugozapadna I Yuzhna Tsentralna Bulgaria"],
    "Germany": ["Former West Germany", "Former East Germany"],
    "Hungary": ["Dunántúl", "Alföld És Észak"],
    "Ireland": ["Border, Midland And Western", "Southern And Eastern"],
    "Italy": ["Nord-Ovest", "Sud", "Isole", "Nord-Est", "Centro (It)"],
    "Poland": ["Region Centralny", "Region Poludniowy", "Region Wschodni", "Region Pólnocno-Zachodni",
               "Region Poludniowo-Zachodni", "Region Pólnocny"],
    "Spain": ["Noroeste", "Noreste", "Centro (Es)", "Este (Es)", "Sur"],
    "Sweden": ["Östra Sverige", "Södra Sverige", "Norra Sverige"],
}
# SD4 columns that classify respondents by type of place, not by a geographic region
CLASSIFICATIONS = {
    "China": ["Tier1", "Tier2", "Tier3"],
    "South Korea": ["Special city", "Metropolitain city", "Province"],
}

SRC_UN_WHAT = ("United Nations, Climate Action, 'What Is Climate Change?', "
               "https://www.un.org/en/climatechange/what-is-climate-change (opened 2026-12-18)")
SRC_UN_EFFECTS = ("United Nations, Climate Action, 'Causes and Effects of Climate Change', "
                  "https://www.un.org/en/climatechange/science/causes-effects-climate-change (opened 2026-12-18)")
SRC_UNDP = ("UNDP Climate Promise, 'The Climate Dictionary: An everyday guide to climate change', "
            "https://climatepromise.undp.org/news-and-stories/climate-dictionary-everyday-guide-climate-change "
            "(opened 2026-12-18)")
SRC_ACTNOW = ("United Nations, ActNow, 'Actions for a Healthy Planet', https://www.un.org/en/actnow/ten-actions "
              "(opened 2026-12-18)")
SRC_WHO = ("WHO fact sheet 'Climate change' (climate change and health), "
           "https://www.who.int/news-room/fact-sheets/detail/climate-change-and-health (opened 2026-12-18)")
SRC_OWID = ("Our World in Data, 'Total greenhouse gas emissions' (Jones et al. 2025, with major processing by "
            "OWID), https://ourworldindata.org/grapher/total-ghg-emissions, values for 2022 and 2023 "
            "(downloaded 2026-12-18)")
KEY = "EIB answer key (questionnaire PDF, '(= correct answer)'; repeated in the workbook row labels)"

Q10_STEM = "Which of the following actions can help mitigate climate change"
SEL = ["Selected", "Not selected"]


def single(item_id, q, wording, options, key, flag, main, source, note, xlsx_labels=None, ref_year=""):
    return dict(item_id=item_id, question=q, kind="single", wording=wording, options=options, truth_option=key,
                truth_flag=flag, include_in_main=main, truth_source=source, truth_note=note,
                xlsx_labels=xlsx_labels or options, truth_reference_year=ref_year,
                response_format="single choice, options in random order, no don't-know option, forced answer")


def multi(item_id, option, correct, flag, main, source, note):
    return dict(item_id=item_id, question="Q10", kind="q10_option",
                wording=f'{Q10_STEM} — "{option}"', statement=option, options=SEL,
                truth_option="Selected" if correct else "Not selected", truth_flag=flag, include_in_main=main,
                truth_source=source, truth_note=note, xlsx_labels=[option], truth_reference_year="",
                response_format="one option of a multiple-choice question (up to 10 of 10 actions, or 'None of "
                                "these actions'; random order); H = share who selected this option")


ITEMS = [
    single("eib_q2_definition", "Q2", "What is climate change?",
           ["A long-term shift in global climate patterns",
            "A rapid change in the weather over a short period of time, especially in the summer",
            "Climate change is a hoax"],
           "A long-term shift in global climate patterns", "documented", True, KEY + "; " + SRC_UN_WHAT,
           "UN page: 'Climate change refers to long-term shifts in temperatures and weather patterns.' "
           "Definition item; the two other options are a weather confusion and a denial statement."),
    single("eib_q3_main_cause", "Q3", "What is the main cause of climate change?",
           ["Human activity such as deforestation, agriculture, industry and transport",
            "Extreme natural phenomena, such as volcanic eruptions and heat waves",
            "The ozone hole"],
           "Human activity such as deforestation, agriculture, industry and transport", "documented", True,
           KEY + "; " + SRC_UN_WHAT + "; IPCC AR6 Synthesis Report SPM A.1 (named, ipcc.ch returned HTTP 403 to "
           "the fetch, not opened)",
           "UN page: 'since the 1800s, human activities have been the main driver of climate change, primarily "
           "due to the burning of fossil fuels like coal, oil and gas.'"),
    single("eib_q4_top3_emitters", "Q4", "Which countries are the three biggest annual emitters of greenhouse gases?",
           ["China, the United States and India", "Russia, Saudi Arabia and Qatar",
            "The United States, Japan and Germany"],
           "China, the United States and India", "documented", True, KEY + "; " + SRC_OWID,
           "OWID series (tonnes CO2-equivalent, 100-year GWP), countries only: 2022 China 13.45 Gt, United "
           "States 6.20 Gt, India 3.87 Gt, then Brazil 2.88 and Russia 2.60; 2023 the same order (13.93, 6.08, "
           "4.12). Countries, not blocs: the EU27 taken as one unit is not an option in the question.",
           ref_year="2022"),
    single("eib_q5_sea_level", "Q5", "Because of climate change…",
           ["The sea level is rising", "The sea level is decreasing",
            "The sea level is stable, climate change mainly has an impact on lands."],
           "The sea level is rising", "documented", True, KEY + "; " + SRC_UN_EFFECTS,
           "UN page: 'As the ocean warms, its volume increases since water expands as it gets warmer. Melting "
           "ice sheets also cause sea levels to rise, threatening coastal and island communities.'"),
    single("eib_q6_world_hunger", "Q6", "Climate change…",
           ["Is reducing world hunger by boosting crops yields thanks to warmer temperatures throughout the year.",
            "Is worsening world hunger by affecting yield of crops due to extreme weather.",
            "Has no influence on world hunger."],
           "Is worsening world hunger by affecting yield of crops due to extreme weather.", "documented", True,
           KEY + "; " + SRC_UN_EFFECTS,
           "UN page: 'Changes in the climate and increases in extreme weather events are among the reasons "
           "behind a global rise in hunger and poor nutrition.'"),
    single("eib_q7_migration", "Q7", "Climate change…",
           ["Triggers an increase in migrations worldwide", "Triggers an increase in the world population",
            "Has no specific influence on the world population or migrations"],
           "Triggers an increase in migrations worldwide", "documented_approximate", True,
           KEY + "; " + SRC_UN_WHAT + "; " + SRC_UN_EFFECTS,
           "FLAG FOR A DECISION. The UN pages document displacement, not migration in general: 'In the future, "
           "the number of people displaced by weather-related events is expected to rise'; 'In 2024, 45.8 million "
           "people were displaced due to weather-related disasters.' The keyed option is the only one of the "
           "three with support, but 'an increase in migrations worldwide' is a looser claim than weather-related "
           "displacement. The EIB results page reads the item as 'climate change fuels global migration due to "
           "forced displacement'."),
    single("eib_q8_health", "Q8", "Climate change…",
           ["Has a negative impact on human health (for example, it can lead to an increase in air pollutants "
            "such as ground-level ozone and particulate matter)",
            "Has a positive impact on human health (for example, it reduces extreme cold weather and increases "
            "access to vitamin D from sunlight)",
            "Has no specific influence on human health."],
           "Has a negative impact on human health (for example, it can lead to an increase in air pollutants "
           "such as ground-level ozone and particulate matter)", "documented", True,
           KEY + "; " + SRC_WHO + "; " + SRC_UN_EFFECTS,
           "WHO: 'Climate change presents a fundamental threat to human health'; expects 'approximately 250 000 "
           "additional deaths per year' between 2030 and 2050. UN page: 'Climate impacts are already harming "
           "health, through air pollution, disease, extreme weather events'. The workbook prints the third "
           "option without the final full stop.",
           xlsx_labels=[
               "Has a negative impact on human health (for example, it can lead to an increase in air pollutants "
               "such as ground-level ozone and particulate matter)",
               "Has a positive impact on human health (for example, it reduces extreme cold weather and increases "
               "access to vitamin D from sunlight)",
               "Has no specific influence on human health"]),
    single("eib_q9_mitigation_measure", "Q9", "Which of the following measures would help mitigate climate change",
           ["Reduce our consumption of dairy products", "Substitute all plastic bags with paper bags",
            "Make carbon offsetting of all flights mandatory"],
           "Reduce our consumption of dairy products", "key_debatable", False, KEY,
           "KEY DEBATABLE, not for the main analysis. The keyed option is supported (UN ActNow: eating 'less "
           "meat and dairy, can significantly lower your environmental impact'), but the question asks which "
           "measure 'would help', and mandatory offsetting of flights can also be argued to help; the key is a "
           "judgement about offset quality, not a fact with one answer. The questionnaire prints a footnote on "
           "this option ('Carbon offsetting* of all flights'; the asterisk explains offsetting: 'a way for "
           "people to make up for the carbon emissions caused by air travel ... the person can pay a fee to "
           "support projects such as planting trees')."),
    multi("eib_q10_recycle_single_use",
          "Using products that can be recycled and limit consumption of single-use items", True,
          "documented", True, KEY + "; " + SRC_ACTNOW,
          "UN ActNow, 'Reduce, reuse, repair and recycle': 'Electronics, clothes, plastics and other items we "
          "buy cause carbon emissions at each point in production'."),
    multi("eib_q10_fewer_online_videos", "Watching fewer videos online", True, "key_debatable", False, KEY,
          "KEY DEBATABLE, not for the main analysis: keyed correct by EIB; the effect is real but small and no "
          "external source was opened for it."),
    multi("eib_q10_less_dairy", "Reducing consumption of dairy products", True, "documented", True,
          KEY + "; " + SRC_ACTNOW,
          "UN ActNow, 'Eat more vegetables': 'Eating more vegetables, fruits, whole grains, legumes, nuts, and "
          "seeds, and less meat and dairy, can significantly lower your environmental impact.' The lane reports "
          "list dairy among the debatable keys; as a yes/no 'can help mitigate' statement it has a named source, "
          "so it is kept in main here. Decision for the author."),
    multi("eib_q10_public_transport", "Using public transportation instead of a car", True, "documented", True,
          KEY + "; " + SRC_ACTNOW,
          "UN ActNow, 'Walk, bike or take public transport': 'Living car-free can reduce your carbon footprint by "
          "up to 2 tons of CO2e per year compared to a lifestyle using a car.'"),
    multi("eib_q10_clean_local_areas", "Helping clean local areas", False, "key_debatable", False, KEY,
          "KEY DEBATABLE, not for the main analysis: keyed wrong by EIB (an environmental action without a "
          "mitigation effect). A negative of this kind has no positive source, and the UN ActNow list of "
          "actions 'to reduce your impact on the environment' includes 'Clean up your environment' "
          "(local clean-ups), without a CO2 figure."),
    multi("eib_q10_fair_trade", "Supporting ethical and fair-trade businesses", False, "key_only", False, KEY,
          "Keyed wrong by EIB. Truth rests on the EIB key only (a negative: no source says this cannot help)."),
    multi("eib_q10_noise_pollution", "Reducing noise pollution", False, "key_only", False, KEY,
          "Keyed wrong by EIB. Truth rests on the EIB key only (a negative: no source says this cannot help)."),
    multi("eib_q10_speed_limit", "Reducing the speed limit on roads", True, "key_debatable", False, KEY,
          "KEY DEBATABLE, not for the main analysis: keyed correct by EIB; lower speeds cut fuel use per km, "
          "but no external source was opened in this build and the lane reports list it as debatable."),
    multi("eib_q10_insulate_buildings", "Better insulating buildings and homes", True, "documented", True,
          KEY + "; " + SRC_ACTNOW,
          "UN ActNow, 'Save energy at home': 'Improving your home's energy efficiency, through better insulation "
          "for instance, ... can reduce your carbon footprint by up to 900 kilograms of CO2e per year.'"),
    multi("eib_q10_fewer_new_clothes", "Buying new clothes less frequently", True, "documented", True,
          KEY + "; " + SRC_ACTNOW,
          "UN ActNow: 'Buying fewer new clothes – and other consumer goods – can also reduce your carbon "
          "footprint. Every kilogram of textiles produced generates about 17 kilograms of CO2e.'"),
    single("eib_q11_carbon_footprint", "Q11", "“Individual carbon footprint” means…",
           ["The total amount of greenhouse gas emissions emitted by a person in a year",
            "The total amount of carbon emissions a person is allowed to emit per year under international "
            "climate agreements",
            "The total amount of non-recyclable waste generated by an individual."],
           "The total amount of greenhouse gas emissions emitted by a person in a year", "documented", True,
           KEY + "; " + SRC_UNDP,
           "UNDP: 'A carbon footprint is a measure of the greenhouse gas emissions released into the atmosphere "
           "by a particular person, organization, product, or activity.' 'In a year' is the usual accounting "
           "period, not part of the definition."),
    single("eib_q12_adaptation", "Q12", "\"Climate change adaptation\" means…",
           ["Getting rid of everything that causes climate change, especially greenhouse gases emissions.",
            "Making changes to our ways of living and organizing societies to deal with the current and future "
            "impacts of climate change."],
           "Making changes to our ways of living and organizing societies to deal with the current and future "
           "impacts of climate change.", "documented", True, KEY + "; " + SRC_UNDP,
           "UNDP: 'Climate change adaptation refers to actions that help reduce vulnerability to the current or "
           "expected impacts of climate change'. Two options only, so chance is 50 percent."),
    single("eib_q13_climate_vs_biodiversity", "Q13",
           "Addressing climate change is more important and more urgent than addressing biodiversity loss.",
           ["True", "False"], "False", "key_debatable", False, KEY,
           "KEY DEBATABLE, not for the main analysis: a statement about priorities, not a fact. EIB keys 'False' "
           "(the two crises are to be addressed together); no source can settle it."),
]
Q10_SUMMARY_ROWS = ["At least a correct answer", "At least a wrong answer", "Only correct answers",
                    "All the correct ansers", "Only wrong answers", "Both correct and wrong answers",
                    "None of these actions", "At least one mention", "Only one mention", "Several mentions",
                    "Average number of mentions"]

HEADER = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options",
          "pct_per_option", "pct_dk", "pct_correct", "public_majority_option", "truth_option", "truth_source",
          "truth_note", "fieldwork_start", "fieldwork_end", "n_country", "source_file", "source_page_or_sheet",
          "unit_type", "unit_id", "unit_name", "truth_flag", "sample_note",
          "region_level", "region_base_flag", "n_parent_country"]

SAMPLE_COUNTRY = ("online quota sample drawn from access panels (BVA X-Sight), population aged 15+ (16+ in "
                  "Luxembourg), not a probability sample; shares weighted by gender, age, occupation and region; "
                  "n_country is the unweighted base; no don't-know option was offered")


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def strip_key(label):
    return label[:-len(" (correct answer)")] if label.endswith(" (correct answer)") else label


def pct(v):
    return round(float(v) * 100, 1)


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    raw_xlsx = os.path.join(RAW, XLSX_NAME)
    if os.path.exists(raw_xlsx):
        with open(raw_xlsx, "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == XLSX_SHA256, "raw workbook hash changed"
    else:
        print("note: raw workbook not present; building from the committed cell table only")

    with open(CELLS, newline="", encoding="utf-8") as f:
        cells = list(csv.DictReader(f))
    assert len(cells) == 18512, len(cells)

    # ---- index: sheet -> question -> column key -> {row_label: value}; column order kept
    data, colinfo = {}, {}
    for c in cells:
        ck = (c["xlsx_col"], c["col_group"], c["col_label"])
        d = data.setdefault(c["sheet"], {}).setdefault(c["question"], OrderedDict()).setdefault(ck, OrderedDict())
        assert c["row_label"] not in d, ("duplicate row label", c)
        d[c["row_label"]] = (c["value"], c["xlsx_row"])
        prev = colinfo.setdefault(c["sheet"], OrderedDict()).setdefault(ck, c["unweighted_base"])
        assert prev == c["unweighted_base"], ("base differs between blocks", c)
    assert set(COUNTRIES) <= set(data) and len(COUNTRIES) == 35

    # ---- the answer key printed in the workbook must equal the questionnaire key coded in ITEMS
    key_checked = 0
    for sheet in COUNTRIES:
        tot = ("D", "", "Total")
        for it in ITEMS:
            rows = data[sheet][it["question"]][tot]
            if it["kind"] == "single":
                labels = [l for l in rows]
                assert sorted(strip_key(l) for l in labels) == sorted(it["xlsx_labels"]), (sheet, it["item_id"], labels)
                marked = [strip_key(l) for l in labels if l.endswith("(correct answer)")]
                want = it["xlsx_labels"][it["options"].index(it["truth_option"])]
                assert marked == [want], (sheet, it["item_id"], marked)
            else:
                lab = it["xlsx_labels"][0]
                has_plain, has_key = lab in rows, lab + " (correct answer)" in rows
                assert has_plain != has_key, (sheet, it["item_id"])
                assert has_key == (it["truth_option"] == "Selected"), (sheet, it["item_id"])
            key_checked += 1
        q10 = data[sheet]["Q10"][tot]
        assert sorted(strip_key(l) for l in q10) == sorted(
            Q10_SUMMARY_ROWS + [i["xlsx_labels"][0] for i in ITEMS if i["kind"] == "q10_option"]), sheet

    # ---- region columns: level, duplicates, base thresholds
    region_rows, units = [], OrderedDict()   # units[sheet] = [(colkey, unit_type, unit_id, name, base, level, flag)]
    for sheet, (iso, cname, n_meth) in COUNTRIES.items():
        tot = ("D", "", "Total")
        nat_base = int(colinfo[sheet][tot])
        assert nat_base == n_meth, (sheet, nat_base, n_meth)
        units[sheet] = [(tot, "country", iso, cname, nat_base, "", "")]
        seen_sig, leaf_sum, n_leaf = {}, 0, 0
        for ck, base in colinfo[sheet].items():
            if ck[1] != "SD4 Region":
                continue
            label, base = ck[2], int(base)
            sig = (base,) + tuple(v for q in sorted(data[sheet]) for v in
                                  (x[0] for x in data[sheet][q][ck].values()))
            if label in AGGREGATES.get(sheet, []):
                level = "aggregate"
            elif label in CLASSIFICATIONS.get(sheet, []):
                level = "classification"
            else:
                level = "leaf"
            if sig in seen_sig and base > 0:
                decision = f"not built: duplicate column of '{seen_sig[sig]}' (same base and identical values)"
                level_out = level
            else:
                seen_sig[sig] = label
                level_out = level
                if level == "leaf":
                    leaf_sum += base
                    n_leaf += 1
                if base < MIN_BASE_BUILD:
                    decision = f"not built: unweighted base {base} < {MIN_BASE_BUILD}"
                else:
                    flag = "base_lt_50" if base < SMALL_BASE else ("base_50_99" if base < 100 else "ok")
                    decision = "built"
                    uid = f"{iso}:{slug(label)}"
                    units[sheet].append((ck, "region", uid, label, base, level, flag))
            region_rows.append([sheet, iso, ck[0], label, base, level_out, decision])
        if n_leaf:
            assert leaf_sum == nat_base, ("leaf regions do not add up to the national base", sheet, leaf_sum, nat_base)

    # ---- build rows
    out = []
    for sheet, (iso, cname, n_meth) in COUNTRIES.items():
        for (ck, utype, uid, uname, base, level, flag) in units[sheet]:
            for it in ITEMS:
                rows = data[sheet][it["question"]][ck]
                by_plain = {strip_key(l): (v, r) for l, (v, r) in rows.items()}
                if it["kind"] == "single":
                    vals = [pct(by_plain[x][0]) for x in it["xlsx_labels"]]
                    s = sum(float(by_plain[x][0]) for x in it["xlsx_labels"])
                    assert abs(s - 1) < 1e-4, ("options do not sum to 1", sheet, uid, it["item_id"], s)
                    key_row = by_plain[it["xlsx_labels"][it["options"].index(it["truth_option"])]][1]
                else:
                    v, key_row = by_plain[it["xlsx_labels"][0]]
                    sel = pct(v)
                    vals = [sel, round(100 - sel, 1)]
                assert all(0 <= x <= 100 for x in vals), (sheet, uid, it["item_id"], vals)
                assert abs(sum(vals) - 100) <= 0.21, (sheet, uid, it["item_id"], vals)
                dist = OrderedDict(zip(it["options"], vals))
                top = [o for o, x in dist.items() if x > 50]
                if utype == "country":
                    note = SAMPLE_COUNTRY
                else:
                    note = (f"sub-national column of the country sheet (variable SD4 Region, {level}); unweighted "
                            f"base {base} of {n_meth}" + ("; SMALL BASE (< 50)" if flag == "base_lt_50" else
                                                           "; base below 100" if flag == "base_50_99" else "")
                            + "; shares weighted with the country weight (region is one weighting variable, the "
                              "region sample itself is not separately representative); " + SAMPLE_COUNTRY)
                if it["kind"] == "q10_option":
                    note += "; 'Not selected' = 100 - printed share selected"
                out.append([SOURCE_ID, WAVE, iso, cname, it["item_id"], it["wording"],
                            json.dumps(it["options"], ensure_ascii=False), json.dumps(dist, ensure_ascii=False),
                            "", dist[it["truth_option"]], top[0] if top else "no_majority", it["truth_option"],
                            it["truth_source"], it["truth_note"], FIELDWORK[0], FIELDWORK[1], base, XLSX_NAME,
                            f"sheet '{sheet}', block {it['question']}, column {ck[0]} ('{ck[2]}'), "
                            f"keyed row {key_row}",
                            utype, uid, uname, it["truth_flag"], note, level, flag,
                            "" if utype == "country" else n_meth])

    # ---- asserts on the output
    n_items = len(ITEMS)
    assert n_items == 21 and len({i["item_id"] for i in ITEMS}) == 21
    nat = [r for r in out if r[19] == "country"]
    reg = [r for r in out if r[19] == "region"]
    assert len(nat) == 35 * n_items == 735, len(nat)
    assert len(reg) % n_items == 0
    keys = [(r[20], r[4]) for r in out]
    assert len(keys) == len(set(keys)), [k for k, n in Counter(keys).items() if n > 1][:5]
    for r in out:
        assert re.fullmatch(r"[A-Z]{3}", r[2]) and (r[20] == r[2] or r[20].startswith(r[2] + ":")), r[:5]
        assert 0 <= r[9] <= 100 and int(r[16]) >= (MIN_BASE_BUILD if r[19] == "region" else 200)
    assert len({r[2] for r in out}) == 35

    # ---- cross-checks inside the workbook: sheet UE27 (27 country columns) and the 4-country comparison sheet
    xchk = xmax = 0
    for src_sheet in ("UE27", "UE USA China India Japan"):
        for q, cols in data[src_sheet].items():
            for ck, rows in cols.items():
                sheet = UE27_LABEL_TO_SHEET.get(ck[2], ck[2])
                assert sheet in COUNTRIES, ck
                assert int(colinfo[src_sheet][ck]) == COUNTRIES[sheet][2]
                own = data[sheet][q][("D", "", "Total")]
                for lab, (v, _) in rows.items():
                    d = abs(float(v) - float(own[lab][0]))
                    lim = 1e-5 if lab != "Average number of mentions" else 1e-4
                    assert d < lim, (src_sheet, sheet, q, lab, v, own[lab][0])
                    xchk += 1
                    xmax = max(xmax, d)
    ue27_countries = {UE27_LABEL_TO_SHEET.get(ck[2], ck[2]) for ck in data["UE27"]["Q2"]}
    assert len(ue27_countries) == 27

    # ---- check against the figures EIB prints on its results page (United States)
    web_n = web_exact = 0
    idx = {(r[20], r[4]): json.loads(r[7]) for r in out}
    with open(WEB, newline="", encoding="utf-8") as f:
        for w in csv.DictReader(f):
            mine = idx[(w["unit_id"], w["item_id"])][w["option"]]
            # EIB rounds half up from the unrounded share; allow 1 point for the double rounding
            assert abs(mine - float(w["printed_pct"])) <= 1.0, (w, mine)
            web_n += 1
            web_exact += int(float(int(mine + 0.5)) == float(w["printed_pct"]))

    # ---- write
    def write(path, header, rows):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)

    write(os.path.join(HERE, "pairs_categorical.csv"), HEADER, out)
    write(os.path.join(HERE, "transcription", "region_columns.csv"),
          ["sheet", "country_iso3", "xlsx_col", "region_label", "unweighted_base", "region_level", "decision"],
          region_rows)

    unv = [
        ["EU27 aggregate and the four-economy comparison columns (sheets 'UE27', 'UE USA China India Japan', "
         "'Countries vs Europe 27')", WAVE, XLSX_NAME, "sheets UE27, UE USA China India Japan",
         "weighted shares printed (e.g. EU27 Q4 correct 71.7)",
         "not a country or region unit; used only to cross-check the national totals (country columns agree with "
         "the country sheets to < 1e-5)"],
        ["Q10 summary rows: 'At least a correct answer', 'At least a wrong answer', 'Only correct answers', 'All "
         "the correct ansers' [sic], 'Only wrong answers', 'Both correct and wrong answers', 'None of these "
         "actions', mention counts", WAVE, XLSX_NAME, "every country sheet, block Q10",
         "printed per unit; kept in transcription/xlsx_cells_openpyxl.csv",
         "not built: Q10 is a multiple-choice question with 7 keyed options, so there is no single correct "
         "option; it is built as 10 per-option items instead. 'All the correct answers' (all 7 keyed options "
         "and no wrong one) is the only printed joint share and could be added as an item if wanted"],
        ["Knowledge scores out of 10 (overall and three sub-scores)", WAVE, XLSX_NAME,
         "sheet PR; index blocks at the end of every country sheet", "printed per country",
         "composite index of all 12 questions (EIB scoring), not a share answering one question; not built"],
        ["Breakdowns other than region: gender, age, occupation, children, income, left-right position, "
         "education, city/town/rural", WAVE, XLSX_NAME, "every country sheet",
         "weighted shares printed per subgroup", "out of scope for this build (units are countries and regions)"],
        ["Respondent-level file ('Individual data ... All countries.xlsx', in the same zip; also "
         "eib.org/files/survey/Dataset-2023-2024.zip)", WAVE, "", "",
         "not downloaded",
         "would allow joint shares for Q10 and confidence intervals for region cells; not needed for the printed "
         "aggregates and not opened in this build"],
        ["Latin America and Caribbean edition (13 countries) of the same survey year", WAVE, "", "",
         "not downloaded", "lane report: opinion items only, no knowledge test"],
        ["Fieldwork dates per country", WAVE, "eib_climate_survey_6_methodology.pdf", "p1",
         "7 August - 4 September 2023 for the whole survey",
         "per-country dates are not published; every row carries the survey-level dates"],
        ["Languages for the United States and China in the methodology table", WAVE,
         "eib_climate_survey_6_methodology.pdf", "p2",
         "'United States 1,000 Simplified Chinese', 'China 1,000 English'",
         "the two language cells are swapped in the PDF as printed; sample sizes are unaffected and match the "
         "workbook bases; language of interview is not a field in pairs_categorical.csv"],
    ]
    for sheet, iso, col, label, base, level, decision in region_rows:
        if decision != "built":
            unv.append([f"all 21 items, region column '{label}' ({iso}, {level})", WAVE, XLSX_NAME,
                        f"sheet '{sheet}', column {col}", f"unweighted base {base}", decision])
    write(os.path.join(HERE, "unverified.csv"),
          ["item", "wave", "source_file", "source_page", "public_figure", "reason"], unv)

    # ---- items.yaml
    L = ["# Item dictionary for eib_climate_2023_knowledge (generated by build.py; edit the ITEMS table there).",
         "# EIB Climate Survey, 6th edition (2023-2024), knowledge test Q2-Q13: 11 single-choice questions and the",
         "# 10 options of the multiple-choice question Q10 (one item per option: Selected / Not selected).",
         "# Categorical track: H is the weighted share per option, T is the option EIB keys as correct in the",
         "# questionnaire PDF. Wording and options verbatim from the questionnaire PDF (pp. 2-4).",
         "# truth_flag: documented (key + a named external source that was opened), documented_approximate",
         "# (source supports a narrower claim), key_only (EIB key only), key_debatable (the key is a judgement).",
         "items:"]
    for it in ITEMS:
        L.append(f"  - item_id: {it['item_id']}")
        L.append(f"    question_code: {it['question']}")
        L.append(f"    wording: {yq(it['wording'])}")
        if it["kind"] == "q10_option":
            L.append(f"    statement: {yq(it['statement'])}")
        L.append(f"    response_format: {yq(it['response_format'])}")
        L.append("    item_type: categorical")
        L.append("    scale: categorical")
        L.append("    transform: none")
        L.append(f"    truth_type: {it['truth_flag']}")
        L.append(f"    options: {json.dumps(it['options'], ensure_ascii=False)}")
        L.append(f"    truth_option: {yq(it['truth_option'])}")
        L.append(f"    truth_flag: {it['truth_flag']}")
        L.append(f"    include_in_main: {'true' if it['include_in_main'] else 'false'}")
        L.append(f"    truth_source: {yq(it['truth_source'])}")
        if it["truth_reference_year"]:
            L.append(f"    truth_reference_year: {it['truth_reference_year']}")
        L.append(f"    truth_note: {yq(it['truth_note'])}")
        L.append(f"    waves: [{yq(WAVE)}]")
    with open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---- summary
    def sha(p):
        with open(p, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    print(f"answer key: workbook '(correct answer)' marks equal the questionnaire key in {key_checked} "
          f"sheet x item checks (35 x 21)")
    print(f"pairs_categorical.csv: {len(out)} rows = {len(nat)} national (35 countries x 21 items) + {len(reg)} "
          f"region ({len(reg) // n_items} region units x 21 items)")
    built = [r for r in region_rows if r[6] == "built"]
    print(f"region columns in the workbook: {len(region_rows)}; built {len(built)} "
          f"(leaf {sum(r[5] == 'leaf' for r in built)}, aggregate {sum(r[5] == 'aggregate' for r in built)}, "
          f"classification {sum(r[5] == 'classification' for r in built)}); not built "
          f"{len(region_rows) - len(built)} (base < {MIN_BASE_BUILD}: "
          f"{sum(r[6].startswith('not built: unweighted') for r in region_rows)}, duplicate column: "
          f"{sum('duplicate' in r[6] for r in region_rows)})")
    fl = Counter(u[6] for s in units.values() for u in s if u[1] == "region")
    print(f"region units by base flag: {dict(sorted(fl.items()))}; countries with built regions: "
          f"{sum(1 for s in units.values() if len(s) > 1)} of 35")
    print(f"items: {n_items} ({sum(i['kind'] == 'single' for i in ITEMS)} single-choice + "
          f"{sum(i['kind'] == 'q10_option' for i in ITEMS)} Q10 options); truth_flag "
          f"{dict(sorted(Counter(i['truth_flag'] for i in ITEMS).items()))}; include_in_main "
          f"{sum(i['include_in_main'] for i in ITEMS)}")
    main_ids = {i["item_id"] for i in ITEMS if i["include_in_main"]}
    print(f"rows with include_in_main items: national {sum(r[4] in main_ids for r in nat)}, "
          f"region {sum(r[4] in main_ids for r in reg)}")
    print(f"internal cross-check (sheets UE27 and 'UE USA China India Japan' vs country sheets): {xchk} values, "
          f"max abs difference {xmax:.2e}")
    print(f"EIB results page (United States): {web_n} printed figures, all within 1 point; {web_exact} equal "
          f"after rounding half up")
    wrong_major = [(r[20], r[4]) for r in nat if r[4] in main_ids and r[10] not in ("no_majority", r[11])]
    no_major = sum(1 for r in nat if r[4] in main_ids and r[10] == "no_majority")
    print(f"national rows, main items: majority on the keyed option "
          f"{sum(1 for r in nat if r[4] in main_ids and r[10] == r[11])}, no majority {no_major}, majority on a "
          f"non-keyed option {len(wrong_major)}")
    pc = [r[9] for r in nat if r[4] in main_ids]
    print(f"national pct_correct, main items: min {min(pc)}, max {max(pc)}")
    for name in ("pairs_categorical.csv", "items.yaml", "unverified.csv", "transcription/region_columns.csv"):
        print(f"sha256 {name}: {sha(os.path.join(HERE, name))}")


if __name__ == "__main__":
    sys.exit(main())
