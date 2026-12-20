#!/usr/bin/env python3
"""Build data/v2/annenberg_civics_2020_2025 from the APPC Constitution Day toplines.

Pass 1 (the tables below) was typed from `pdftotext -layout` output of each topline, read page by page.
Pass 2 (`check` step) re-extracts every printed row from `pdftotext -raw` output of the same PDFs and
compares the number tokens with pass 1. Run with python3 -I from the repo root:

    python3 -I data/v2/annenberg_civics_2020_2025/build.py

Writes pairs_categorical.csv, pairs.csv, items.yaml, transcription/pass1_layout.csv,
transcription/pass2_raw_check.csv and prints the validation block for the README.
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "..", "raw", "v2", "annenberg_civics_2020_2025")
SOURCE_ID = "annenberg_civics_2020_2025"

# Printed "*" means less than 0.5 percent; stored as 0.5 (decision below, see README). "-" is stored as 0.
STAR = 0.5

WAVES = {
    "appc_2020": dict(file="APPC_Appendix_Civics_2020.pdf", mode="phone", start="2020-08-04", end="2020-08-09", n=1009),
    "appc_2021": dict(file="Appendix_APPC_Civics_Sept_2021.pdf", mode="phone", start="2021-08-03", end="2021-08-08", n=1007),
    "appc_2022_phone": dict(file="Appendix_APPC_Civics_Sept_2022a.pdf", mode="phone", start="2022-08-02", end="2022-08-13", n=1113),
    "appc_2022_online": dict(file="APPC_Con_Day_Topline_2023_final.pdf", mode="online", start="2022-08-02", end="2022-08-08", n=1584),
    "appc_2023": dict(file="APPC_Con_Day_Topline_2023_final.pdf", mode="online", start="2023-08-09", end="2023-08-15", n=1482),
    "appc_2024": dict(file="APPC_Con_Day_Topline_2024.pdf", mode="online", start="2024-05-01", end="2024-05-23", n=1590),
    "appc_2025": dict(file="Constitution_Day_Topline_2025.pdf", mode="online", start="2025-08-05", end="2025-08-18", n=1699),
}

FA_STEM = ("As you may know, the First Amendment is part of the U.S. Constitution. Can you name any of the "
           "specific rights that are guaranteed by the First Amendment of the Constitution, or not?")
FA_STEM_2022 = ("As you may know, the First Amendment is part of the U.S. Constitution. Can you name any of the "
                "specific rights that are guaranteed by the first amendment of the constitution, or not?")
BRANCH_W = "Would you mind naming any of them, the three branches of government?"
FINAL_SAY = {
    "appc_2020": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who has "
                  "the final responsibility for determining if the action is constitutional – the president, Congress, or the "
                  "Supreme Court, or are you not sure?"),
    "appc_2021": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who has "
                  "the final responsibility for determining if the action is constitutional -- the president, Congress, or the "
                  "Supreme Court, or are you not sure?"),
    "appc_2022_phone": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who "
                        "has the final responsibility for determining if the action is constitutional- the president, Congress, "
                        "or the Supreme Court, or are you not sure?"),
    "appc_2022_online": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who "
                         "has the final responsibility for determining if the action is constitutional- the president, Congress, "
                         "or the Supreme Court, or are you not sure?"),
    "appc_2023": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who has "
                  "the final responsibility for determining if the action is constitutional- the president, Congress, or the "
                  "Supreme Court, or are you not sure?"),
    "appc_2024": ("If the president and Supreme Court differ on whether an action by the president is constitutional, who has "
                  "the final responsibility for determining if the action is constitutional- (the president), (Congress), or "
                  "(the Supreme Court), or are you not sure?"),
}
FIVE_FOUR = {
    "appc_2020": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean?",
    "appc_2021": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean? (READ LIST)",
    "appc_2022_phone": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean?",
    "appc_2022_online": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean…",
    "appc_2023": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean…",
    "appc_2024": "If the U.S. Supreme Court rules on a case 5 to 4, does this mean…",
}
ACC4 = ["Very accurate", "Somewhat accurate", "Somewhat inaccurate", "Very inaccurate", "Don't know"]
ACC_TRUE = "Very accurate | Somewhat accurate"
ACC_FALSE = "Somewhat inaccurate | Very inaccurate"

# item_id -> item dictionary
ITEMS = {
    "appc_branches_named": dict(
        wording=BRANCH_W,
        options=["Named all three branches", "Named two branches", "Named one branch", "Could not name any branches"],
        truth="Named all three branches",
        truth_source="U.S. Constitution, Articles I (legislative), II (executive) and III (judicial); the toplines print 'Correct answers = Executive branch, Legislative branch, Judicial branch'",
        response_format="open recall, interviewer/self coded 0-3 correct branches, summary table based on total respondents",
        note="Preceded by 'Do you happen to know any of the three branches of government?' (yes/no); the summary table includes respondents who said no. pct_dk is the printed 'Could not name any branches' (2024-25: 0 branches recalled)."),
    "appc_first_amendment_speech": dict(wording=FA_STEM + ' — "Freedom of speech"', options=["Named", "Not named"], truth="Named",
        truth_source="U.S. Constitution, First Amendment (freedom of speech)", response_format="open recall, multiple responses accepted; share naming this right",
        note="'Not named' = 100 - named, which includes the can't-name-any share in pct_dk."),
    "appc_first_amendment_religion": dict(wording=FA_STEM + ' — "Freedom of religion"', options=["Named", "Not named"], truth="Named",
        truth_source="U.S. Constitution, First Amendment (free exercise of religion)", response_format="open recall, multiple responses accepted; share naming this right", note=""),
    "appc_first_amendment_press": dict(wording=FA_STEM + ' — "Freedom of the press"', options=["Named", "Not named"], truth="Named",
        truth_source="U.S. Constitution, First Amendment (freedom of the press)", response_format="open recall, multiple responses accepted; share naming this right", note=""),
    "appc_first_amendment_assembly": dict(wording=FA_STEM + ' — "Right of assembly/Right of people peaceably to assemble"', options=["Named", "Not named"], truth="Named",
        truth_source="U.S. Constitution, First Amendment (right of the people peaceably to assemble)", response_format="open recall, multiple responses accepted; share naming this right", note=""),
    "appc_first_amendment_petition": dict(wording=FA_STEM + ' — "Right to petition/Right to petition the government"', options=["Named", "Not named"], truth="Named",
        truth_source="U.S. Constitution, First Amendment (right to petition the Government for a redress of grievances)", response_format="open recall, multiple responses accepted; share naming this right", note=""),
    "appc_first_amendment_bear_arms": dict(wording=FA_STEM + ' — "Right to bear arms"', options=["Named", "Not named"], truth="Not named",
        truth_source="The right to keep and bear arms is in the Second Amendment, not the First; the toplines list it under 'responses that are not First Amendment rights'",
        response_format="open recall, multiple responses accepted; share wrongly naming this right", note="pct_correct = 100 - share naming it."),
    "appc_first_amendment_count": dict(wording=FA_STEM, options=["0", "1", "2", "3", "4", "5"], truth="5",
        truth_source="U.S. Constitution, First Amendment: religion, speech, press, assembly, petition (five rights)",
        response_format="open recall, number of distinct First Amendment rights correctly named (0-5)",
        note="Printed only from 2022 on. 2023 footnote: the 0 category (20) = 16 who said they can't name any plus 4 who gave only rights not in the First Amendment."),
    "appc_final_say_constitutionality": dict(wording=FINAL_SAY["appc_2020"], options=["President", "Congress", "Supreme Court", "Not sure"], truth="Supreme Court",
        truth_source="U.S. Constitution, Article III; judicial review per Marbury v. Madison, 5 U.S. 137 (1803); the toplines print 'Correct answer = Supreme Court'",
        response_format="read list, single choice, 'not sure' offered", note="Dash/spacing in the stem differs by wave; the 2024 version brackets the three options. Row wording is per wave."),
    "appc_five_four_ruling": dict(wording=FIVE_FOUR["appc_2020"],
        options=["The decision is the law and needs to be followed", "The decision is sent back to Congress for reconsideration", "The decision is sent back to the federal court of appeals to be decided there", "Don't know"],
        truth="The decision is the law and needs to be followed",
        truth_source="U.S. Constitution, Article III, s.1-2; the Supreme Court is the court of last resort (28 U.S.C. s.1254, s.1257) and a majority decision is final; the toplines print 'Correct answer = The decision is the law and needs to be followed'",
        response_format="read list, single choice; don't know not read (phone) / decline (web)", note="2024 topline prints no don't-know share (pct_dk blank); 2022 online and 2023 print a combined 'Don't know/Refused' of * (stored 0.5)."),
    "appc_veto_override_fraction": dict(wording=("How much of a majority is required for the U.S. Senate and the House of Representatives to override a presidential veto – 51 percent, two-thirds, three-quarters, 90 percent, or are you not sure?"),
        options=["51 percent", "Two-thirds", "Three-quarters", "90 percent", "Other (Vol.)", "Not sure"], truth="Two-thirds",
        truth_source="U.S. Constitution, Article I, s.7, cl.2 (two thirds of each House)", response_format="read list, single choice, 'not sure' offered", note="2020 only in the 2020-25 toplines."),
    "appc_senate_term_years": dict(wording="What is the number of years in a single term which a member of (INSERT ITEM) is elected? (DO NOT READ LIST) — a. the U.S. Senate",
        options=["1 year", "2 years", "3 years", "4 years", "5 years", "6 years", "7 years", "8 years", "More than 8 years", "Don't know"], truth="6 years",
        truth_source="U.S. Constitution, Article I, s.3, cl.1 (six years)", response_format="open numeric answer, coded 1-8 / more than 8", note="2021 only."),
    "appc_house_term_years": dict(wording="What is the number of years in a single term which a member of (INSERT ITEM) is elected? (DO NOT READ LIST) — b. the U.S. House of Representatives",
        options=["1 year", "2 years", "3 years", "4 years", "5 years", "6 years", "7 years", "8 years", "More than 8 years", "Don't know"], truth="2 years",
        truth_source="U.S. Constitution, Article I, s.2, cl.1 (two years)", response_format="open numeric answer, coded 1-8 / more than 8", note="2021 only."),
    "appc_facebook_first_amendment": dict(wording="How accurate is it to say that the First Amendment’s protection of freedom of speech means that Facebook must permit all Americans to freely express themselves on Facebook pages?",
        options=ACC4, truth=ACC_FALSE,
        truth_source="The First Amendment restrains government ('Congress shall make no law'), not private companies: state-action doctrine, Manhattan Community Access Corp. v. Halleck, 587 U.S. 802 (2019); toplines print 'Correct answers = Somewhat inaccurate/Very inaccurate'",
        response_format="4-point accuracy scale read as a list", note="pct_correct is the printed INACCURATE (NET), which can differ from the sum of the two options by rounding (2022 phone: NET 46, options 21+24)."),
    "appc_unreasonable_searches_bill_of_rights": dict(wording="How accurate is it to say that protection from \"unreasonable searches and seizures\" is a protection, guarantee or right that appears in the U.S. Bill of Rights? Is that… [READ LIST]",
        options=ACC4, truth=ACC_TRUE, truth_source="U.S. Constitution, Fourth Amendment", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_congress_cannot_establish_religion": dict(wording="According to the U.S. Constitution, which of the following is true? (READ LIST)",
        options=["Congress can prohibit citizens from attending a church if that church holds positions that a majority of the public considers dangerous", "Congress can outlaw atheism because the United States is one country under God", "Congress cannot establish an official religion of the United States", "Don't know"],
        truth="Congress cannot establish an official religion of the United States",
        truth_source="U.S. Constitution, First Amendment, Establishment Clause", response_format="read list, single choice", note="2022 phone only."),
    "appc_veto_override_two_thirds_accuracy": dict(wording="How accurate is it to say that under the U.S. Constitution, when a president vetoes legislation, the bill becomes a law if two-thirds of the members in each house of the U.S. Congress vote to override the president’s veto? [READ LIST]",
        options=ACC4, truth=ACC_TRUE, truth_source="U.S. Constitution, Article I, s.7, cl.2", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_president_may_ignore_ruling": dict(wording="How accurate is it to say that the U.S. Constitution permits the president to ignore a Supreme Court ruling if the president believes the ruling is wrong? [READ LIST]",
        options=ACC4, truth=ACC_FALSE, truth_source="U.S. Constitution, Article III; Marbury v. Madison, 5 U.S. 137 (1803); Cooper v. Aaron, 358 U.S. 1 (1958)", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_atheists_same_rights": dict(wording="How accurate is it to say that under the U.S. Constitution, U.S. citizens who are atheists have the same rights as all other citizens? Is that… [READ LIST]",
        options=ACC4, truth=ACC_TRUE, truth_source="U.S. Constitution, Article VI, cl.3 (no religious test); First and Fourteenth Amendments; Torcaso v. Watkins, 367 U.S. 488 (1961)", response_format="4-point accuracy scale",
        note="2022 phone only. Footnote: question was originally read as a statement without 'How accurate is it to say that'."),
    "appc_undocumented_no_rights": dict(wording="How accurate is it to say that those who are in the country ILLEGALLY do not have any rights under the U.S. Constitution. [READ LIST]",
        options=ACC4, truth=ACC_FALSE, truth_source="Fifth and Fourteenth Amendments protect 'any person'; Yick Wo v. Hopkins, 118 U.S. 356 (1886); Plyler v. Doe, 457 U.S. 202 (1982)", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_supreme_court_handgun_right": dict(wording="How accurate is it to say that the U.S. Supreme Court has held that a citizen has a constitutional right to own a handgun? [READ LIST]",
        options=ACC4, truth=ACC_TRUE, truth_source="District of Columbia v. Heller, 554 U.S. 570 (2008); McDonald v. Chicago, 561 U.S. 742 (2010)", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_judge_can_compel_testimony": dict(wording="How accurate is it to say that the U.S. Constitution allows a judge to insist that a defendant testify at his own trial? [READ LIST]",
        options=ACC4, truth=ACC_FALSE, truth_source="U.S. Constitution, Fifth Amendment (no person shall be compelled in any criminal case to be a witness against himself)", response_format="4-point accuracy scale", note="2022 phone only."),
    "appc_house_control_party": dict(wording="And which political party is in control of the U.S. House of Representatives, or are you not sure?",
        options=["Democratic", "Republican", "Not sure"], truth="Republican",
        truth_source="118th Congress (2023-25): 222 Republicans, 213 Democrats at opening, Republican majority throughout (history.house.gov, Party Divisions of the House of Representatives); fieldwork May 2024",
        response_format="single choice, 'not sure' offered; 'Other (specify)' not printed", note="2024 only."),
    "appc_senate_control_party": dict(wording="And which political party is in control of the U.S. Senate, or are you not sure?",
        options=["Democratic", "Republican", "Not sure"], truth="Democratic",
        truth_source="118th Congress (2023-25): 49 Republicans, 48 Democrats and 3 Independents who caucus with the Democrats (CRS R47470, Membership of the 118th Congress: A Profile), Democratic majority; Manchin's switch to independent (31 May 2024) postdates the May 1-23 fieldwork and did not change control",
        response_format="single choice, 'not sure' offered; 'Other (specify)' not printed", note="2024 only."),
    "appc_justices_appointed": dict(wording="Some judges in the U.S. are (elected); others are (appointed) to the bench. Do you happen to know if the justices to the U.S. Supreme Court are (elected) or (appointed) to the bench?",
        options=["Elected", "Appointed"], truth="Appointed", truth_source="U.S. Constitution, Article II, s.2, cl.2 (nominated by the President, confirmed by the Senate)", response_format="two options, order randomised (parentheses)", note="2024 only; 13 + 86 = 99, the missing 1 is unprinted decline."),
    "appc_justices_life_term": dict(wording="Some judges (serve for a set number of years); others (serve a life term). Do you happen to know whether the justices to the U.S. Supreme Court (serve for a set number of years) or whether they (serve a life term)?",
        options=["Serve set number of years", "Serve a life term"], truth="Serve a life term", truth_source="U.S. Constitution, Article III, s.1 ('shall hold their Offices during good Behaviour')", response_format="two options, order randomised (parentheses)", note="2024 only."),
}

# Rows: (item_id, wave, wording override or None, {option: value}, pct_dk, refused, pct_correct override or None,
#        probe = (section regex, row regex, expected tokens as printed in -raw order))
# Values: numbers as printed; "*" -> STAR, "-" -> 0.
S = "*"
def R(item, wave, wording, values, dk, refused, pc, probe):
    return dict(item=item, wave=wave, wording=wording, values=values, dk=dk, refused=refused, pc=pc, probe=probe)

ROWS = []

# --- three branches (summary tables) ---
BR = ["Named all three branches", "Named two branches", "Named one branch"]
for wave, vals, dk, ref, sec, row, toks in [
    ("appc_2020", (51, 17, 8), 23, 1, r"CIVI3\.", r"^2020 ", ["51", "17", "8", "23", "1", "1,009"]),
    ("appc_2021", (56, 14, 9), 20, 1, r"CIVI2/CIVI3 Summary", r"^2021 ", ["56", "14", "9", "20", "1", "1,007"]),
    ("appc_2022_phone", (47, 18, 11), 25, S, r"CIVI3/CIVI4 Summary", r"^2022 ", ["47", "18", "11", "25", "*", "1,113"]),
    ("appc_2022_online", (72, 6, 6), 15, 0, r"CIVI4\.", r"^2022 Online", ["72", "6", "6", "15", "-", "1,584"]),
    ("appc_2023", (66, 10, 7), 17, 0, r"CIVI4\.", r"^2023 Online", ["66", "10", "7", "17", "-", "1,482"]),
]:
    ROWS.append(R("appc_branches_named", wave, None, dict(zip(BR, vals)), dk, ref, None, (sec, row, toks)))
# 2024/2025 print 0/1/2/3 order
ROWS.append(R("appc_branches_named", "appc_2024", None, dict(zip(BR, (65, 13, 8))), 15, None, None,
              (r"Number of Branches Recalled", r"^Percent ", ["15", "8", "13", "65"])))
ROWS.append(R("appc_branches_named", "appc_2025", None, dict(zip(BR, (70, 12, 6))), 13, None, None,
              (r"Number of Branches Correctly Recalled", r"^2025 ", ["13", "6", "12", "70"])))

# --- First Amendment, per right ---
FA_ROWS = {  # wave -> (speech, religion, press, assembly, petition, bear_arms, cant_name_any)
    "appc_2020": (73, 47, 42, 34, 14, 3, 13),
    "appc_2021": (74, 56, 50, 30, 20, 3, 13),
    "appc_2022_phone": (63, 24, 20, 16, 6, 9, 19),
    "appc_2022_online": (77, 54, 38, 42, 22, 15, 16),
    "appc_2023": (77, 40, 28, 33, 9, 22, 16),
    "appc_2024": (74, 39, 29, 27, 11, 22, None),
    "appc_2025": (79, 48, 34, 36, 12, 21, None),
}
FA_PROBES = {  # wave -> {right: (section, row regex, tokens)}
    "appc_2020": dict(sec=r"CIVI1\.", speech=(r"^Freedom of speech", ["73", "64", "56", "48", "54"]), religion=(r"^Freedom of religion", ["47", "29", "15", "15", "17"]),
                      press=(r"^Freedom of the press", ["42", "22", "13", "14", "11"]), assembly=(r"^Right of assembly", ["34", "12", "12", "10", "12"]),
                      petition=(r"^Right to petition", ["14", "4", "2", "3", "2"]), bear_arms=(r"^Right to bear arms", ["3", "16", "9", "5"]), dk=(r"^Can.t name any", ["13", "21", "35", "25", "39"])),
    "appc_2021": dict(sec=r"CIVI1\.", speech=(r"^Freedom of speech", ["74", "73", "64", "56", "48", "54"]), religion=(r"^Freedom of religion", ["56", "47", "29", "15", "15", "17"]),
                      press=(r"^Freedom of the press", ["50", "42", "22", "13", "14", "11"]), assembly=(r"^Right of assembly", ["30", "34", "12", "12", "10", "12"]),
                      petition=(r"^Right to petition", ["20", "14", "4", "2", "3", "2"]), bear_arms=(r"^Right to bear arms", ["3", "3", "16", "9", "5"]), dk=(r"^Can.t name any", ["13", "13", "21", "35", "25", "39"])),
    "appc_2022_phone": dict(sec=r"CIVI5\.", speech=(r"^Freedom of speech", ["63", "74", "73", "64", "56", "48", "54"]), religion=(r"^Freedom of religion", ["24", "56", "47", "29", "15", "15", "17"]),
                      press=(r"^Freedom of the press", ["20", "50", "42", "22", "13", "14", "11"]), assembly=(r"^Right of", ["16", "30", "34", "12", "12", "10", "12"]),
                      petition=(r"^Right to petition", ["6", "20", "14", "4", "2", "3", "2"]), bear_arms=(r"^Right to bear arms", ["9", "3", "3", "16", "9", "5"]), dk=(r"^Can.t name any", ["19", "13", "13", "21", "35", "25", "39"])),
    "appc_2022_online": dict(sec=r"CIVI5\.", speech=(r"^Freedom of speech", ["77", "77", "63"]), religion=(r"^Freedom of religion", ["40", "54", "24"]),
                      press=(r"^Freedom of the press", ["28", "38", "20"]), assembly=(r"^Right of assembly", ["33", "42", "16"]),
                      petition=(r"^Right to petition", ["9", "22", "6"]), bear_arms=(r"^Right to bear arms", ["22", "15", "9"]), dk=(r"^Can.t name any", ["16", "16", "19"])),
    "appc_2023": None,  # same table as appc_2022_online (columns 2023 / 2022 online / 2022 RDD)
    "appc_2024": dict(sec=r"AMEND1\.", all=(r"^Percent 74", ["74", "39", "29", "27", "11", "22"])),
    "appc_2025": dict(sec=r"AMEND1\.", all=(r"^2025 79", ["79", "48", "34", "36", "12", "21"])),
}
FA_PROBES["appc_2023"] = FA_PROBES["appc_2022_online"]
FA_KEYS = ["speech", "religion", "press", "assembly", "petition", "bear_arms"]
for wave, vals in FA_ROWS.items():
    stem = FA_STEM_2022 if wave == "appc_2022_phone" else FA_STEM
    dk = vals[6]
    pr = FA_PROBES[wave]
    for key, v in zip(FA_KEYS, vals[:6]):
        item = f"appc_first_amendment_{key}"
        wording = stem + ITEMS[item]["wording"][len(FA_STEM):]
        probe = (pr["sec"],) + (pr["all"] if "all" in pr else pr[key])
        pc = 100 - v if key == "bear_arms" else v
        ROWS.append(R(item, wave, wording, {"Named": v, "Not named": 100 - v}, dk, None, pc, probe))

# --- First Amendment count ---
CNT_2023 = [(r"^0 Rights", ["20", "19", "32"]), (r"^1 Right", ["29", "21", "32"]), (r"^2 Rights", ["17", "15", "18"]),
            (r"^3 Rights", ["18", "15", "13"]), (r"^4 Rights", ["11", "15", "3"]), (r"^5 Rights", ["5", "16", "1"])]
for wave, vals, probe, file_override in [
    ("appc_2022_phone", (32, 32, 18, 13, 3, 1), (r"CIVI5\.", CNT_2023), "appc_2023"),
    ("appc_2022_online", (19, 21, 15, 15, 15, 16), (r"CIVI5\.", CNT_2023), None),
    ("appc_2023", (20, 29, 17, 18, 11, 5), (r"CIVI5\.", CNT_2023), None),
    ("appc_2024", (21, 29, 19, 16, 7, 7), (r"AMEND1\.", r"^Percent 21", ["21", "29", "19", "16", "7", "7"]), None),
    ("appc_2025", (18, 24, 17, 18, 13, 9), (r"AMEND1\.", r"^2025 18", ["18", "24", "17", "18", "13", "9"]), None),
]:
    stem = FA_STEM_2022 if wave == "appc_2022_phone" else FA_STEM
    row = R("appc_first_amendment_count", wave, stem, dict(zip(["0", "1", "2", "3", "4", "5"], vals)), None, None, None, probe)
    row["file_wave"] = file_override  # the 2022 phone count distribution is printed only in the 2023 topline
    ROWS.append(row)

# --- final say ---
FS = ["President", "Congress", "Supreme Court"]
for wave, vals, dk, ref, sec, row, toks in [
    ("appc_2020", (4, 29, 51), 15, S, r"CIVI4\.", r"^2020 ", ["4", "29", "51", "15", "*", "1,009"]),
    ("appc_2021", (7, 26, 51), 16, S, r"CIVI9\.", r"^2021 ", ["7", "26", "51", "16", "*", "1,007"]),
    ("appc_2022_phone", (4, 22, 46), 28, S, r"CIVI17\.", r"^2022 ", ["4", "22", "46", "28", "*", "1,113"]),
    ("appc_2022_online", (5, 20, 46), 29, S, r"CIVI17\.", r"^2022 Online", ["5", "20", "46", "29", "*", "1,584"]),
    ("appc_2023", (4, 21, 54), 21, 0, r"CIVI17\.", r"^2023 Online", ["4", "21", "54", "21", "0", "1,482"]),
    ("appc_2024", (5, 23, 56), 17, None, r"CHECKBALANCE\.", r"^Percent 5 23", ["5", "23", "56", "17"]),
]:
    ROWS.append(R("appc_final_say_constitutionality", wave, FINAL_SAY[wave], dict(zip(FS, vals)), dk, ref, None, (sec, row, toks)))

# --- 5 to 4 ---
FF = ITEMS["appc_five_four_ruling"]["options"][:3]
for wave, vals, dk, ref, sec, rows in [
    ("appc_2020", (54, 17, 13), 13, 2, r"CIVI8\.", [(r"^The decision is the law", ["54", "59", "55"]), (r"^The decision is sent back to Congress", ["17", "12", "17"]), (r"^The decision is sent back to the federal", ["13", "10", "14"]), (r"^Don't know", ["13", "18", "13"])]),
    ("appc_2021", (61, 19, 15), 4, 1, r"CIVI10\.", [(r"^The decision is the law", ["61", "54", "59", "55"]), (r"^The decision is sent back to Congress", ["19", "17", "12", "17"]), (r"^The decision is sent back to the federal", ["15", "13", "10", "14"]), (r"^Don't know \(NOT READ\)", ["4", "13", "18", "13"])]),
    ("appc_2022_phone", (55, 16, 16), 13, S, r"CIVI18\.", [(r"^The decision is the law", ["55", "61", "54", "59", "55"]), (r"^The decision is sent back to Congress", ["16", "19", "17", "12", "17"]), (r"^The decision is sent back to the federal", ["16", "15", "13", "10", "14"]), (r"^Don't know", ["13", "4", "13", "18", "13"])]),
    ("appc_2022_online", (74, 14, 12), S, None, r"CIVI18\.", [(r"^The decision is the law", ["71", "74", "55"]), (r"^The decision is sent back to Congress", ["16", "14", "16"]), (r"^The decision is sent back to the federal", ["12", "12", "16"]), (r"^Don't know/Refused", ["*", "*", "13"])]),
    ("appc_2023", (71, 16, 12), S, None, r"CIVI18\.", [(r"^The decision is the law", ["71", "74", "55"]), (r"^The decision is sent back to Congress", ["16", "14", "16"]), (r"^The decision is sent back to the federal", ["12", "12", "16"]), (r"^Don't know/Refused", ["*", "*", "13"])]),
    ("appc_2024", (73, 13, 13), None, None, r"FIVEFOUR\.", [(r"^Percent 73", ["73", "13", "13"])]),
]:
    ROWS.append(R("appc_five_four_ruling", wave, FIVE_FOUR[wave], dict(zip(FF, vals)), dk, ref, None, (sec, rows)))

# --- 2020 veto override ---
ROWS.append(R("appc_veto_override_fraction", "appc_2020", None,
              {"51 percent": 18, "Two-thirds": 47, "Three-quarters": 10, "90 percent": 3, "Other (Vol.)": 1}, 19, S, None,
              (r"CIVI5\.", r"^2020 ", ["18", "47", "10", "3", "1", "19", "*", "1,009"])))

# --- 2021 term lengths ---
YRS = ["1 year", "2 years", "3 years", "4 years", "5 years", "6 years", "7 years", "8 years", "More than 8 years"]
ROWS.append(R("appc_senate_term_years", "appc_2021", None, dict(zip(YRS, (S, 19, 4, 28, 4, 35, 1, 2, 1))), 6, 1, None,
              (r"a\. the U\.S\. Senate", [(r"^1 year", ["*"]), (r"^2 years", ["19"]), (r"^3 years", ["4"]), (r"^4 years", ["28"]), (r"^5 years", ["4"]), (r"^6 years", ["35"]), (r"^7 years", ["1"]), (r"^8 years", ["2"]), (r"^More than 8 years", ["1"]), (r"^Don.t know", ["6"])])))
ROWS.append(R("appc_house_term_years", "appc_2021", None, dict(zip(YRS, (1, 36, 5, 29, 2, 16, 1, 2, 1))), 6, S, None,
              (r"b\. the U\.S\. House", [(r"^1 year", ["1"]), (r"^2 years", ["36"]), (r"^3 years", ["5"]), (r"^4 years", ["29"]), (r"^5 years", ["2"]), (r"^6 years", ["16"]), (r"^7 years", ["1"]), (r"^8 years", ["2"]), (r"^More than 8 years", ["1"]), (r"^Don.t know", ["6"])])))

# --- Facebook / First Amendment ---
A4 = ACC4[:4]
FB_ONLINE = [(r"^Very accurate", ["18", "23", "26"]), (r"^Somewhat accurate", ["35", "32", "25"]), (r"^Somewhat inaccurate", ["26", "21", "21"]), (r"^Very inaccurate", ["21", "24", "24"]), (r"^Inaccurate ?\(NET\)", ["47", "45", "46"]), (r"^Don.t know/Refused", ["*", "*", "3"])]
for wave, vals, dk, ref, pc, probe in [
    ("appc_2021", (30, 31, 18, 21), S, S, 39, (r"CIVI5\.", r"^TOTAL ", ["61", "30", "31", "39", "18", "21", "*", "*", "1,007"])),
    ("appc_2022_phone", (26, 25, 21, 24), 3, 1, 46, (r"CIVI9a\.", r"^TOTAL ", ["51", "26", "25", "46", "21", "24", "3", "1", "1,113"])),
    ("appc_2022_online", (23, 32, 21, 24), S, None, 45, (r"CIVI9A\.", FB_ONLINE)),
    ("appc_2023", (18, 35, 26, 21), S, None, 47, (r"CIVI9A\.", FB_ONLINE)),
]:
    ROWS.append(R("appc_facebook_first_amendment", wave, None, dict(zip(A4, vals)), dk, ref, pc, probe))

# --- 2022 phone accuracy items (row "2022 NET very somewhat NET somewhat very DK refused N") ---
for item, vals, dk, ref, pc, sec, toks in [
    ("appc_unreasonable_searches_bill_of_rights", (54, 24, 11, 6), 6, S, 78, r"CIVI9\.", [(r"^Accurate \(NET\)", ["78"]), (r"^Very accurate", ["54"]), (r"^Somewhat accurate", ["24"]), (r"^Inaccurate \(NET\)", ["16"]), (r"^Somewhat inaccurate", ["11"]), (r"^Very inaccurate", ["6"]), (r"^Don.t know", ["6"])]),
    ("appc_veto_override_two_thirds_accuracy", (50, 25, 11, 6), 7, 1, 76, r"CIVI15A\.", [(r"^2022 ", ["76", "50", "25", "16", "11", "6", "7", "1", "1,113"])]),
    ("appc_president_may_ignore_ruling", (7, 15, 18, 54), 5, 0, 73, r"CIVI23\.", [(r"^2022 ", ["22", "7", "15", "73", "18", "54", "5", "-", "1,113"])]),
    ("appc_atheists_same_rights", (79, 9, 4, 5), 2, S, 88, r"CIVI27\.", [(r"^2022 ", ["88", "79", "9", "10", "4", "5", "2", "*", "1,113"])]),
    ("appc_undocumented_no_rights", (23, 17, 28, 30), 3, S, 57, r"CIVI29\.", [(r"^2022 ", ["40", "23", "17", "57", "28", "30", "3", "*", "1,113"])]),
    ("appc_supreme_court_handgun_right", (61, 20, 5, 10), 3, 1, 82, r"CIVI30\.", [(r"^2022 ", ["82", "61", "20", "15", "5", "10", "3", "1", "1,113"])]),
    ("appc_judge_can_compel_testimony", (13, 19, 15, 48), 4, S, 63, r"CIVI31\.", [(r"^2022 ", ["32", "13", "19", "63", "15", "48", "4", "*", "1,113"])]),
]:
    ROWS.append(R(item, "appc_2022_phone", None, dict(zip(A4, vals)), dk, ref, pc, (sec, toks)))
REL = ITEMS["appc_congress_cannot_establish_religion"]["options"][:3]
ROWS.append(R("appc_congress_cannot_establish_religion", "appc_2022_phone", None, dict(zip(REL, (8, 7, 76))), 8, 2, None,
              (r"CIVI12\.", r"^2022 ", ["8", "7", "76", "8", "2", "1,113"])))

# --- 2024 items ---
ROWS.append(R("appc_house_control_party", "appc_2024", None, {"Democratic": 20, "Republican": 56}, 22, None, None, (r"HCONTROL\.", r"^House ", ["20", "56", "22"])))
ROWS.append(R("appc_senate_control_party", "appc_2024", None, {"Democratic": 55, "Republican": 22}, 22, None, None, (r"HCONTROL\.", r"^Senate ", ["55", "22", "22"])))
ROWS.append(R("appc_justices_appointed", "appc_2024", None, {"Elected": 13, "Appointed": 86}, None, None, None, (r"SCAPPOINT\.", r"^Percent 13", ["13", "86"])))
ROWS.append(R("appc_justices_life_term", "appc_2024", None, {"Serve set number of years": 15, "Serve a life term": 85}, None, None, None, (r"SCTERMS\.", r"^Percent 15", ["15", "85"])))

# --- numeric slider item (2023) ---
CTVOTE9 = dict(
    item_id="appc_scotus_unanimous_share",
    wording=("Thinking about the cases decided by the Supreme Court of the United States in the past year, what percent of cases "
             "were decided by a 9-0 or 8-1 vote of the Justices?"),
    instruction="[PN: IF WEB: Please click between 0% - 100% for your answer. Alternatively, you can type the percentage in the text box provided. Please choose any number between 0% and 100%. Do not enter the percentage sign.]",
    h_mean=35, bands={"0-20%": 39, "21-40%": 19, "41-60%": 22, "61-80%": 15, "81-100%": 4}, dk=S, n=1482,
    t_value=50, t_flag="topline_stated",
    t_source=("APPC 2023 topline footnote on CTVOTE9: '2023 Term ~50% 8-1, 9-0' (the 41-60% band is starred as containing the truth); "
              "cross-check: CRS R47689 'Supreme Court Term October 2022: A Review' (Sept 2023): 'nearly half of the October 2022 term's merits decisions were unanimous' of 56 merits decisions; "
              "ABC News 5 Jul 2023: of 58 opinions, more than half were 9-0 or 8-1"),
    t_reference_year=2023, definition_note=("'Past year' at August 2023 fieldwork = October Term 2022 (opinions Oct 2022 - Jun 2023). The exact 9-0 plus 8-1 share "
                                            "from a published Stat Pack was not located (SCOTUSblog's archive has no OT2022 Stat Pack); APPC's own ~50 is kept."),
    probe=(r"CTVOTE9\.", r"^35% 39", ["35%", "39", "19", "22", "15", "4", "*", "1,482"]),
)

TOKEN_RE = re.compile(r"\d[\d,]*%?|\*|(?<![\w-])-(?![\w-])")


def val(x):
    if x == S:
        return STAR
    return x


def raw_text(pdf):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "raw.txt")
        subprocess.run(["pdftotext", "-raw", os.path.join(RAW, pdf), out], check=True)
        with open(out, encoding="utf-8") as f:
            return f.read()


def find_tokens(pages, section, row_re, n_follow=4):
    """Locate `row_re` within 80 lines after the first line matching `section` (across page breaks);
    return (page_no of the row, tokens of that line + the next n_follow lines)."""
    lines = [(pno, l) for pno, page in enumerate(pages, start=1) for l in page.split("\n")]
    idx = [i for i, (_, l) in enumerate(lines) if re.search(section, l)]
    if not idx:
        return None, []
    start = idx[0]
    for j in range(start, min(start + 80, len(lines))):
        if re.search(row_re, lines[j][1]):
            text = " ".join(l for _, l in lines[j:j + 1 + n_follow])
            return lines[j][0], TOKEN_RE.findall(text)
    return None, []


def contiguous(sub, seq):
    n = len(sub)
    return any(seq[i:i + n] == sub for i in range(len(seq) - n + 1))


def check_probe(pages, probe):
    """probe = (section, row_re, tokens[, n_follow]) or (section, [(row_re, tokens), ...]). Returns (page, status, detail)."""
    section = probe[0]
    if isinstance(probe[1], list):
        subs = probe[1]
    else:
        subs = [(probe[1], probe[2])]
    n_follow = probe[3] if len(probe) > 3 and isinstance(probe[3], int) else 4
    statuses, page = [], None
    for row_re, toks in subs:
        pno, found = find_tokens(pages, section, row_re, n_follow)
        page = page or pno
        if pno is None:
            statuses.append(("not_found", row_re, []))
        elif contiguous(toks, found):
            statuses.append(("match", row_re, found))
        else:
            statuses.append(("mismatch", row_re, found))
    status = "match" if all(s[0] == "match" for s in statuses) else ";".join(s[0] for s in statuses)
    detail = " | ".join(f"{s[1]} -> {' '.join(s[2])}" for s in statuses)
    return page, status, detail


def majority(values):
    for k, v in values.items():
        if isinstance(v, (int, float)) and v > 50:
            return k
    return "no_majority"


def build():
    texts = {w: raw_text(WAVES[w]["file"]).split("\f") for w in WAVES}
    cat_rows, p1, p2 = [], [], []
    for r in ROWS:
        it = ITEMS[r["item"]]
        w = WAVES[r["wave"]]
        fw = r.get("file_wave") or r["wave"]
        src_file = WAVES[fw]["file"]
        page, status, detail = check_probe(texts[fw], r["probe"])
        values = {k: val(v) for k, v in r["values"].items()}
        dk = "" if r["dk"] is None else val(r["dk"])
        truth = it["truth"]
        if r["pc"] is not None:
            pc = r["pc"]
        else:
            pc = sum(values[t] for t in truth.split(" | "))
        cat_rows.append(dict(
            source_id=SOURCE_ID, wave=r["wave"], country_iso3="USA", country_name="United States", item_id=r["item"],
            question_wording=r["wording"] or it["wording"], options=json.dumps(it["options"]),
            pct_per_option=json.dumps(values), pct_dk=dk, pct_correct=pc, public_majority_option=majority(values),
            truth_option=truth, truth_source=it["truth_source"], truth_note=it["note"],
            fieldwork_start=w["start"], fieldwork_end=w["end"], n_country=w["n"], mode=w["mode"],
            source_file=src_file, source_page_or_sheet=f"p{page}" if page else ""))
        p1.append(dict(item_id=r["item"], wave=r["wave"], source_file=src_file, values_as_printed=json.dumps(r["values"]),
                       dk_as_printed="" if r["dk"] is None else r["dk"], refused_as_printed="" if r["refused"] is None else r["refused"],
                       pct_correct_printed_net="" if r["pc"] is None else r["pc"]))
        p2.append(dict(item_id=r["item"], wave=r["wave"], source_file=src_file, page=page, status=status, raw_tokens=detail))
    # numeric
    page, status, detail = check_probe(texts["appc_2023"], CTVOTE9["probe"])
    p2.append(dict(item_id=CTVOTE9["item_id"], wave="appc_2023", source_file=WAVES["appc_2023"]["file"], page=page, status=status, raw_tokens=detail))
    p1.append(dict(item_id=CTVOTE9["item_id"], wave="appc_2023", source_file=WAVES["appc_2023"]["file"],
                   values_as_printed=json.dumps(dict(average="35%", **CTVOTE9["bands"])), dk_as_printed="*", refused_as_printed="", pct_correct_printed_net=""))
    num_row = dict(
        source_id=SOURCE_ID, wave="appc_2023", unit_type="country", unit_id="US", unit_name="United States", item_id=CTVOTE9["item_id"],
        h_value=CTVOTE9["h_mean"], h_stat="mean", h_mean=CTVOTE9["h_mean"], h_median="", h_n=CTVOTE9["n"], pct_dk=STAR,
        t_value=CTVOTE9["t_value"], t_flag=CTVOTE9["t_flag"], t_source=CTVOTE9["t_source"], t_reference_year=CTVOTE9["t_reference_year"],
        truth_type="official", definition_match="approximate", definition_note=CTVOTE9["definition_note"],
        fieldwork_start=WAVES["appc_2023"]["start"], fieldwork_end=WAVES["appc_2023"]["end"],
        source_file=WAVES["appc_2023"]["file"], source_page_or_table=f"p{page} CTVOTE9")

    def write(path, rows):
        with open(os.path.join(HERE, path), "w", newline="", encoding="utf-8") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)
    write("pairs_categorical.csv", cat_rows)
    write("pairs.csv", [num_row])
    os.makedirs(os.path.join(HERE, "transcription"), exist_ok=True)
    write("transcription/pass1_layout.csv", p1)
    write("transcription/pass2_raw_check.csv", p2)
    write_items()
    validate(cat_rows, [num_row], p2)


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def write_items():
    lines = ["# Item dictionary for annenberg_civics_2020_2025 (generated by build.py; edit the ITEMS table there).",
             "# item_type categorical: fixed options or coded open recall, truth = the constitutional answer; analysed as agreement with",
             "# the public majority vs the truth (transform none). The one numeric slider item is in pairs.csv (item_type share).",
             "items:"]
    waves_by_item = {}
    for r in ROWS:
        waves_by_item.setdefault(r["item"], []).append(r["wave"])
    for item_id, it in ITEMS.items():
        lines += [f"  - item_id: {item_id}", f"    wording: {yq(it['wording'])}", f"    response_format: {yq(it['response_format'])}",
                  "    item_type: categorical", "    scale: categorical", "    transform: none", "    truth_type: official",
                  f"    options: {json.dumps(it['options'], ensure_ascii=False)}", f"    truth_option: {yq(it['truth'])}",
                  f"    truth_source: {yq(it['truth_source'])}", f"    waves: {json.dumps(waves_by_item.get(item_id, []))}",
                  f"    notes: {yq(it['note'])}"]
    c = CTVOTE9
    lines += [f"  - item_id: {c['item_id']}", f"    wording: {yq(c['wording'])}", f"    response_format: {yq('0-100 slider or typed number; ' + c['instruction'])}",
              "    item_type: share", "    scale: percent", "    transform: logit", "    truth_type: official",
              f"    truth_source: {yq(c['t_source'])}", "    waves: [\"appc_2023\"]",
              f"    notes: {yq('h is the printed average (35%); banded distribution in transcription/pass1_layout.csv; ' + c['definition_note'])}"]
    with open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def validate(cat_rows, num_rows, p2):
    print(f"1. pairs_categorical.csv: {len(cat_rows)} rows, {len(set(r['item_id'] for r in cat_rows))} items, waves: "
          f"{ {w: sum(1 for r in cat_rows if r['wave'] == w) for w in WAVES} }")
    bad = [r for r in cat_rows if r['truth_option'] == '' or r['pct_correct'] == '']
    print(f"   blank truth_option or pct_correct: {len(bad)}")
    pcs = [float(r['pct_correct']) for r in cat_rows]
    print(f"   pct_correct range: {min(pcs)} to {max(pcs)}")
    out = []
    for r in cat_rows:
        vals = json.loads(r['pct_per_option'])
        if any(v < 0 or v > 100 for v in vals.values()):
            out.append((r['item_id'], r['wave'], 'option out of range'))
        if r['pct_dk'] != '' and not (0 <= float(r['pct_dk']) <= 100):
            out.append((r['item_id'], r['wave'], 'dk out of range'))
    print(f"   values outside [0,100]: {out or 'none'}")
    sums = []
    for r in cat_rows:
        vals = json.loads(r['pct_per_option'])
        s = sum(vals.values())
        if r['item_id'].startswith('appc_first_amendment_') and r['item_id'] != 'appc_first_amendment_count':
            tot = s  # Named + Not named; pct_dk is a subset of Not named
        else:
            tot = s + (float(r['pct_dk']) if r['pct_dk'] != '' else 0)
        if not 96 <= tot <= 104:
            sums.append((r['item_id'], r['wave'], tot))
    print(f"   pct_per_option (+ pct_dk) outside 96-104 (refused excluded): {sums or 'none'}")
    mism = [p for p in p2 if p['status'] != 'match']
    print(f"2. pass 2 (pdftotext -raw) vs pass 1: {len(p2)} rows checked, {len(p2) - len(mism)} match, {len(mism)} not: "
          f"{[(m['item_id'], m['wave'], m['status']) for m in mism] or 'none'}")
    inh = [(r['item_id'], r['wave'], r['public_majority_option']) for r in cat_rows
           if r['public_majority_option'] != 'no_majority' and r['public_majority_option'] not in r['truth_option'].split(' | ')]
    print(f"3. inheritance test cases (public majority on a wrong option): {len(inh)}: {inh}")
    n = num_rows[0]
    print(f"4. pairs.csv: {len(num_rows)} row; h={n['h_value']} t={n['t_value']} ({n['t_flag']}); blank truth: {n['t_value'] == ''}")


if __name__ == "__main__":
    build()
