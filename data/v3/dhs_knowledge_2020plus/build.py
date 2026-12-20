#!/usr/bin/env python3
"""Build data/v3/dhs_knowledge_2020plus from the DHS Program Indicator Data API dumps.

Run from anywhere:  /usr/bin/python3 -I data/v3/dhs_knowledge_2020plus/build.py
Reads  data/raw/v3/dhs_knowledge_2020plus/  (gitignored; URLs and sha256 in sources.csv).
Writes pairs_categorical.csv, items.yaml and transcription/*.csv in this folder. Standard library only,
deterministic (no dates, no network, sorted output).
"""
import csv
import hashlib
import json
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, "..", "..", "raw", "v3", "dhs_knowledge_2020plus"))
SOURCE_ID = "dhs_knowledge_2020plus"
NAT_FILE = "dhs_api_knowledge_national_2020plus.json"
SUB_FILE = "dhs_api_knowledge_subnational_2020plus.json"

RAW_SHA256 = {
    NAT_FILE: "86803091166080ded5ecac77f30d2c484a9c7efda15186d9376cbe12f73c1820",
    SUB_FILE: "e381ef7faafe025bb7915ca727149b7ca5aeeb6f953b94d5fd851793686ac9f7",
    "dhs_api_surveys_2020plus.json": "bd257d0207809cf12f5e245b47fb601c1dc13a2766f87bad25864ddb862f2f5f",
    "dhs_api_countries.json": "c46114c9fcefe061eb114f32db3b001b5e54e842a8de8559631039764553fdd1",
}

# Surveys run with the DHS-7 model questionnaire. Inferred, not read from the country reports: these three
# report the HIV items for all women 15-49 (DHS-8 asks them of ages 15-24 only) and started fieldwork
# in 2019-2021 before DHS-8 instruments were in the field. All other surveys are treated as DHS-8.
DHS7_SURVEYS = {"IA2020DHS", "MR2020DHS", "MD2021DHS"}

FERTILE_OPTIONS = [  # (API indicator, option label as printed in the questionnaire / Guide to DHS Statistics)
    ("FP_KFTP_W_BEF", "Just before her period begins"),
    ("FP_KFTP_W_DUR", "During her period"),
    ("FP_KFTP_W_AFT", "Right after her period has ended"),
    ("FP_KFTP_W_HLF", "Halfway between two periods"),
    ("FP_KFTP_W_OTH", "Other"),
    ("FP_KFTP_W_NON", "No specific time"),
    ("FP_KFTP_W_DKN", "Don't know"),
]

W_FERT_8 = ("From one menstrual period to the next, are there certain days when a woman is more likely to become "
            "pregnant? [If yes:] Is this time just before her period begins, during her period, right after her "
            "period has ended, or halfway between two periods?")
ACOG = ("American College of Obstetricians and Gynecologists, FAQ 'Fertility Awareness-Based Methods of Family "
        "Planning', https://www.acog.org/womens-health/faqs/fertility-awareness-based-methods-of-family-planning "
        "(read 2026-12-18)")
GUIDE = ("The DHS Program, Guide to DHS Statistics, 'Knowledge of the Fertile Period', "
         "https://dhsprogram.com/data/Guide-to-DHS-Statistics/Knowledge_of_the_Fertile_Period.htm (read 2026-12-18)")
WHO_HIV = "WHO fact sheet 'HIV and AIDS', https://www.who.int/news-room/fact-sheets/detail/hiv-aids (read 2026-12-18)"
WHO_MTCT = ("WHO, 'Mother-to-child transmission of HIV', https://www.who.int/teams/global-hiv-hepatitis-and-stis-"
            "programmes/hiv/prevention/mother-to-child-transmission-of-hiv (read 2026-12-18)")

