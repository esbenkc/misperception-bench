#!/usr/bin/env python3
"""Build data/v2/kcl_mistaken_britain_2026 from the hand transcription below.

Pass 1 (this file): every number was typed from the `pdftotext -layout` text layer of the four
Mistaken Britain PDFs (page numbers are the printed slide numbers = PDF page numbers).
Pass 2: transcription/pass2_visual.csv, typed from rendered page images (pdftoppm) and from the
executive summaries (p.2 of each report), which restate the headline figures; the build compares
the two and refuses to write pairs.csv on any disagreement. A third, automatic check verifies that
every pass-1 value token appears in the `pdftotext -raw` text of the same page.

Run: python3 -I data/v2/kcl_mistaken_britain_2026/build_kcl.py
Writes pairs.csv, pairs_categorical.csv, transcription/pass1_textlayer.csv and prints validation.
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "v2", "kcl_mistaken_britain_2026")
SRC = "kcl_mistaken_britain_2026"
WAVE = "kcl_2026"
FW = ("2026-03-23", "2026-03-27")
FILES = {
    "crime": "wrongful-convictions-misperceptions-of-crime.pdf",
    "london": "london-has-fallen-misperceptions-of-the-uk-capital.pdf",
    "fair": "fair-shares.pdf",
    "undoc": "undocumented-claims.pdf",
}
N_SURVEY = {"crime": 1797, "crime_victim": 2164, "london": 2164, "fair": 1810, "undoc": 1827}
# Party bases are printed only in the fair-shares report (p.25).
PARTY_N_FAIR = {"Conservative": 222, "Labour": 260, "Lib Dem": 179, "Reform UK": 296, "Green": 298}
GROUP = {
    "Conservative": ("party_conservative", "Conservative supporters"),
    "Labour": ("party_labour", "Labour supporters"),
    "Lib Dem": ("party_libdem", "Liberal Democrat supporters"),
    "Reform UK": ("party_reform", "Reform UK supporters"),
    "Green": ("party_green", "Green supporters"),
    "Gen Z": ("gen_z", "Gen Z"),
    "Millennial": ("gen_millennial", "Millennials"),
    "Gen X": ("gen_x", "Gen X"),
    "Baby Boomer": ("gen_boomer", "Baby Boomers"),
    "Londoners": ("london_residents", "London residents"),
    "Split A": ("split_a", "Split sample A"),
    "Split B": ("split_b", "Split sample B"),
    "Ethnic minority respondents": ("resp_ethnic_minority", "Ethnic minority respondents"),
    "White respondents": ("resp_white", "White respondents"),
}
PARTIES = ["Conservative", "Labour", "Lib Dem", "Reform UK", "Green"]
GENS = ["Gen Z", "Millennial", "Gen X", "Baby Boomer"]
UNIT = {
    "GBR": ("country", "GBR", "United Kingdom"),
    "GB-LND": ("region", "GB-LND", "London"),
}

CSEW = "ONS, Personal crime prevalence (CSEW open data table), year 2025 Q3 (year ending September 2025), all people aged 16+"
MO = "Migration Observatory, Migrant convictions and prison populations"
CENSUS_LDN = "ONS Census 2021, City Intelligence release on Ethnicity, National Identity, Language and Religion (London)"
SAME = "same survey (KCL/YouGov 23-27 March 2026): share of respondents giving the answer"

# ---------------------------------------------------------------------------------------------
# Numeric items. rows: (unit label, value, n or None, page). Unit labels: GBR, GB-LND or a GROUP key.
# ---------------------------------------------------------------------------------------------
NUM = []


def num(item_id, report, wording, rows, t, t_source, t_year, t_flag, unit="GBR", stat="median",
        item_type="share", truth_type="official", dm="yes", dnote="", fmt="write-in 0-100", notes=""):
    NUM.append(dict(item_id=item_id, report=report, wording=wording, rows=rows, t=t, t_source=t_source,
                    t_year=t_year, t_flag=t_flag, unit=unit, stat=stat, item_type=item_type,
                    truth_type=truth_type, dm=dm, dnote=dnote, fmt=fmt, notes=notes))


def party(vals, page, n=None):
    return [(p, v, (n or {}).get(p), page) for p, v in zip(PARTIES, vals)]


def gens(vals, page):
    return [(g, v, None, page) for g, v in zip(GENS, vals)]


# --- Crime report (Wrongful convictions?) ---
num("crime_victim_share_ew", "crime",
    "What percentage of people in England and Wales do you think personally experienced a crime in the year between October 2024 and September 2025? We're including all types of crime except fraud, cyber-crimes and murder",
    [("GBR", 27, 2164, 6)] + party([25, 20, 20, 34, 20], 7),
    9.7, CSEW, 2025, "ons_csew_2025q3",
    dnote="question and truth are England and Wales; respondents are UK adults 18+ (n=2,164 for this question)")
num("unsafe_after_dark_gb", "crime",
    "What percentage of people in Great Britain do you think say they feel not very or not at all safe walking alone in their area after dark?",
    [("GBR", 60, 1797, 15)] + party([60, 55, 59, 75, 55], 15),
    39, SAME + " 'not very' or 'not at all' safe walking alone in their area after dark (p.15)", 2026, "same_survey",
    item_type="perception_gap", truth_type="same_survey",
    dnote="truth is the share of the same 1,797 respondents who say they feel unsafe")
HOM_W = "Thinking about people convicted of homicide in England and Wales between April 2021 and March 2024, what percentage of all those convicted do you think came from the following ethnic categories? Please provide your best estimate for each group."
HOM_T = "ONS, Homicide in England and Wales: year ending March 2024, Table 33 (convictions April 2021 to March 2024)"
num("homicide_convicted_white", "crime", HOM_W + " [White]",
    [("GBR", 45, 1797, 18), ("Split A", 50, 878, 17), ("Split B", 40, 919, 17)] + party([40, 60, 52, 30, 63], 18) + gens([58, 50, 50, 35], 19),
    64, HOM_T, 2024, "ons_homicide_ye2024_t33",
    dnote="split A (n=878) was shown the Census 2021 population shares, split B (n=919) was not; the UK figure and the party/generation medians are combined across both halves (p.18 note)",
    notes="per-group write-in; the report prints the combined median on p.18-19 and the split-sample medians on p.17")
num("homicide_convicted_ethnic_minority", "crime", HOM_W + " [all ethnic minority categories combined: Asian, Black, Mixed, Other]",
    [("GBR", 55, 1797, 18)] + party([60, 40, 48, 70, 37], 18) + gens([42, 50, 50, 65], 19),
    35, HOM_T + "; 35 = 100 minus the White share as printed on p.18 (Asian 9 + Black 20 + Mixed 4 + Other 2)", 2024, "ons_homicide_ye2024_t33",
    dm="approximate", dnote="H is the report's combined 'ethnic minorities' median (p.18-19), not a question asked as such; T is the complement of the White share as the report prints it",
    notes="derived item: the report combines the four non-White write-ins")
for grp, a, b, t in [("asian", 10, 10, 9), ("black", 15, 20, 20), ("mixed", 10, 10, 4), ("other", 5, 5, 2)]:
    label = {"asian": "Asian, Asian British or Asian Welsh", "black": "Black, Black British, Black Welsh, Caribbean or African",
             "mixed": "Mixed or Multiple ethnic groups", "other": "Other ethnic group"}[grp]
    num(f"homicide_convicted_{grp}", "crime", HOM_W + f" [{label}]",
        [("Split A", a, 878, 17), ("Split B", b, 919, 17)],
        t, HOM_T, 2024, "ons_homicide_ye2024_t33",
        dnote="no combined national median printed for this group: only the split-sample medians on p.17 (A with Census shares shown, B without)",
        notes="group-level rows only (split samples); no country row")
num("prison_foreign_nationals_ew", "crime",
    "What percentage of the prison population in England and Wales do you think were foreign nationals as of 2025?",
    [("GBR", 25, 1797, 20)] + party([30, 15, 20, 35, 15], 21),
    12, MO, 2025, "migration_observatory_2025")
num("sexual_offences_foreign_nationals_ew", "crime",
    "In the 10 years between 2013/14 and 2023/24, the annual number of sexual offences in England and Wales recorded by the police increased from 64,000 to 189,000. In 2024, what percentage of people cautioned for or convicted of sexual offences in England and Wales do you think were foreign nationals – that is, people who are not British citizens?",
    [("GBR", 30, 1797, 20)] + party([30, 20, 20, 50, 12], 21),
    15, MO, 2024, "migration_observatory_2024")

# --- London report (London has fallen?) ---
num("london_crime_victim_share", "london",
    "What percentage of people living in London do you think personally experienced a crime in the year between October 2024 and September 2025? We're including all types of crime except fraud, cyber-crimes and murder.",
    [("GB-LND", 30, 2164, 7), ("Londoners", 25, 563, 7)] + party([30, 22, 25, 40, 25], 8),
    12.2, "ONS, Personal crime prevalence (CSEW open data table, 23 April 2026), row 54,819: year 2025 Q3, Characteristic = London, all people aged 16+", 2025, "ons_csew_2025q3_london",
    unit="GB-LND", dnote="quantity is about London; respondents are UK adults 18+ (563 Londoners)")
num("london_unsafe_after_dark", "london",
    "What percentage of Londoners do you think say that they feel either not very or not at all safe walking on the street after dark in their area?",
    [("GB-LND", 60, 2164, 19), ("Londoners", 50, 563, 19)] + party([60, 45, 50, 70, 50], 20),
    37, "companion KCL/YouGov survey of the same series (23-27 March 2026, n=1,797 UK adults including 219 living in London): share of the 219 London residents saying not very or not at all safe", 2026, "same_series_survey",
    unit="GB-LND", item_type="perception_gap", truth_type="same_survey",
    dm="approximate", dnote="truth measured in the companion questionnaire of the same fieldwork window, not among these 2,164 respondents; base 219 Londoners")
LREL = "And what percentage of people living in London at the time of the 2021 Census identified as…?"
num("london_christian_share", "london", LREL + " [Christian]",
    [("GB-LND", 40, 2164, 23), ("Londoners", 40, 563, 23)] + party([40, 40, 40, 35, 35], 24),
    41, CENSUS_LDN, 2021, "ons_census_2021", unit="GB-LND")
num("london_muslim_share", "london", LREL + " [Muslim]",
    [("GB-LND", 35, 2164, 23), ("Londoners", 30, 563, 23)] + party([40, 25, 30, 50, 25], 24),
    15, CENSUS_LDN, 2021, "ons_census_2021", unit="GB-LND")
num("london_born_abroad_share", "london",
    "If you had to guess, what percentage of the London population were born abroad, as of 2021? Choose between 0-100%",
    [("GB-LND", 40, None, 26), ("Londoners", 35, None, 26)] + party([40, 30, 30, 50, 30], 27),
    41, "House of Commons Library, SN06077 p.2 (Census 2021 foreign-born share of London)", 2021, "hoc_library_sn06077",
    unit="GB-LND", dnote="split sample A (unanchored wording); split n not printed, overall base 2,164 incl. 563 Londoners")
num("london_born_abroad_share_anchored", "london",
    "There are about 9 million people living in London. For reference, 20% would be one out of every five or about 1.8 million people (approximately the number of people who live in Bristol and Birmingham combined). If you had to guess, what percentage of the London population were born abroad, as of 2021? Choose between 0-100%",
    [("GB-LND", 35, None, 26), ("Londoners", 30, None, 26)] + party([35, 30, 33, 45, 25], 27),
    41, "House of Commons Library, SN06077 p.2 (Census 2021 foreign-born share of London)", 2021, "hoc_library_sn06077",
    unit="GB-LND", dnote="split sample B (anchored wording); split n not printed")
LETH = "What percentage of people living in London at the time of the 2021 Census identified as…?"
for grp, lab, pub, lon, pv, t in [
        ("white_british", "White British", 40, 45, [40, 50, 43, 33, 50], 37),
        ("white_other", "White other (e.g. Irish)", 15, 15, [15, 11, 15, 10, 15], 17),
        ("black", "Black", 25, 20, [20, 20, 20, 30, 20], 14),
        ("asian", "Asian (e.g. Chinese / Indian / Pakistani)", 20, 20, [20, 20, 20, 30, 20], 21)]:
    num(f"london_{grp}_share", "london", LETH + f" [{lab}]",
        [("GB-LND", pub, 2164, 28), ("Londoners", lon, 563, 28)] + party(pv, 29),
        t, CENSUS_LDN, 2021, "ons_census_2021", unit="GB-LND")
num("london_leave_within_5_years", "london",
    "When asked in 2023, what percentage of Londoners said that they probably will NOT still be living in London in five years’ time? Write in 1-100?",
    [("GB-LND", 30, 2164, 39)],
    24, "Mile End Institute, Commentary on life in London (Feb 2024): 2023 survey of Londoners", 2023, "mile_end_institute_2023",
    unit="GB-LND", fmt="write-in 1-100", dnote="truth is a published survey statistic (Mile End Institute), not an administrative figure; the question names the year and source")

# --- Fair shares (race, religion, representation) ---
ETH_W = "According to the latest Census data, what percentage of the UK population identify with the following ethnic categories? Your answers must add up to 100%"
ETH_T = "ONS, Census-based statistics UK: 2021 (Nov 2022), Table 6; percentages are the report authors' calculations"
ETH_GROUPS = ["Ethnic minority respondents", "White respondents", "Lib Dem", "Labour", "Green", "Reform UK", "Conservative"]
for grp, nat, vals, t in [
        ("white", 55.4, [56.4, 55.5, 59.8, 59.7, 60.7, 52.7, 53.4], 83),
        ("asian", 14.8, [15.8, 14.6, 13.2, 13.4, 12.2, 17.1, 16.9], 8.6),
        ("black", 14.0, [12.4, 14.2, 12.4, 11.9, 12.2, 15.2, 14.9], 3.7),
        ("mixed", 10.3, [9.8, 10.4, 9.5, 10.6, 9.7, 9.9, 9.6], 2.7),
        ("other", 5.5, [5.6, 5.3, 5.1, 4.4, 5.2, 5.1, 5.2], 2)]:
    num(f"uk_ethnic_{grp}_share", "fair", ETH_W + f" [{grp.capitalize()}]",
        [("GBR", nat, 1810, 7)] + [(g, v, PARTY_N_FAIR.get(g), 8) for g, v in zip(ETH_GROUPS, vals)],
        t, ETH_T, 2021, "ons_census_2021_uk", stat="mean", fmt="write-in per group, constrained to sum to 100",
        notes="means, not medians: the report uses means here because answers had to sum to 100 (p.7 note)")
num("uk_ethnic_minority_share", "fair", ETH_W + " [all categories other than White, combined]",
    [("GBR", 44.6, 1810, 7)],
    17, ETH_T, 2021, "ons_census_2021_uk", stat="mean", fmt="write-in per group, constrained to sum to 100",
    dm="approximate", dnote="derived: the report states the mean guess for the non-White categories combined is 44.6% (p.7 text) against the Census 17%",
    notes="derived item printed in the report text; group rows not printed for the combined figure")
num("mps_ethnic_minority_share", "fair",
    "What percentage of UK MPs do you think are from ethnic minority backgrounds? Write in 0-100",
    [("GBR", 15, 1810, 11)],
    14, "House of Commons Library, Ethnic diversity in politics and public life (CBP-01156, updated Oct 2025)", 2025, "hoc_library_cbp01156")
num("muslim_share_ew", "fair",
    "According to the 2021 Census of England and Wales, what percentage of people do you think identify as Muslim? Write in 0-100",
    [("GBR", 20, 918, 13)] + party([30, 15, 20, 20, 15], 14),
    6.5, "ONS, Religion, England and Wales: Census 2021 (Nov 2022), Table TS030", 2021, "ons_census_2021_ts030",
    dnote="split sample A (n=918) answered this write-in; split B (n=892) got a 'which would surprise you more' item (see unverified.csv); party bases are for the full 1,810 and are not printed for the split")
num("christian_share_ew", "fair",
    "According to the 2021 Census of England and Wales, what percentage of people do you think identify as Christian? Write in 0-100",
    [("GBR", 40, 1810, 19)] + party([45, 43, 40, 40, 40], 19, PARTY_N_FAIR),
    46, "ONS, Religion, England and Wales: Census 2021 (Nov 2022), Table TS030", 2021, "ons_census_2021_ts030")
num("negative_towards_muslims_gb", "fair",
    "What percentage of people in Britain do you think say they feel very or fairly negative towards Muslims? Write in 0-100",
    [("GBR", 37, 1810, 17)] + party([40, 30, 30, 50, 30], 18, PARTY_N_FAIR),
    32, SAME + " 'very' or 'somewhat' negative towards Muslims (p.17 note)", 2026, "same_survey",
    item_type="perception_gap", truth_type="same_survey",
    dnote="estimate stem says 'very or fairly negative'; the reality note says 'very or somewhat negative' (same survey, n=1,810)")

# --- Undocumented claims (immigration) ---
num("uk_immigrant_share", "undoc",
    "In your opinion, what percentage of the total UK population are immigrants – that is, people who were born outside of the UK? You can answer any number between 0 and 100",
    [("GBR", 18, 935, 13)],
    18.9, "Migration Observatory, Migrants in the UK: an overview (foreign-born share, 2024)", 2024, "migration_observatory_2024",
    dnote="split sample A (n=935); split B (n=892) gave a lowest-highest range (median 10 to 25), not a point estimate")
BIRTHS_T = "ONS, Births by parents' country of birth, England and Wales: 2024 (May 2026), Table 4"
num("births_foreign_born_parent_ew_bands_30_70", "undoc",
    "In 2024, what percentage of new births in England and Wales do you think were to parents where either one or both parents were born outside the UK? [bands: Less than 30% / 30% / 40% / 50% / 60% / 70% / More than 70% / Don't know]",
    [("GBR", 30, 937, 14)],
    39.5, BIRTHS_T, 2024, "ons_births_2024_t4", fmt="banded (7 bands + don't know); median of band labels excluding don't knows",
    dnote="split sample A; banded answer so the median is a band label; don't know 7% excluded from the median")
num("births_foreign_born_parent_ew_bands_10_50", "undoc",
    "In 2024, what percentage of new births in England and Wales do you think were to parents where either one or both parents were born outside the UK? [bands: Less than 10% / 10% / 20% / 30% / 40% / 50% / More than 50% / Don't know]",
    [("GBR", 20, 890, 14)],
    39.5, BIRTHS_T, 2024, "ons_births_2024_t4", fmt="banded (7 bands + don't know); median of band labels excluding don't knows",
    dnote="split sample B; don't know 8% excluded from the median")
num("want_immigration_reduced_a_lot_gb", "undoc",
    "Surveys ask people whether they think the number of immigrants coming to Britain should be reduced. What percentage of British adults do you think say it should be reduced by a lot?",
    [("GBR", 60, 1827, 20)] + party([67, 50, 50, 80, 50], 20),
    43, SAME + " that immigration should be reduced a lot (p.20 note)", 2026, "same_survey",
    item_type="perception_gap", truth_type="same_survey",
    dnote="in-group shares saying 'reduced a lot' (p.21): Reform UK 85, Conservative 57, Lib Dem 24, Labour 19, Green 10; the group rows keep the whole-sample truth of 43 because the question asks about British adults")
SH_T = "Ministry of Housing, Communities and Local Government, Social housing lettings in England, tenants: April 2023 to March 2024 (Dec 2024, updated Feb 2025)"
num("social_housing_lettings_non_uk_lead_eng", "undoc",
    "What percentage of all new social housing lettings in 2023/24 do you think went to households where the lead tenant is NOT a UK national?",
    [("GBR", 30, 1827, 27)] + party([30, 20, 20, 45, 16], 28),
    13, SH_T, 2024, "mhclg_lettings_2023_24", dnote="truth is England only (source note); question does not name a nation")
num("social_housing_lettings_refugee_lead_eng", "undoc",
    "And what percentage of all new social housing lettings in 2023/24 do you think went to a household where the lead tenant was a refugee?",
    [("GBR", 20, 1827, 27)] + party([25, 10, 10, 35, 10], 28),
    2, SH_T, 2024, "mhclg_lettings_2023_24", dnote="truth is England only (source note)")
REASON_W = "Thinking about all the people who immigrated to the UK in the year ending June 2025, what percentage of the total do you think each of the following groups made up? Please provide your best estimate for each group. Your answers should add up to 100%"
REASON_T = "ONS, Long-term international immigration, emigration and net migration flows, provisional: year ending June 2025"
REASON_PARTIES = ["Reform UK", "Conservative", "Lib Dem", "Labour", "Green"]
for grp, lab, nat, vals, t in [
        ("asylum", "Asylum seekers, refugees and humanitarian pathways", 31, [41, 34, 24, 22, 22], 20),
        ("family", "Immigrants joining family members", 21, [22, 22, 20, 21, 21], 9),
        ("students", "Students and their dependants", 21, [18, 20, 24, 24, 25], 43),
        ("workers", "Workers and their dependants", 26, [19, 24, 32, 33, 32], 27)]:
    num(f"immigrants_by_reason_{grp}", "undoc", REASON_W + f" [{lab}]",
        [("GBR", nat, 1827, 32)] + [(p, v, None, 33) for p, v in zip(REASON_PARTIES, vals)],
        t, REASON_T, 2025, "ons_ltim_ye_jun_2025", stat="mean", fmt="write-in per group, constrained to sum to 100",
        notes="means (p.32 note: 'Mean guesses used so that shares sum to 100%')")

# ---------------------------------------------------------------------------------------------
# Categorical items. dist = {option: pct} for the national row; groups = [(label, dist, dk, n, page)].
# ---------------------------------------------------------------------------------------------
CAT = []


def cat(item_id, report, page, wording, options, dist, truth, truth_source, truth_note="", dk=None, n=None,
        unit="GBR", groups=(), fw=FW, dk_offered=True):
    CAT.append(dict(item_id=item_id, report=report, page=page, wording=wording, options=options, dist=dist,
                    truth=truth, truth_source=truth_source, truth_note=truth_note, dk=dk, n=n, unit=unit,
                    groups=list(groups), fw=fw, dk_offered=dk_offered))


CT_W = "What do you think happened to rates of the following crimes between 2010 and 2025 in England and Wales?"
CT_OPTS = ["Increased by more than 70%", "Increased by around 70%", "Increased by around 50%", "Increased by around 20%",
           "Stayed the same", "Decreased"]
CT_NOTE = "'Decreased' is the report's collapse of four options (decreased by more than 70% / around 70% / around 50% / around 20%); the residual to 100 (10-13 points) is not printed and is presumably don't know"
for grp, lab, vals, truth, tsrc, tnote in [
        ("shoplifting", "Shoplifting", [34, 16, 19, 15, 4, 2], "Increased by around 70%", "ONS, Crime in England and Wales: Appendix tables (Table A5a); percentage change is the authors' calculation", "reality printed: increased by around 70%"),
        ("mobile_phone_theft", "Mobile phone theft", [31, 16, 21, 15, 5, 1], "Decreased", "ONS, Property crime tables (Table 13)", "reality printed: decreased by around 70%"),
        ("vehicle_theft", "Vehicle-related theft", [11, 10, 17, 24, 19, 7], "Decreased", "Crime Survey for England and Wales bulletin, year ending December 2025 (Figure 6)", "reality printed: decreased by around 50%"),
        ("burglary", "Domestic burglary", [8, 7, 16, 25, 21, 11], "Decreased", "Crime Survey for England and Wales bulletin, year ending December 2025 (Figure 6)", "reality printed: decreased by around 50%"),
        ("murder", "Murder", [5, 3, 8, 21, 32, 18], "Decreased", "Home Office, Homicide in England and Wales appendix tables, 2025 (Table 2)", "reality printed: decreased by around 20%")]:
    cat(f"crime_trend_2010_2025_{grp}", "crime", 9, CT_W + f" [{lab}]", CT_OPTS + ["Don't know"], dict(zip(CT_OPTS, vals)),
        truth, tsrc, tnote + "; " + CT_NOTE, n=1797)

POL_W = "What do you think happened to the number of police officers in England and Wales between 2018 and 2025?"
POL_OPTS = ["Increased by more than 20%", "Increased by 20%", "Increased by 5%", "Stayed the same", "Decreased by 5%", "Decreased by 20%", "Decreased by more than 20%"]
POL_T = "Institute for Government, Figure CJS 2.6, Police officers 2006/07-2024/25; percentage change is the authors' calculation (rose around 20%)"


def pol(vals):
    return {o: v for o, v in zip(POL_OPTS, vals) if v is not None}


cat("police_officers_change_2018_2025_ew", "crime", 24, POL_W, POL_OPTS + ["Don't know"], pol([2, 4, 12, 7, 22, 29, 12]),
    "Increased by 20%", POL_T, "residual to 100 (12 points) not printed, presumably don't know; in group rows a segment too small to label is omitted from pct_per_option (noted per row)", n=1797,
    groups=[("Green", pol([1, 8, 14, 7, 23, 27, 8]), None, None, 25, ""),
            ("Labour", pol([1, 5, 14, 6, 22, 29, 12]), None, None, 25, ""),
            ("Lib Dem", pol([2, 3, 14, 10, 21, 29, 10]), None, None, 25, ""),
            ("Conservative", pol([None, 3, 14, 8, 23, 34, 9]), None, None, 25, "'Increased by more than 20%' segment unlabelled (too small to print)"),
            ("Reform UK", pol([1, None, 10, 6, 23, 33, 18]), None, None, 25, "'Increased by 20%' segment unlabelled (too small to print)"),
            ("Gen Z", pol([2, 9, 17, 10, 21, 17, 4]), None, None, 26, ""),
            ("Millennial", pol([3, 5, 10, 7, 22, 28, 10]), None, None, 26, ""),
            ("Gen X", pol([None, 2, 10, 7, 22, 31, 15]), None, None, 26, "'Increased by more than 20%' segment unlabelled (too small to print)"),
            ("Baby Boomer", pol([1, 1, 12, 5, 22, 35, 17]), None, None, 26, "")])

cat("terrorism_deadliest_decade_uk_rank_first", "crime", 28,
    "Please rank the below 10-year periods in order of which you think had the highest number of deaths caused by terrorism in the UK. Rank the decade with highest number of deaths first and the decade with the lowest number last [share ranking each decade first]",
    ["1971–1980", "1981–1990", "1991–2000", "2001–2010", "2011–2020"],
    {"1971–1980": 27, "1981–1990": 13, "1991–2000": 5, "2001–2010": 20, "2011–2020": 18},
    "1971–1980", "START, Global Terrorism Database 1970-2020 (authors' calculation): deaths 1,827 / 1,070 / 360 / 76 / 73",
    "ranking item stored as the share ranking each decade first; residual 17 points not printed (not ranked / don't know)", n=1797, dk_offered=False)

HE_W = "Rank these ethnic groups in order of who you think has the highest percentage with a higher education qualification, according to the 2021 Census in England. By higher education qualification we mean a university degree, HNC/HND, or NVQ Level 4+. Put the group with the HIGHEST percentage first and the LOWEST percentage last. [share ranking each group first]"
cat("he_qualification_highest_ethnic_group_rank_first", "fair", 9, HE_W,
    ["White British", "Chinese", "Indian", "Pakistani", "Black African", "Bangladeshi", "Black Caribbean"],
    {"White British": 39, "Chinese": 26, "Indian": 18, "Pakistani": 3, "Black African": 1, "Bangladeshi": 1, "Black Caribbean": 0},
    "Chinese", "ONS, Census 2021 England, highest qualification of population aged 16+ by ethnicity (summary Mar 2023): Chinese 56, Indian 52, Black African 49, Black Caribbean 34, Pakistani 32, White British 31, Bangladeshi 29",
    "Black Caribbean printed as '*' (less than 0.5%), stored as 0; residual 12 points not printed", n=1810, dk_offered=False)

TV_W = "This question is about the people you see on screen in original UK TV programmes. In 2022/23, do you think each of the following groups were overrepresented, underrepresented, or neither, relative to their actual share of the UK population in terms of how many programmes they appear on?"
TV_OPTS = ["Are overrepresented relative to their share of the UK population", "Neither", "Are underrepresented relative to their share of the UK population"]
TV_T = "Creative Diversity Network, Diamond: The Seventh Cut (Sep 2024), on-screen contributions Aug 2022-Jul 2023, with CDN population benchmarks"
for grp, lab, vals, truth, note, page in [
        ("disabilities", "People with disabilities", [13, 25, 52], TV_OPTS[2], "8.7% of contributions vs 24.9% of the population (APS)", 21),
        ("lgb", "People who are gay, bisexual or other non-heterosexual", [41, 24, 23], TV_OPTS[0], "17.1% vs 4.5% (ONS Sexual orientation, UK: 2023)", 21),
        ("over_50", "People over 50", [9, 35, 44], TV_OPTS[2], "27.3% vs 38% (ONS mid-2023 estimates)", 22),
        ("in_20s", "People in their 20s", [26, 41, 19], TV_OPTS[0], "21.9% vs 12%", 22),
        ("ethnic_minorities", "People from ethnic minorities", [37, 26, 28], TV_OPTS[0], "slightly overrepresented: 23.5% vs 17% (Census 2021)", 23),
        ("white", "White people", [23, 39, 29], TV_OPTS[2], "slightly underrepresented: 76.5% vs 83%", 23),
        ("men", "Men", [32, 46, 12], TV_OPTS[1], "48.8% vs 49.0%", 24),
        ("women", "Women", [11, 48, 30], TV_OPTS[1], "50.4% vs 51.0%", 24)]:
    cat(f"tv_representation_{grp}", "fair", page, TV_W + f" [{lab}]", TV_OPTS + ["Don't know"], dict(zip(TV_OPTS, vals)),
        truth, TV_T, note + "; residual to 100 not printed (don't know)", n=1810)

LCT_W = "Thinking about London only, do you think the number of recorded incidents of the following types of crime increased, decreased or stayed about the same between the year ending March 2019 and the year ending March 2025?"
LCT_OPTS = ["Increased", "Stayed the same", "Decreased"]
LCT_T = "MPS Monthly Crime Dashboard Data, FY2018-19 vs FY2024-25, authors' calculation"


def lct(vals):  # vals in printed order: increased, stayed, dk, decreased
    return {"Increased": vals[0], "Stayed the same": vals[1], "Decreased": vals[3]}, vals[2]


for grp, lab, nat, lon, truth, note, pg in [
        ("shoplifting", "Shoplifting", [79, 11, 7, 3], [77, 13, 5, 4], "Increased", "increased by 115%", ()),
        ("theft_from_person", "Theft from the person", [71, 17, 8, 4], [68, 20, 6, 7], "Increased", "increased by 123%", ()),
        ("total_crime", "Total crime", [62, 19, 7, 12], [46, 24, 5, 25], "Decreased", "decreased by 1.4%", ()),
        ("sexual_offences", "Sexual offences", [58, 26, 10, 5], [45, 35, 12, 8], "Increased", "increased by 28%", ()),
        ("violence_against_person", "Violence against the person", [58, 25, 8, 9], [40, 33, 8, 19], "Increased", "increased by 9%", ()),
        ("murder", "Murder", [40, 32, 11, 18], [24, 32, 9, 35], "Decreased", "decreased by 15%",
         [("Reform UK", [60, 26, 9, 4]), ("Conservative", [47, 32, 14, 8]), ("Lib Dem", [29, 40, 24, 7]), ("Green", [27, 32, 30, 10]), ("Labour", [24, 34, 33, 9])])]:
    d, dk = lct(nat)
    ld, ldk = lct(lon)
    groups = [("Londoners", ld, ldk, 563, 13, "")] + [(p, lct(v)[0], lct(v)[1], None, 14, "") for p, v in pg]
    cat(f"london_crime_trend_2019_2025_{grp}", "london", 12, LCT_W + f" [{lab}]", LCT_OPTS[:2] + ["Don't know", "Decreased"], d,
        truth, LCT_T, "reality printed: " + note, dk=dk, n=2164, unit="GB-LND", groups=groups)

cat("london_receives_more_public_spending_tf", "london", 41,
    "To the best of your knowledge, are the following statements about London true or false? [London receives more in public spending than other regions of the UK]",
    ["True", "False", "Don't know"], {"True": 69, "False": 7}, "True",
    "House of Commons Library, Public spending by country and region; London's contribution to the national economy (2022/23: £172.8bn public spending)", "", dk=25, n=2164, unit="GB-LND",
    groups=[("Londoners", {"True": 58, "False": 17}, 25, 563, 41, "")])
cat("london_pays_more_tax_than_receives_tf", "london", 41,
    "To the best of your knowledge, are the following statements about London true or false? [London pays more in taxes than it receives back in public spending]",
    ["True", "False", "Don't know"], {"True": 30, "False": 23}, "True",
    "House of Commons Library: 2022/23 London raised £216.4bn and received £172.8bn, a £43.6bn net fiscal surplus", "", dk=47, n=2164, unit="GB-LND",
    groups=[("Londoners", {"True": 54, "False": 8}, 38, 563, 41, "")])
cat("london_air_quality_no2_since_2016", "london", 36,
    "Nitrogen dioxide (NO2) is a pollutant that damages cells in the lungs and increases people’s risk of developing respiratory infections. Its main cause is the combustion of fossil fuels, for example in vehicles and industrial processes. According to official analysis, do you think London’s air quality on NO2 levels has got better, got worse or stayed about the same since 2016?",
    ["Got better", "Stayed about the same", "Got worse", "Don't know"], {"Got better": 32, "Stayed about the same": 27, "Got worse": 28}, "Got better",
    "London Assembly, Air Quality London 2016-2023: annual average roadside NO2 fell 49% between 2016 and 2023", "", dk=13, n=2164, unit="GB-LND",
    groups=[("Londoners", {"Got better": 42, "Stayed about the same": 26, "Got worse": 20}, 12, 563, 36, "")])

REG_W = "Which of the following regions in the UK do you think had the highest number of the following crimes per thousand people, in the year ending September 2025? [first choice]"
REG_T = "Police Force Area Data Tables, September 2025 edition, Table P3 (offences per 1,000 people)"
REG_NOTE = "rebased to exclude respondents choosing Scotland or Northern Ireland (base c. 2,056-2,099); residual not printed"
cat("london_region_highest_violent_crime", "london", 10, REG_W + " [Violent crimes]",
    ["London", "West Midlands", "North West", "North East", "South East", "Yorkshire and the Humber", "East Midlands", "East of England", "South West", "Wales"],
    {"London": 50, "West Midlands": 7, "North West": 4, "North East": 3, "South East": 3, "Yorkshire and the Humber": 2, "East Midlands": 2, "East of England": 1, "South West": 1, "Wales": 1},
    "Yorkshire and the Humber", REG_T + ": Yorkshire and the Humber 39.8, North West 37.2, North East 35.3, Wales 33.4, West Midlands 33.1, South West 30.1, East Midlands 29.7, South East 27.9, East of England 27.0, London 26.7", REG_NOTE, dk_offered=False)
cat("london_region_highest_sexual_offences", "london", 10, REG_W + " [Sexual offences]",
    ["London", "West Midlands", "North West", "Yorkshire and the Humber", "North East", "East Midlands", "South East", "East of England", "South West", "Wales"],
    {"London": 37, "West Midlands": 9, "North West": 5, "Yorkshire and the Humber": 5, "North East": 4, "East Midlands": 4, "South East": 3, "East of England": 2, "South West": 1, "Wales": 1},
    "North East", REG_T + ": North East 4.1, Yorkshire and the Humber 3.9, North West 3.7, South West 3.6, West Midlands 3.5, East Midlands 3.5, Wales 3.5, London 3.1, South East 3.1, East of England 3.1", REG_NOTE, dk_offered=False)
cat("london_region_highest_shoplifting", "london", 11, REG_W + " [Shoplifting]",
    ["London", "North East", "North West", "West Midlands", "East Midlands", "South East", "Yorkshire and the Humber", "East of England", "Wales", "South West"],
    {"London": 41, "North East": 6, "North West": 6, "West Midlands": 5, "East Midlands": 4, "South East": 4, "Yorkshire and the Humber": 3, "East of England": 3, "Wales": 2, "South West": 1},
    "North East", REG_T + ": North East 11.9, London 10.5, Yorkshire and the Humber 8.8, East Midlands 8.7, West Midlands 8.5, South East 8.2, East of England 7.3, Wales 7.2, South West 7.2, North West 6.1", REG_NOTE, dk_offered=False)
cat("london_region_highest_theft_from_person", "london", 11, REG_W + " [Thefts from person]",
    ["London", "West Midlands", "North East", "North West", "South East", "Yorkshire and the Humber", "East Midlands", "East of England", "South West", "Wales"],
    {"London": 55, "West Midlands": 4, "North East": 3, "North West": 3, "South East": 3, "Yorkshire and the Humber": 2, "East Midlands": 2, "East of England": 2, "South West": 1, "Wales": 1},
    "London", REG_T + ": London 10.6, North West 0.8, Yorkshire and the Humber 0.7, South East 0.6, East of England 0.6, West Midlands 0.5, North East 0.5, East Midlands 0.5, South West 0.4, Wales 0.4", REG_NOTE, dk_offered=False)

cat("refugees_per_10000_highest_uk_region_first_choice", "london", 32,
    "Which of the following regions of the UK do you think has the highest [and second highest] proportion of refugees and asylum seekers living there, per 10,000 residents? This includes those who entered the UK via the official pathways for Ukrainians and Afghans, as well as those who entered the UK via unauthorised channels (such as small boats). [first choice]",
    ["London", "South East", "West Midlands", "East Midlands", "North East", "North West", "Yorkshire and the Humber", "East of England", "Scotland", "South West", "Wales", "Northern Ireland"],
    {"London": 43, "South East": 16, "West Midlands": 9, "East Midlands": 5, "North East": 3, "North West": 3, "Yorkshire and the Humber": 3, "East of England": 3, "Scotland": 2, "South West": 2, "Wales": 1, "Northern Ireland": 1},
    "Scotland", "Migration Observatory: refugees and asylum seekers per 10,000 residents, Scotland 7.0, London 5.5, North East 4.8, North West 4.2, Wales 4.2, West Midlands 4.1, South East 3.9, Yorkshire 3.9, South West 3.6, East of England 3.4, Northern Ireland 3.3, East Midlands 3.2",
    "asked in the immigration survey (n=1,827) and printed in the London report; residual not printed", n=1827, dk_offered=False)
cat("worlds_best_cities_2025_rank_first", "london", 34,
    "A global consultancy releases a “World’s Best Cities” report every year, based on data related to liveability, “lovability” and prosperity. Rank the following cities as you think they appeared in the most recent report, with the highest-ranked city first and the lowest-ranked city last. [share ranking each city highest]",
    ["Singapore", "Sydney", "Dubai", "Tokyo", "London", "Paris", "Berlin", "New York"],
    {"Singapore": 21, "Sydney": 18, "Dubai": 16, "Tokyo": 15, "London": 6, "Paris": 5, "Berlin": 3, "New York": 3},
    "London", "World's Best Cities 2025 (Resonance): actual ranks London 1, New York 2, Dubai 3, Paris 4, Singapore 5, Tokyo 6, Berlin 7, Sydney 8",
    "ranking item stored as the share ranking each city first; residual not printed", n=2164, unit="GB-LND", dk_offered=False,
    groups=[("Londoners", {"Singapore": 25, "Sydney": 21, "London": 12, "Dubai": 11, "Tokyo": 11, "Paris": 5, "Berlin": 3, "New York": 2}, None, 563, 35, "")])
cat("no2_most_polluted_city_2021_rank_first", "london", 37,
    "Please rank the following cities in order of which you think was found to have the highest NO2 pollution in 2021. Put the most polluted city first and the least polluted last [share ranking each city most polluted]",
    ["London", "Budapest (Hungary)", "Newcastle", "Berlin (Germany)", "Edinburgh", "Stockholm (Sweden)"],
    {"London": 46, "Budapest (Hungary)": 21, "Newcastle": 10, "Berlin (Germany)": 7, "Edinburgh": 2, "Stockholm (Sweden)": 2},
    "Newcastle", "Airly, 'Airly reveals where the most polluted air in Europe is' and European Environment Agency City Trend Viewer: actual ranks Newcastle 1, Edinburgh 2, London 3, Budapest 4, Berlin 5, Stockholm 6",
    "ranking item stored as the share ranking each city first; residual not printed", n=2164, unit="GB-LND", dk_offered=False,
    groups=[("Londoners", {"London": 39, "Budapest (Hungary)": 28, "Newcastle": 10, "Berlin (Germany)": 7, "Edinburgh": 2, "Stockholm (Sweden)": 2}, None, 563, 37, "")])
PH_OPTS = ["Less than 60,000", "60,000", "80,000", "90,000", "120,000", "150,000", "More than 150,000"]
cat("london_mobile_phone_thefts_2024_closest", "london", 18,
    "According to the Metropolitan Police, there were approximately 90,000 mobile phone thefts in London in 2019. Which number is closest to the number of mobile phone thefts you think happened in London in 2024?",
    PH_OPTS, dict(zip(PH_OPTS, [3, 6, 7, 6, 32, 17, 21])), "120,000",
    "Metropolitan Police FOI (Jun 2025), Thefts of mobile phone January 2019 to March 2025: 117,211 thefts in 2024", "residual to 100 not printed", n=2164, unit="GB-LND", dk_offered=False,
    groups=[("Londoners", dict(zip(PH_OPTS, [4, 6, 8, 8, 34, 13, 20])), None, 563, 18, "")])
PINT_OPTS = ["Less than £4.80", "£4.80", "£5.10", "£6.10", "£6.80", "£7.10", "£7.80", "£8.10", "More than £8.10"]
cat("london_pint_price_may_2025_closest", "london", 38,
    "What do you think was the average price of a pint of beer in London in May 2025?",
    PINT_OPTS, dict(zip(PINT_OPTS, [1, 3, 9, 15, 18, 15, 13, 8, 7])), "£6.10",
    "Morning Advertiser, 'MA data shows average pint price in pubs now' (May 2025)", "residual to 100 not printed", n=2164, unit="GB-LND", dk_offered=False,
    groups=[("Londoners", dict(zip(PINT_OPTS, [1, 5, 18, 20, 18, 12, 7, 3, 2])), None, 563, 38, "")])

SHB_OPTS = ["Less than 8%", "8%", "28%", "48%", "68%", "88%", "More than 88%"]
cat("london_social_housing_lead_tenant_born_abroad_closest", "london", 30,
    "What percentage of social housing in London has a lead tenant who was born outside the UK, according to the 2021 Census?",
    SHB_OPTS, dict(zip(SHB_OPTS, [4, 10, 23, 24, 20, 4, 5])), "48%",
    "Census 2021, cited by London Assembly, Social Housing Provision to Immigrants (Jan 2026): 48%", "residual 10 points not printed (don't know, 11% on p.31); p.31 collapses the bands for Londoners and parties and is not built", n=2164, unit="GB-LND", dk_offered=False)

NM_W = "Net migration refers to the number of people moving into the UK, minus the number moving out. In the year from June 2024 to June 2025, compared to the previous year, do you think the level of net migration…"
NM_OPTS = ["Increased significantly", "Increased slightly", "Neither increased nor decreased", "Decreased slightly", "Decreased significantly"]
cat("net_migration_change_ye_june_2025", "undoc", 7, NM_W, NM_OPTS + ["Don't know"], dict(zip(NM_OPTS, [29, 34, 12, 15, 4])),
    "Decreased significantly", "ONS, Long-term international immigration, emigration and net migration flows, provisional (year ending December 2025 edition), Table 1: 649,000 to 219,000, a 66% fall",
    "residual 6 points not printed (don't know)", n=1827,
    groups=[(g, dict(zip(NM_OPTS, v)), None, None, 8, "") for g, v in [
        ("Reform UK", [57, 24, 4, 11, 3]), ("Conservative", [32, 39, 11, 12, 1]), ("Lib Dem", [16, 36, 16, 22, 6]),
        ("Labour", [11, 38, 16, 21, 11]), ("Green", [8, 36, 18, 23, 7]), ("Gen Z", [18, 39, 15, 12, 5]),
        ("Millennial", [21, 36, 12, 17, 6]), ("Gen X", [34, 31, 11, 16, 3]), ("Baby Boomer", [37, 31, 10, 13, 4])]])
SB_OPTS = ["Increased by more than 50%", "Increased by around 50%", "Increased by around 30%", "Increased by around 15%", "Stayed around the same",
           "Decreased by around 15%", "Decreased by around 30%", "Decreased by around 50%", "Decreased by more than 50%"]
cat("small_boat_crossings_change_2025_vs_2024", "undoc", 9,
    "What do you think happened to the number of people detected crossing the English Channel in small boats in 2025 compared with 2024?",
    SB_OPTS + ["Don't know"], dict(zip(SB_OPTS, [19, 8, 19, 20, 16, 6, 1, 1, 0])), "Increased by around 15%",
    "Migration Observatory, People crossing the English Channel in small boats (Jun 2026): rise of 13%", "'Decreased by more than 50%' printed as '*' (less than 0.5%), stored as 0; truth coded as the nearest band to +13%", dk=11, n=1827)
cat("foreign_born_share_highest_country_first_choice", "undoc", 11,
    "According to 2023 OECD data, which of the following countries do you think has the highest [and second highest] share of foreign-born people in its population? [first choice]",
    ["UK", "France", "Germany", "Australia", "Belgium", "Switzerland", "Austria"],
    {"UK": 33, "France": 17, "Germany": 22, "Australia": 7, "Belgium": 3, "Switzerland": 2, "Austria": 1},
    "Australia | Switzerland", "OECD International Migration Outlook 2024 (other countries) and Migration Observatory Figure 2 (UK): Australia 31, Switzerland 31.2 (joint first), Austria 22, Belgium 19, Germany 18.2, UK 18.1, France 13.8",
    "residual not printed", n=1827, dk_offered=False)
cat("refugees_hosted_highest_country_first_choice", "undoc", 12,
    "According to the United Nations Refugee Agency, which of the following countries has the highest [and second highest] number of refugees in its population, as of 2025? That is, people whose asylum claims have been recognised by the country. [first choice]",
    ["UK", "Germany", "France", "Turkey", "Poland"], {"UK": 28, "Germany": 22, "France": 12, "Turkey": 16, "Poland": 5},
    "Turkey", "UNHCR, Nowcasting of refugee and asylum-seeker statistics, 2025 estimates (millions): Turkey 2.9, Germany 2.7, Poland 1.0, France 0.72, UK 0.52",
    "residual not printed", n=1827, dk_offered=False)
AS_W = "To the best of your knowledge, are the following statements about asylum seekers in the UK true or false?"
AS_T = "Full Fact, 'What support do asylum seekers get in the UK?' (Feb 2026); Home Office asylum support guidance; Gov.uk; UKVI permission to work guidance v18.0 (Mar 2026)"
for grp, lab, vals, truth, page in [
        ("accommodation_while_waiting", "Are provided somewhere to live while waiting for their claim to be processed, if they need it", [86, 9, 4], "True", 23),
        ("free_housing_if_approved", "Are given free housing if their asylum claim is approved", [50, 26, 25], "False", 23),
        ("priority_social_housing", "Are prioritised for social housing after their claim is approved", [46, 25, 29], "False", 23),
        ("money_for_essentials", "Are given money to buy essentials like food, clothing and toiletries", [84, 11, 5], "True", 24),
        ("free_nhs_healthcare", "Can access free NHS healthcare", [73, 16, 11], "True", 24),
        ("free_dental_care", "Can access free dental care", [57, 25, 18], "True", 24),
        ("same_money_as_jsa", "Are given as much money to pay for essentials as those on Jobseeker's Allowance receive", [37, 28, 35], "False", 24),
        ("allowed_to_work_on_arrival", "Are legally allowed to earn money from work as soon as they arrive", [11, 18, 71], "False", 24)]:
    cat(f"asylum_seekers_tf_{grp}", "undoc", page, AS_W + f" [{lab}]", ["True", "False", "Don't know"],
        {"True": vals[0], "False": vals[2]}, truth, AS_T, "", dk=vals[1], n=1827)
LEG_OPTS = ["Many more staying legally than illegally", "Somewhat more staying legally than illegally", "About the same", "Somewhat more staying illegally than legally", "Many more staying illegally than legally"]
cat("immigrants_staying_legally_vs_illegally", "undoc", 34,
    "There are many legal ways for immigrants to come to the UK, including for work or study. Do you think there are more immigrants staying in the UK legally or illegally?",
    LEG_OPTS + ["Don't know"], dict(zip(LEG_OPTS, [23, 15, 9, 13, 29])), "Many more staying legally than illegally",
    "Migration Observatory, Unauthorised migration in the UK (Jul 2026), Figure 2: recent estimates 600,000-900,000 unauthorised against a foreign-born population over 13 million",
    "split sample A, fieldwork 21-22 April 2026 (n=1,169); residual 11 points not printed", n=1169, fw=("2026-04-21", "2026-04-22"))
ENT_OPTS = ["Many more entered legally than illegally", "Somewhat more entered legally than illegally", "About the same", "Somewhat more entered illegally than legally", "Many more entered illegally than legally"]
cat("asylum_entrants_legal_vs_illegal_ye_june_2025", "undoc", 35,
    "Among all the people who entered the UK seeking asylum or humanitarian protection in the year ending June 2025, do you think more initially entered the UK legally or illegally?",
    ENT_OPTS + ["Don't know"], dict(zip(ENT_OPTS, [16, 13, 9, 14, 34])), "Many more entered illegally than legally",
    "Home Office, Immigration system statistics year ending June 2025 (Figure 1, sections 5 and 6): 49,000 illegal or irregular entries vs 33,000 via legal humanitarian pathways",
    "truth option is the report's own coding ('Many more'); 49,000 vs 33,000 is a 60/40 split, so 'somewhat more' is arguable; split sample B, fieldwork 21-22 April 2026 (n=1,147); residual 14 points not printed", n=1147, fw=("2026-04-21", "2026-04-22"))


# ---------------------------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------------------------
def unit_cols(label, default_unit):
    if label in UNIT:
        return UNIT[label]
    gid, gname = GROUP[label]
    base = UNIT[default_unit]
    return ("group", f"{base[1]}:{gid}", f"{base[2]}: {gname}")


def fmt(v):
    if v is None:
        return ""
    return str(v)


PAIR_COLS = ["source_id", "wave", "unit_type", "unit_id", "unit_name", "item_id", "h_value", "h_stat", "h_mean", "h_median", "h_n",
             "pct_dk", "t_value", "t_flag", "t_source", "t_reference_year", "truth_type", "definition_match", "definition_note",
             "fieldwork_start", "fieldwork_end", "source_file", "source_page_or_table"]
CAT_COLS = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options", "pct_per_option", "pct_dk",
            "pct_correct", "public_majority_option", "truth_option", "truth_source", "truth_note", "fieldwork_start", "fieldwork_end",
            "n_country", "source_file", "source_page_or_sheet", "unit_type", "unit_id", "unit_name"]


def build_pairs():
    rows, pass1 = [], []
    for it in NUM:
        for label, val, n, page in it["rows"]:
            ut, uid, uname = unit_cols(label, it["unit"])
            rows.append({
                "source_id": SRC, "wave": WAVE, "unit_type": ut, "unit_id": uid, "unit_name": uname, "item_id": it["item_id"],
                "h_value": val, "h_stat": it["stat"], "h_mean": val if it["stat"] == "mean" else "",
                "h_median": val if it["stat"] == "median" else "", "h_n": fmt(n), "pct_dk": "",
                "t_value": it["t"], "t_flag": it["t_flag"], "t_source": it["t_source"], "t_reference_year": it["t_year"],
                "truth_type": it["truth_type"], "definition_match": it["dm"], "definition_note": it["dnote"],
                "fieldwork_start": FW[0], "fieldwork_end": FW[1], "source_file": FILES[it["report"]], "source_page_or_table": f"p.{page}"})
            pass1.append({"report": it["report"], "page": page, "item_id": it["item_id"], "unit": label, "field": "h", "value": val})
        pass1.append({"report": it["report"], "page": it["rows"][0][3], "item_id": it["item_id"], "unit": "truth", "field": "t", "value": it["t"]})
    return rows, pass1


def majority(dist):
    for o, v in dist.items():
        if v > 50:
            return o
    return "no_majority"


def build_cat():
    rows, pass1 = [], []
    for it in CAT:
        subst = [o for o in it["options"] if o != "Don't know"]

        def row(label, dist, dk, n, page, note):
            ut, uid, uname = unit_cols(label, it["unit"])
            truths = it["truth"].split(" | ")
            pc = sum(dist.get(t, 0) for t in truths)
            tn = it["truth_note"] + (("; " + note) if note else "")
            rows.append({
                "source_id": SRC, "wave": WAVE, "country_iso3": "GBR", "country_name": "United Kingdom", "item_id": it["item_id"],
                "question_wording": it["wording"], "options": json.dumps(it["options"], ensure_ascii=False),
                "pct_per_option": json.dumps(dist, ensure_ascii=False), "pct_dk": fmt(dk), "pct_correct": pc,
                "public_majority_option": majority(dist), "truth_option": it["truth"], "truth_source": it["truth_source"],
                "truth_note": tn, "fieldwork_start": it["fw"][0], "fieldwork_end": it["fw"][1], "n_country": fmt(n),
                "source_file": FILES[it["report"]], "source_page_or_sheet": f"p.{page}", "unit_type": ut, "unit_id": uid, "unit_name": uname})
            for o, v in dist.items():
                pass1.append({"report": it["report"], "page": page, "item_id": it["item_id"], "unit": label, "field": o, "value": v})
            if dk is not None:
                pass1.append({"report": it["report"], "page": page, "item_id": it["item_id"], "unit": label, "field": "Don't know", "value": dk})

        row(it["unit"], it["dist"], it["dk"], it["n"], it["page"], "")
        for g in it["groups"]:
            row(*g)
    return rows, pass1


def raw_pages(report):
    path = os.path.join(RAW, FILES[report].replace(".pdf", ".raw.txt"))
    with open(path, encoding="utf-8") as f:
        return f.read().split("\f")


def check_raw(pass1):
    """Every pass-1 value should appear as a token on the raw-mode text of its page (count-aware)."""
    cache, missing = {}, []
    need = collections.Counter()
    for r in pass1:
        need[(r["report"], r["page"], str(r["value"]))] += 1
    for (rep, page, val), cnt in need.items():
        if rep not in cache:
            cache[rep] = raw_pages(rep)
        text = cache[rep][page - 1]
        toks = re.findall(r"\d+(?:\.\d+)?", text)
        have = toks.count(val)
        if have < cnt:
            missing.append((rep, page, val, cnt, have))
    return missing


def check_pass2(pass1):
    path = os.path.join(HERE, "transcription", "pass2_visual.csv")
    with open(path, encoding="utf-8") as f:
        p2 = list(csv.DictReader(f))
    p1 = {(r["item_id"], r["unit"], r["field"]): str(r["value"]) for r in pass1}
    mism, matched = [], 0
    for r in p2:
        k = (r["item_id"], r["unit"], r["field"])
        if k not in p1:
            mism.append(("pass2 key not in pass1", k, r["value"]))
        elif str(float(r["value"])) != str(float(p1[k])):
            mism.append(("disagree", k, p1[k], r["value"]))
        else:
            matched += 1
    return matched, len(p1), mism


def y(s):
    return json.dumps(s, ensure_ascii=False)


def write_items():
    out = ["# Item dictionary for kcl_mistaken_britain_2026 (generated by build_kcl.py from the item tables in that",
           "# script; do not edit by hand). Wording is verbatim from the page cited; bracketed text marks the sub-item",
           "# of a multi-part question or the stored statistic of a ranking item.",
           "items:"]
    for it in NUM:
        page = it["rows"][0][3]
        out += [f"  - item_id: {it['item_id']}", f"    report: {FILES[it['report']]}", f"    page: {page}",
                f"    wording: {y(it['wording'])}", f"    response_format: {y(it['fmt'])}", f"    item_type: {it['item_type']}",
                "    scale: percent", "    transform: logit", f"    h_stat: {it['stat']}", f"    truth_type: {it['truth_type']}",
                f"    truth_source: {y(it['t_source'])}", f"    truth_value: {it['t']}", f"    truth_reference_year: {it['t_year']}",
                f"    definition_match: {it['dm']}", f"    notes: {y('; '.join(x for x in [it['dnote'], it['notes']] if x))}"]
    for it in CAT:
        out += [f"  - item_id: {it['item_id']}", f"    report: {FILES[it['report']]}", f"    page: {it['page']}",
                f"    wording: {y(it['wording'])}", "    response_format: fixed options (single choice)",
                "    item_type: categorical", "    scale: categorical", "    transform: none", "    truth_type: official",
                f"    options: {y(it['options'])}", f"    truth_option: {y(it['truth'])}", f"    truth_source: {y(it['truth_source'])}",
                f"    notes: {y(it['truth_note'])}"]
    with open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def main():
    write_items()
    pairs, p1a = build_pairs()
    cats, p1b = build_cat()
    pass1 = p1a + p1b
    os.makedirs(os.path.join(HERE, "transcription"), exist_ok=True)
    with open(os.path.join(HERE, "transcription", "pass1_textlayer.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["report", "page", "item_id", "unit", "field", "value"])
        w.writeheader()
        w.writerows(pass1)
    matched, total, mism = check_pass2(pass1)
    print(f"pass 2 (visual + executive summaries): {matched} cells compared against {total} pass-1 cells, {len(mism)} disagreements")
    for m in mism:
        print("  ", m)
    missing = check_raw(pass1)
    print(f"raw-text token check: {len(pass1)} pass-1 cells, {len(missing)} value tokens not found on the raw page")
    for m in missing:
        print("  ", m)
    if mism:
        print("refusing to write pairs.csv: resolve pass-2 disagreements first")
        sys.exit(1)
    with open(os.path.join(HERE, "pairs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PAIR_COLS)
        w.writeheader()
        w.writerows(pairs)
    with open(os.path.join(HERE, "pairs_categorical.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAT_COLS)
        w.writeheader()
        w.writerows(cats)
    # validation
    hv = [float(r["h_value"]) for r in pairs]
    tv = [float(r["t_value"]) for r in pairs]
    print(f"pairs.csv: {len(pairs)} rows, {len(NUM)} items, units: {collections.Counter(r['unit_type'] for r in pairs)}")
    print(f"  h range {min(hv)}-{max(hv)}, t range {min(tv)}-{max(tv)}; h outside [0,100]: {sum(not 0 <= x <= 100 for x in hv)}; blank t: {sum(r['t_value'] == '' for r in pairs)}")
    print(f"  truth_type: {collections.Counter(r['truth_type'] for r in pairs)}; item_type by item: {collections.Counter(i['item_type'] for i in NUM)}")
    print(f"  country/region rows per item: {collections.Counter(r['item_id'] for r in pairs if r['unit_type'] != 'group').most_common(3)} ... (1 each expected)")
    dup = [k for k, c in collections.Counter((r["item_id"], r["unit_id"]) for r in pairs).items() if c > 1]
    print(f"  duplicate (item, unit): {dup}")
    sums = []
    for r in cats:
        d = json.loads(r["pct_per_option"])
        s = sum(d.values()) + (float(r["pct_dk"]) if r["pct_dk"] else 0)
        sums.append(s)
    print(f"pairs_categorical.csv: {len(cats)} rows, {len(CAT)} items, units: {collections.Counter(r['unit_type'] for r in cats)}")
    print(f"  option+dk sums: min {min(sums)}, max {max(sums)} (below 100 where the residual is unprinted); rows with sum > 101: {sum(s > 101 for s in sums)}")
    print(f"  blank truth_option: {sum(r['truth_option'] == '' for r in cats)}; truth not among options: {[r['item_id'] for r in cats if any(t not in r['options'] for t in r['truth_option'].split(' | '))]}")
    inh = [r["item_id"] for r in cats if r["unit_type"] != "group" and r["public_majority_option"] not in ("no_majority", r["truth_option"])]
    print(f"  inheritance test cases (national rows where the majority option is wrong): {len(inh)} {inh}")


if __name__ == "__main__":
    main()