ITEMS = [
    {
        "item_id": "dhs_fertile_period",
        "indicators": [i for i, _ in FERTILE_OPTIONS] + ["FP_KFPC_W_CKF"],
        "kind": "distribution",
        "wording": {"DHS-8": W_FERT_8, "DHS-7": W_FERT_8},
        "question_numbers": {"DHS-8": "Q241 and Q242 (p. W-9)", "DHS-7": "Q240 and Q241 (p. W-10)"},
        "response_format": ("two questions asked aloud by an interviewer: yes / no / don't know, then, if yes, four "
                            "read-out times plus other (specify) and don't know; DHS tabulates one seven-category "
                            "distribution over all women ('No specific time' = no certain days)"),
        "options": [o for _, o in FERTILE_OPTIONS],
        "truth_option": "Halfway between two periods",
        "truth_answer_text": "Halfway between two periods",
        "truth_flag": "survey_keyed_approximation",
        "truth_source": GUIDE + "; " + ACOG,
        "truth_note": ("DHS keys this answer: 'Correct knowledge of fertile period is defined as \"halfway between two "
                       "menstrual periods\"' (Guide to DHS Statistics; API indicator FP_KFPC_W_CKF). Medical basis "
                       "(ACOG): 'In an average menstrual cycle of 28 days, ovulation occurs about 14 days before the "
                       "start of the next menstrual period' and pregnancy is possible 'from 5 days before ovulation "
                       "until 1 day after ovulation'. So 'halfway' is an approximation for an average cycle; in short "
                       "or irregular cycles the fertile days can fall right after the period ends."),
        "levels": "national only (the API has no sub-national values for these indicators)",
    },
    {
        "item_id": "dhs_hiv_mtct_medicines",
        "indicators": ["HA_KMTC_W_DRG"],
        "kind": "binary",
        "wording": {
            "DHS-8": ("Are there any special medicines that a doctor or a nurse can give to a woman infected with HIV "
                      "to reduce the risk of transmission to the baby?"),
            "DHS-7": ("Are there any special drugs that a doctor or a nurse can give to a woman infected with HIV to "
                      "reduce the risk of transmission to the baby?"),
        },
        "question_numbers": {"DHS-8": "Q1009 (p. W-62)", "DHS-7": "Q1010 (p. W-66)"},
        "response_format": ("yes / no / don't know, asked aloud by an interviewer; H is the share of all women "
                            "interviewed who said yes (women who never heard of HIV are in the base and count as "
                            "not correct; in DHS-7 the question was asked only after a yes to mother-to-child "
                            "transmission during pregnancy, delivery or breastfeeding)"),
        "options": ["correct", "not_correct"],
        "truth_option": "correct",
        "truth_answer_text": "Yes",
        "truth_flag": "medical_fact",
        "truth_source": WHO_MTCT + "; " + WHO_HIV,
        "truth_note": ("Antiretroviral therapy for the mother prevents mother-to-child transmission. WHO: without "
                       "intervention the transmission rate 'during pregnancy, labour, delivery or breastfeeding ranges "
                       "from 15% to 45%'; 'In 2019, 85% of women and girls globally had access to antiretroviral "
                       "therapy (ART) to prevent mother-to-child transmission (MTCT)'."),
        "levels": "national and sub-national",
    },
    {
        "item_id": "dhs_hiv_healthy_looking_person",
        "indicators": ["HA_CKNA_W_HLT"],
        "kind": "binary",
        "wording": {"DHS-7": "Is it possible for a healthy-looking person to have HIV?"},
        "question_numbers": {"DHS-7": "Q1007 (p. W-66)"},
        "response_format": ("yes / no / don't know, asked aloud by an interviewer; H is the share of all women "
                            "interviewed who said yes (women who never heard of HIV count as not correct)"),
        "options": ["correct", "not_correct"],
        "truth_option": "correct",
        "truth_answer_text": "Yes",
        "truth_flag": "medical_fact",
        "truth_source": WHO_HIV,
        "truth_note": ("WHO: 'many are unaware of their status until the later stages. In the first few weeks after "
                       "being infected people may not experience symptoms.' A person with HIV can look healthy."),
        "levels": "national and sub-national; India, Madagascar and Mauritania only",
    },
    {
        "item_id": "dhs_hiv_condom_reduces_risk",
        "indicators": ["HA_KHVP_W_CND"],
        "kind": "binary",
        "wording": {"DHS-7": "Can people reduce their chance of getting HIV by using a condom every time they have sex?"},
        "question_numbers": {"DHS-7": "Q1004 (p. W-66)"},
        "response_format": ("yes / no / don't know, asked aloud by an interviewer; H is the share of all women "
                            "interviewed who said yes (women who never heard of HIV count as not correct)"),
        "options": ["correct", "not_correct"],
        "truth_option": "correct",
        "truth_answer_text": "Yes",
        "truth_flag": "medical_fact",
        "truth_source": WHO_HIV,
        "truth_note": "WHO: 'The risk of HIV infection can be reduced by: using a male or female condom during sex'.",
        "levels": "national and sub-national; India, Madagascar and Mauritania only",
    },
    {
        "item_id": "dhs_hiv_mtct_breastfeeding",
        "indicators": ["HA_KMTC_W_BRF"],
        "kind": "binary",
        "wording": {"DHS-7": "Can HIV be transmitted from a mother to her baby: [...] By breastfeeding?"},
        "question_numbers": {"DHS-7": "Q1008 c) (p. W-66)"},
        "response_format": ("yes / no / don't know for each of three routes (during pregnancy, during delivery, by "
                            "breastfeeding), asked aloud by an interviewer; H is the share of all women interviewed "
                            "who said yes for breastfeeding (women who never heard of HIV count as not correct)"),
        "options": ["correct", "not_correct"],
        "truth_option": "correct",
        "truth_answer_text": "Yes",
        "truth_flag": "medical_fact",
        "truth_source": WHO_MTCT,
        "truth_note": ("WHO lists breastfeeding among the routes: 'the rate of transmission of HIV from a mother living "
                       "with HIV to her child during pregnancy, labour, delivery or breastfeeding ranges from 15% to "
                       "45%' without intervention."),
        "levels": ("national and sub-national; built for India, Madagascar and Mauritania (DHS-7 model question); "
                   "Jordan, Nepal and Zambia have the indicator but the question is not in the DHS-8 model "
                   "questionnaire, so those cells are in unverified.csv"),
        "exclude_surveys_not_dhs7": True,
    },
]
ITEM_BY_IND = {ind: it for it in ITEMS for ind in it["indicators"]}

# Regions that overlap another unit of the same (blank) API level; set by hand after reading the labels.
OVERLAP_OVERRIDE = {
    ("TL2025DHS", 515014), ("TL2025DHS", 515015),  # '..Dili', '..Atauro' inside 'Dili including Atauro' (all blank)
    ("IA2020DHS", 413003),  # 'Jammu, Kashmir & Ladakh' = '..Jammu & Kashmir' + '..Ladakh' (all three LevelRank 1)
    # Malawi: the City parts of Lilongwe, Blantyre and Zomba carry LevelRank 2 like the whole districts
    ("MW2024DHS", 429052), ("MW2024DHS", 429045), ("MW2024DHS", 429047),
}

HEADER = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options",
          "pct_per_option", "pct_dk", "pct_correct", "public_majority_option", "truth_option", "truth_source",
          "truth_note", "fieldwork_start", "fieldwork_end", "n_country", "source_file", "source_page_or_sheet",
          "unit_type", "unit_id", "unit_name", "truth_flag", "sample_note",
          "truth_answer_text", "n_unweighted", "questionnaire_phase", "dhs_indicator_id", "dhs_data_id",
          "dhs_region_id", "dhs_characteristic_label", "dhs_level_rank", "region_set"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(name):
    path = os.path.join(RAW, name)
    if name in RAW_SHA256:
        got = sha256(path)
        assert got == RAW_SHA256[name], "raw file changed: %s %s" % (name, got)
    with open(path, encoding="utf-8") as f:
        return json.load(f)["Data"]


def num(v):
    """One decimal as the API gives it (Precision = 1 for every record)."""
    return round(float(v), 1)


def fmt(v):
    return ("%.1f" % v) if v is not None else ""


def majority(options, shares):
    best = [o for o in options if shares.get(o, 0) > 50]
    return best[0] if best else "no_majority"


def yq(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r[h] for h in header] if isinstance(r, dict) else r)


def main():
    nat = load(NAT_FILE)
    sub = load(SUB_FILE)
    surveys = {s["SurveyId"]: s for s in load("dhs_api_surveys_2020plus.json")}
    iso3 = {c["DHS_CountryCode"]: c["ISO3_CountryCode"] for c in load("dhs_api_countries.json")}

    assert len(nat) == 250 and len(sub) == 841, (len(nat), len(sub))
    for x in nat + sub:
        assert x["Precision"] == 1 and x["IsPreferred"] == 1 and x["ByVariableId"] == 0, x["DataId"]
        assert isinstance(x["Value"], (int, float)) and 0 <= x["Value"] <= 100, x
        assert x["IndicatorId"] in ITEM_BY_IND, x["IndicatorId"]
        assert isinstance(x["DenominatorWeighted"], int) and x["DenominatorWeighted"] > 0, x["DataId"]
    assert all(x["CharacteristicCategory"] in ("Total", "Total 15-49") for x in nat)
    assert all(x["CharacteristicCategory"] == "Region" for x in sub)
    assert len({x["DataId"] for x in nat + sub}) == len(nat) + len(sub)

    # ---- surveys: fieldwork rule (keep only surveys whose fieldwork ended in 2020 or later) ----
    wave_ids = sorted({x["SurveyId"] for x in nat})
    assert {x["SurveyId"] for x in sub} <= set(wave_ids)
    assert len(wave_ids) == 27
    survey_rows = []
    for sid in wave_ids:
        s = surveys[sid]
        assert s["SurveyStatus"] == "Completed" and s["FieldworkStart"] and s["FieldworkEnd"], sid
        assert s["FieldworkEnd"] >= "2020-01-01", sid  # nothing to drop; the assert documents the rule
        assert s["MinAgeWomen"] == 15, sid
        cc = s["DHS_CountryCode"]
        assert len(iso3[cc]) == 3 and iso3[cc].isalpha() and iso3[cc].isupper(), cc
        survey_rows.append([sid, iso3[cc], s["CountryName"], s["SurveyYearLabel"], s["FieldworkStart"],
                            s["FieldworkEnd"], s["UniverseOfWomen"], s["MinAgeWomen"], s["MaxAgeWomen"],
                            s["NumberOfWomen"], "DHS-7" if sid in DHS7_SURVEYS else "DHS-8",
                            "yes" if s["FieldworkStart"] < "2020-01-01" else "no"])
    write_csv(os.path.join(HERE, "transcription", "surveys.csv"),
              ["wave", "country_iso3", "country_name", "survey_year_label", "fieldwork_start", "fieldwork_end",
               "universe_of_women", "min_age_women", "max_age_women", "number_of_women_interviewed",
               "questionnaire_phase_inferred", "fieldwork_started_before_2020"], survey_rows)

    def base_note(sid):
        s = surveys[sid]
        parts = ["respondents are women aged 15-49 in an interviewer-administered DHS household sample survey "
                 "(not all adults; men not included)"]
        if s["UniverseOfWomen"] != "All Women":
            parts.append("universe: %s only" % s["UniverseOfWomen"].lower())
        if s["FieldworkStart"] < "2020-01-01":
            parts.append("fieldwork started before 2020 (%s) and ended %s" % (s["FieldworkStart"][:7], s["FieldworkEnd"][:7]))
        parts.append("fieldwork dates have month precision (API gives the first day of the month)")
        parts.append("n_country is the weighted denominator from the API")
        return parts

    def common(sid, item):
        s = surveys[sid]
        phase = "DHS-7" if sid in DHS7_SURVEYS else "DHS-8"
        return {
            "source_id": SOURCE_ID, "wave": sid, "country_iso3": iso3[s["DHS_CountryCode"]],
            "country_name": s["CountryName"], "item_id": item["item_id"],
            "question_wording": item["wording"][phase], "options": json.dumps(item["options"], ensure_ascii=False),
            "truth_option": item["truth_option"], "truth_source": item["truth_source"],
            "truth_note": item["truth_note"], "fieldwork_start": s["FieldworkStart"],
            "fieldwork_end": s["FieldworkEnd"], "truth_flag": item["truth_flag"],
            "truth_answer_text": item["truth_answer_text"], "questionnaire_phase": phase,
        }

    rows, cells, dropped = [], [], []

    # ---- fertile period: national seven-option distribution ----
    fert = ITEMS[0]
    by_survey = defaultdict(dict)
    for x in nat:
        if x["IndicatorId"] in fert["indicators"]:
            assert x["CharacteristicLabel"] == "Total", x
            assert x["IndicatorId"] not in by_survey[x["SurveyId"]]
            by_survey[x["SurveyId"]][x["IndicatorId"]] = x
    assert sorted(by_survey) == wave_ids
    for sid in wave_ids:
        d = by_survey[sid]
        shares, missing = {}, []
        for ind, label in FERTILE_OPTIONS:
            if ind in d:
                shares[label] = num(d[ind]["Value"])
            else:
                missing.append(label)
        assert missing in ([], ["Other"]), (sid, missing)
        total = round(sum(shares.values()), 1)
        assert 99.8 <= total <= 100.2, (sid, total)
        dens = {(d[i]["DenominatorWeighted"], d[i]["DenominatorUnweighted"]) for i in d}
        assert len(dens) == 1, (sid, dens)
        dw, du = dens.pop()
        correct = shares["Halfway between two periods"]
        assert correct == num(d["FP_KFPC_W_CKF"]["Value"]), sid  # DHS's own 'correct knowledge' indicator
        note = base_note(sid)
        if missing:
            note.append("the API has no 'Other' share for this survey; the six shares sum to %.1f" % total)
        else:
            note.append("option shares sum to %.1f (rounding)" % total)
        r = common(sid, fert)
        r.update({
            "pct_per_option": json.dumps(shares, ensure_ascii=False), "pct_dk": fmt(shares["Don't know"]),
            "pct_correct": fmt(correct), "public_majority_option": majority(fert["options"], shares),
            "n_country": dw, "source_file": NAT_FILE,
            "source_page_or_sheet": "API indicators FP_KFTP_W_BEF/DUR/AFT/HLF/OTH/NON/DKN, CharacteristicLabel Total",
            "unit_type": "country", "unit_id": r["country_iso3"], "unit_name": r["country_name"],
            "sample_note": "; ".join(note), "n_unweighted": du,
            "dhs_indicator_id": "FP_KFTP_W_*", "dhs_data_id": d["FP_KFTP_W_HLF"]["DataId"], "dhs_region_id": "",
            "dhs_characteristic_label": "Total", "dhs_level_rank": "", "region_set": "",
        })
        rows.append(r)
        for ind, label in FERTILE_OPTIONS:
            if ind in d:
                cells.append([sid, r["unit_id"], fert["item_id"], ind, label, fmt(num(d[ind]["Value"])), d[ind]["DataId"]])

    # ---- region levels: the modal API LevelRank of a survey is its 'primary' region set ----
    drg_sub = [x for x in sub if x["IndicatorId"] == "HA_KMTC_W_DRG"]
    rank_count = defaultdict(Counter)
    for x in drg_sub:
        rank_count[x["SurveyId"]][str(x["LevelRank"])] += 1
    primary_rank = {sid: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for sid, c in rank_count.items()}

    def region_set(x):
        sid = x["SurveyId"]
        if (sid, x["CharacteristicId"]) in OVERLAP_OVERRIDE:
            return "other_level"
        return "primary" if str(x["LevelRank"]) == primary_rank[sid] else "other_level"

    # ---- binary HIV items ----
    nat_den = {}
    for x in sorted(nat + sub, key=lambda x: (x["IndicatorId"], x["SurveyId"], x["CharacteristicOrder"], x["DataId"])):
        item = ITEM_BY_IND[x["IndicatorId"]]
        if item["kind"] != "binary":
            continue
        sid = x["SurveyId"]
        is_nat = x["CharacteristicCategory"] != "Region"
        if item.get("exclude_surveys_not_dhs7") and sid not in DHS7_SURVEYS:
            dropped.append([sid, iso3[x["DHS_CountryCode"]], x["IndicatorId"], x["CharacteristicId"],
                            x["CharacteristicLabel"], fmt(num(x["Value"])), x["DataId"],
                            "question not in the DHS-8 model questionnaire; country questionnaire not opened"])
            continue
        v = num(x["Value"])
        shares = {"correct": v, "not_correct": round(100 - v, 1)}
        r = common(sid, item)
        note = base_note(sid)
        if is_nat:
            assert x["CharacteristicLabel"] == "Total 15-49", x
            unit_type, unit_id, unit_name = "country", r["country_iso3"], r["country_name"]
            rset, rank, sheet = "", "", "CharacteristicLabel Total 15-49"
            nat_den[(sid, x["IndicatorId"])] = x["DenominatorWeighted"]
            n_women = by_survey[sid]["FP_KFTP_W_HLF"]["DenominatorWeighted"]
            if x["DenominatorWeighted"] != n_women:
                note.append("asked of a subsample: denominator %d against %d women in the fertile-period item"
                            % (x["DenominatorWeighted"], n_women))
        else:
            assert x["RegionId"], x
            unit_type = "region"
            unit_id = "%s:%d" % (r["country_iso3"], x["CharacteristicId"])
            unit_name = x["CharacteristicLabel"].strip().lstrip(".").strip()
            assert unit_name
            rset, rank = region_set(x), str(x["LevelRank"])
            sheet = "CharacteristicCategory Region, RegionId %s" % x["RegionId"]
            note.append("region level: API LevelRank %s, region_set %s (see README, Units)"
                        % (rank if rank else "blank", rset))
            if x["DenominatorWeighted"] < 100:
                note.append("small base (weighted n %d)" % x["DenominatorWeighted"])
        note.append("not_correct = 100 - correct (no / don't know / never heard of HIV; not split by the API)")
        r.update({
            "pct_per_option": json.dumps(shares), "pct_dk": "", "pct_correct": fmt(v),
            "public_majority_option": majority(item["options"], shares), "n_country": x["DenominatorWeighted"],
            "source_file": NAT_FILE if is_nat else SUB_FILE,
            "source_page_or_sheet": "API indicator %s, %s, DataId %d" % (x["IndicatorId"], sheet, x["DataId"]),
            "unit_type": unit_type, "unit_id": unit_id, "unit_name": unit_name, "sample_note": "; ".join(note),
            "n_unweighted": x["DenominatorUnweighted"], "dhs_indicator_id": x["IndicatorId"],
            "dhs_data_id": x["DataId"], "dhs_region_id": x["RegionId"],
            "dhs_characteristic_label": x["CharacteristicLabel"], "dhs_level_rank": rank, "region_set": rset,
        })
        rows.append(r)
        cells.append([sid, unit_id, item["item_id"], x["IndicatorId"], "correct", fmt(v), x["DataId"]])

    order = {it["item_id"]: i for i, it in enumerate(ITEMS)}
    rows.sort(key=lambda r: (order[r["item_id"]], r["wave"], 0 if r["unit_type"] == "country" else 1,
                             r["unit_id"]))

    # ---- asserts on the built table ----
    keys = Counter((r["wave"], r["unit_id"], r["item_id"]) for r in rows)
    assert max(keys.values()) == 1, [k for k, c in keys.items() if c > 1][:5]
    names = defaultdict(set)
    for r in rows:
        names[(r["wave"], r["unit_id"])].add(r["unit_name"])
        assert len(r["country_iso3"]) == 3 and r["country_iso3"].isupper()
        assert r["unit_id"].split(":")[0] == r["country_iso3"]
        assert r["fieldwork_end"] >= "2020-01-01"
        sh = json.loads(r["pct_per_option"])
        assert all(0 <= v <= 100 for v in sh.values()), r
        assert 99.8 <= sum(sh.values()) <= 100.2, r
        assert set(sh) <= set(json.loads(r["options"]))
        assert 0 <= float(r["pct_correct"]) <= 100
        assert r["truth_option"] in json.loads(r["options"])
        assert int(r["n_country"]) > 0
    assert all(len(v) == 1 for v in names.values())
    per_item = Counter((r["item_id"], r["unit_type"]) for r in rows)
    expected = {("dhs_fertile_period", "country"): 27,
                ("dhs_hiv_mtct_medicines", "country"): 26, ("dhs_hiv_mtct_medicines", "region"): 551,
                ("dhs_hiv_healthy_looking_person", "country"): 3, ("dhs_hiv_healthy_looking_person", "region"): 85,
                ("dhs_hiv_condom_reduces_risk", "country"): 3, ("dhs_hiv_condom_reduces_risk", "region"): 85,
                ("dhs_hiv_mtct_breastfeeding", "country"): 3, ("dhs_hiv_mtct_breastfeeding", "region"): 85}
    assert dict(per_item) == expected, per_item
    assert len(rows) == 868 and len(dropped) == 38, (len(rows), len(dropped))
    assert len({r["country_iso3"] for r in rows}) == 26
    assert len({(r["wave"], r["unit_id"]) for r in rows if r["unit_type"] == "region"}) == 551

    write_csv(os.path.join(HERE, "pairs_categorical.csv"), HEADER, rows)
    write_csv(os.path.join(HERE, "transcription", "api_cells.csv"),
              ["wave", "unit_id", "item_id", "dhs_indicator_id", "option", "value", "dhs_data_id"],
              sorted(cells, key=lambda c: (c[2], c[0], c[1], c[3])))
    write_csv(os.path.join(HERE, "transcription", "cells_not_built.csv"),
              ["wave", "country_iso3", "dhs_indicator_id", "dhs_characteristic_id", "dhs_characteristic_label",
               "value", "dhs_data_id", "reason"], sorted(dropped, key=lambda c: (c[0], c[2], c[3])))

    # ---- region level check: do the 'primary' regions add up to the national denominator? ----
    lv = []
    for sid in sorted(rank_count):
        prim = [x for x in drg_sub if x["SurveyId"] == sid and region_set(x) == "primary"]
        other = [x for x in drg_sub if x["SurveyId"] == sid and region_set(x) != "primary"]
        tot = sum(x["DenominatorWeighted"] for x in prim)
        nd = nat_den[(sid, "HA_KMTC_W_DRG")]
        lv.append([sid, primary_rank[sid] or "blank", len(prim), len(other), tot, nd, "%.3f" % (tot / nd),
                   "; ".join("%s=%d" % (k or "blank", v) for k, v in sorted(rank_count[sid].items()))])
    write_csv(os.path.join(HERE, "transcription", "region_level_check.csv"),
              ["wave", "primary_level_rank", "n_primary_regions", "n_other_level_regions",
               "sum_weighted_n_primary", "national_weighted_n", "ratio", "records_per_level_rank"], lv)

    # ---- independent second download (CSV format, fetched in separate API calls): compare every value ----
    chk = []
    for name, label in (("dhs_api_knowledge_national_2020plus_refetch.csv", "refetch_national_csv"),
                        ("dhs_api_knowledge_subnational_2020plus_refetch.csv", "refetch_subnational_csv"),
                        ("lane3_dhs_knowledge_national_2020plus.csv", "lane3_national_csv")):
        path = os.path.join(RAW, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8-sig", newline="") as f:
            second = {int(x["DataId"]): x for x in csv.DictReader(f)}
        n = same = 0
        for x in nat + sub:
            y = second.get(x["DataId"])
            if y is None:
                continue
            n += 1
            ok = (num(y["Value"]) == num(x["Value"]) and y["SurveyId"] == x["SurveyId"]
                  and y["IndicatorId"] == x["IndicatorId"] and int(y["CharacteristicId"]) == x["CharacteristicId"]
                  and int(y["DenominatorWeighted"]) == x["DenominatorWeighted"])
            same += ok
        chk.append([label, name, len(second), n, same, n - same])
    write_csv(os.path.join(HERE, "transcription", "second_download_check.csv"),
              ["check", "file", "records_in_file", "records_matched_by_DataId", "identical", "different"], chk)
    for c in chk:
        assert c[5] == 0, c

    # ---- items.yaml ----
    waves_by_item, units_by_item = defaultdict(set), Counter()
    for r in rows:
        waves_by_item[r["item_id"]].add(r["wave"])
        units_by_item[r["item_id"]] += 1
    L = ["# Item dictionary for dhs_knowledge_2020plus (generated by build.py; edit the ITEMS table there).",
         "# Knowledge items of the Demographic and Health Surveys (The DHS Program), surveys with fieldwork ending in",
         "# 2020 or later, from the DHS Indicator Data API. Categorical track: H is the share of women aged 15-49 per",
         "# answer (fertile period: seven categories; HIV items: correct / not_correct), T is the correct answer.",
         "# Wording verbatim from the DHS model woman's questionnaires (DHS-8, 14 Feb 2023; DHS-7, 17 Dec 2018);",
         "# country questionnaires are translated and can deviate.",
         "items:"]
    for it in ITEMS:
        L.append("  - item_id: %s" % it["item_id"])
        L.append("    dhs_indicators: [%s]" % ", ".join(yq(i) for i in it["indicators"]))
        for ph in ("DHS-8", "DHS-7"):
            if ph in it["wording"]:
                key = ph.lower().replace("-", "")
                L.append("    wording_%s: %s" % (key, yq(it["wording"][ph])))
                L.append("    question_number_%s: %s" % (key, yq(it["question_numbers"][ph])))
        L.append("    response_format: %s" % yq(it["response_format"]))
        L.append("    item_type: categorical")
        L.append("    scale: categorical")
        L.append("    transform: none")
        L.append("    truth_type: %s" % it["truth_flag"])
        L.append("    options: [%s]" % ", ".join(yq(o) for o in it["options"]))
        L.append("    truth_option: %s" % yq(it["truth_option"]))
        L.append("    truth_answer_text: %s" % yq(it["truth_answer_text"]))
        L.append("    truth_flag: %s" % it["truth_flag"])
        L.append("    include_in_main: true")
        L.append("    truth_source: %s" % yq(it["truth_source"]))
        L.append("    truth_note: %s" % yq(it["truth_note"]))
        L.append("    population: %s" % yq("women aged 15-49 (Jordan: ever-married women 15-49)"))
        L.append("    levels: %s" % yq(it["levels"]))
        L.append("    rows: %d" % units_by_item[it["item_id"]])
        L.append("    waves: [%s]" % ", ".join(yq(w) for w in sorted(waves_by_item[it["item_id"]])))
    with open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    # ---- report ----
    print("rows %d | countries %d | surveys %d | region units %d" % (
        len(rows), len({r["country_iso3"] for r in rows}), len({r["wave"] for r in rows}),
        len({(r["wave"], r["unit_id"]) for r in rows if r["unit_type"] == "region"})))
    for (item, ut), n in sorted(per_item.items(), key=lambda kv: (order[kv[0][0]], kv[0][1])):
        print("  %-32s %-8s %d" % (item, ut, n))
    print("region_set:", dict(Counter(r["region_set"] for r in rows if r["unit_type"] == "region"
                                      and r["item_id"] == "dhs_hiv_mtct_medicines")))
    print("cells not built (breastfeeding, DHS-8 surveys):", len(dropped))
    print("fertile period: majority option", dict(Counter(r["public_majority_option"] for r in rows
                                                          if r["item_id"] == "dhs_fertile_period")))
    for c in chk:
        print("second download %-24s matched %d identical %d different %d" % (c[0], c[3], c[4], c[5]))
    off = [l for l in lv if not 0.995 <= float(l[6]) <= 1.005]
    assert not off, off  # the primary regions of every survey partition the national sample
    print("surveys whose primary regions do not sum to the national n (ratio):",
          ", ".join("%s %s" % (l[0], l[6]) for l in off) or "none")


if __name__ == "__main__":
    main()
