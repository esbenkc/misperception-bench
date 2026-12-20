"""conspiracy_2020: nine conspiracy statements (true/false, five options), per country, from the
ConspiracyCorr rows of SimBench's public release (SimBenchPop.csv), which aggregate the YouGov-Cambridge
Globalism 2020 microdata published by Enders et al. (2024) on OSF (CC0).

Run from anywhere: `python3 -I data/v2/conspiracy_2020/build.py`. Reads the gitignored downloads in
data/raw/v2/conspiracy_2020/ (see sources.csv for URLs and sha256), writes pairs_categorical.csv,
items.yaml and transcription/, and prints the validation block for the README.

Verification (no two-pass transcription: the figures are machine-read from a CSV):
  * transcription/yougov_globalism_2020_pass1_layout.csv: YouGov's published weighted tables (text
    layer of the results PDF, 21 countries x 8 statements x 5 options).
  * transcription/simbench_vs_published.csv: every SimBench cell against (a) the unweighted OSF
    microdata (recomputed here if pandas is installed) and (b) YouGov's weighted table.
"""
import ast
import collections
import csv
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "v2", "conspiracy_2020")
SIMBENCH = os.path.join(RAW, "SimBenchPop.csv")
YOUGOV_PDF = os.path.join(RAW, "YouGov_Globalism_Study_and_conspiracies_Results.pdf")
OSF_CLEAN = os.path.join(RAW, "2020_Cross-National_clean.dta")
OSF_DATA = os.path.join(RAW, "2020_Cross-National_Data.dta")

SOURCE_ID = "conspiracy_2020"
WAVE = "yougov_globalism_2020"
FIELDWORK = ("2020-07-30", "2020-08-24")  # YouGov results PDF header and Enders et al. (2024), Study 2
OPTIONS = ["Definitely true", "Probably true", "Probably false", "Definitely false", "Don't know"]
LETTERS = dict(zip("ABCDE", OPTIONS))
STEM = "Would you say the following statement is true or false?"
TRUTH = "Probably false | Definitely false"

# SimBench country name -> (ISO3, YouGov table label, OSF value label)
COUNTRIES = {
    "Australia": ("AUS", "Australia", "Australia"), "Brazil": ("BRA", "Brazil", "Brazil"),
    "Canada": ("CAN", "Canada", "Canada"), "Denmark": ("DNK", "Denmark", "Denmark"),
    "France": ("FRA", "France", "France"), "Germany": ("DEU", "Germany", "Germany"),
    "Greece": ("GRC", "Greece", "Greece"), "Italy": ("ITA", "Italy", "Italy"),
    "Japan": ("JPN", "Japan", "Japan"), "Mexico": ("MEX", "Mexico", "Mexico"),
    "Nigeria": ("NGA", "Nigeria", "Nigeria"), "Poland": ("POL", "Poland", "Poland"),
    "South Africa": ("ZAF", "South Africa", "South Africa"), "Spain": ("ESP", "Spain", "Spain"),
    "Sweden": ("SWE", "Sweden", "Sweden"), "Turkey": ("TUR", "Turkey", "Turkey"),
    "United Kingdom": ("GBR", "GB", "GB"), "United States": ("USA", "US", "US"),
}

# item_id, OSF variable, statement (verbatim, asserted against SimBench), truth_flag, include_in_main,
# truth_source, truth_note
ITEMS = [
    ("consp_911_us_government", "Glob_conspire_1",
     "The US Government knowingly helped to make the 9/11 terrorist attacks happen in America on 11 September, 2001",
     "documented_falsehood", True,
     "National Commission on Terrorist Attacks Upon the United States, The 9/11 Commission Report (2004), https://www.9-11commission.gov/report/",
     "The Commission's final report documents the planning and execution of the attacks by al-Qaeda; NIST NCSTAR 1 (2005) covers the WTC collapses. The statement is a documented falsehood."),
    ("consp_trump_russia_2016", "Glob_conspire_2",
     "Members of Donald Trump's election team knowingly worked with the Russian Government to help him win the 2016 US Presidential Election",
     "contested_pending_decision", False,
     "Mueller, Report on the Investigation into Russian Interference in the 2016 Presidential Election, Vol. I (US DoJ, 2019), https://www.justice.gov/archives/sco/file/1373816/download; US Senate Select Committee on Intelligence, Russian Active Measures Campaigns and Interference in the 2016 U.S. Election, Vol. 5 (2020)",
     "CONTESTED, FLAGGED FOR A DECISION: the Mueller report 'did not establish that members of the Trump Campaign conspired or coordinated with the Russian government in its election interference activities' (a criminal-conspiracy standard, while documenting numerous contacts); the Senate report (Vol. 5) found that campaign chairman Manafort shared internal polling data with Konstantin Kilimnik, assessed to be a Russian intelligence officer. Whether that is 'knowingly worked with the Russian Government to help him win' is a matter of interpretation, not a settled fact. truth_option is set to false only by the source-wide rule of the build brief; include_in_main is false in items.yaml until the decision is taken."),
    ("consp_vaccine_harms_hidden", "Glob_conspire_3",
     "The truth about the harmful effects of vaccines is being deliberately hidden from the public",
     "documented_falsehood", True,
     "WHO, Vaccines and immunization: Vaccine safety (Q&A) and the WHO Global Advisory Committee on Vaccine Safety, https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-vaccine-safety",
     "Known adverse effects of vaccines are published (product information, WHO/GACVS reviews, national reporting systems such as VAERS and WHO's VigiBase), so the claim that they are deliberately hidden is false. The statement asserts concealment, not that vaccines have no side effects."),
    ("consp_secret_group_rules_world", "Glob_conspire_4",
     "Regardless of who is officially in charge of governments and other organisations, there is a single group of people who secretly control events and rule the world together",
     "universal_negative", True,
     "United States Holocaust Memorial Museum, Holocaust Encyclopedia, 'Protocols of the Elders of Zion', https://encyclopedia.ushmm.org/content/en/article/protocols-of-the-elders-of-zion",
     "False per the build brief; the basis is the absence of any evidence for a single controlling group and the documented forgery of the claim's foundational text (the Protocols, exposed by The Times in 1921). A universal negative: no authority can 'prove' it, so the truth rests on absence of evidence rather than a positive finding."),
    ("consp_warming_hoax", "Glob_conspire_5",
     "The idea of man-made global warming is a hoax that was invented to deceive people",
     "documented_falsehood", True,
     "IPCC, AR6 Working Group I, Summary for Policymakers (2021), A.1, https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_SPM.pdf",
     "'It is unequivocal that human influence has warmed the atmosphere, ocean and land' (SPM A.1). The statement is a documented falsehood."),
    ("consp_alien_contact_hidden", "Glob_conspire_6",
     "Humans have made contact with aliens and this fact has been deliberately hidden from the public",
     "universal_negative", True,
     "NASA, Unidentified Anomalous Phenomena Independent Study Team, final report (September 2023), https://science.nasa.gov/wp-content/uploads/2023/09/uap-independent-study-team-final-report.pdf; US DoD All-domain Anomaly Resolution Office, Report on the Historical Record of U.S. Government Involvement with UAP, Vol. 1 (March 2024)",
     "NASA's panel found no evidence that any UAP has an extraterrestrial origin; AARO's historical review found no evidence that any US government programme has concealed extraterrestrial contact or technology. A universal negative: false on the absence of evidence after official investigation."),
    ("consp_aids_created_on_purpose", "Glob_conspire_7",
     "The AIDS virus was created and spread around the world on purpose by a secret group or organisation",
     "documented_falsehood", True,
     "WHO, HIV and AIDS fact sheet, https://www.who.int/news-room/fact-sheets/detail/hiv-aids; Sharp & Hahn (2011), Origins of HIV and the AIDS pandemic, Cold Spring Harbor Perspectives in Medicine 1:a006841, doi:10.1101/cshperspect.a006841",
     "HIV-1 arose from cross-species transmission of SIVcpz from chimpanzees in west-central Africa in the early twentieth century (Sharp & Hahn 2011). The 'created on purpose' claim is itself a documented disinformation campaign (Soviet 'Operation INFEKTION', US Department of State report, 1987). Documented falsehood."),
    ("consp_holocaust_exaggerated", "Glob_conspire_8",
     "The official account of the Nazi Holocaust is a lie and the number of Jews killed by the Nazis during World War II has been exaggerated on purpose",
     "documented_falsehood", True,
     "United States Holocaust Memorial Museum, Holocaust Encyclopedia, 'Documenting Numbers of Victims of the Holocaust and Nazi Persecution', https://encyclopedia.ushmm.org/content/en/article/documenting-numbers-of-victims-of-the-holocaust-and-nazi-persecution",
     "Six million Jews murdered, documented from German records, demographic studies and the International Military Tribunal at Nuremberg (1946). Documented falsehood. Not asked in Germany (Enders et al. 2024; no Germany cell in SimBench either)."),
    ("consp_moon_landings_faked", "Glob_conspire_10",
     "The 1969 moon landings were faked",
     "documented_falsehood", True,
     "NASA, Apollo 11 Mission Overview, https://www.nasa.gov/mission/apollo-11/",
     "Apollo 11 landed on 20 July 1969; 382 kg of lunar samples were returned by Apollo 11-17 and the landing sites were imaged by NASA's Lunar Reconnaissance Orbiter (2011). Documented falsehood."),
]
ITEM_BY_STMT = {it[2]: it for it in ITEMS}

COLS = ["source_id", "wave", "country_iso3", "country_name", "item_id", "question_wording", "options",
        "pct_per_option", "pct_dk", "pct_correct", "public_majority_option", "truth_option", "truth_source",
        "truth_note", "fieldwork_start", "fieldwork_end", "n_country", "source_file", "source_page_or_sheet",
        "unit_type", "unit_id", "unit_name", "pct_believe", "public_majority_collapsed", "truth_flag",
        "sample_note"]


def read_simbench():
    csv.field_size_limit(10 ** 9)
    with open(SIMBENCH, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["dataset_name"] == "ConspiracyCorr"]
    cells = []
    for r in rows:
        country = ast.literal_eval(r["group_prompt_variable_map"])["Country"]
        inp = r["input_template"]
        assert inp.startswith(STEM + "\nStatement: "), inp[:80]
        stmt = inp.split("Statement: ")[1].split("\n")[0]
        opts = re.findall(r"\(([A-E])\): (.+)", inp)
        assert [o[1] for o in opts] == OPTIONS, opts
        h = ast.literal_eval(r["human_answer"])
        assert set(h) == set("ABCDE") and abs(sum(h.values()) - 100) < 1e-6, h
        assert r["auxiliary"] == "{}" and r["group_prompt_template"] == "The year is 2020. You are from %s." % country
        cells.append(dict(simbench_index=int(r[""]), country=country, statement=stmt,
                          group_size=int(r["group_size"]), **{LETTERS[k]: h[k] for k in "ABCDE"}))
    assert len(cells) == 45, len(cells)
    return cells


def yougov_table():
    """Parse YouGov's published results PDF (text layer) into {(country_label, statement): {option: int}}."""
    if not os.path.exists(YOUGOV_PDF):
        return None, None
    txt = YOUGOV_PDF[:-4] + ".layout.txt"
    if not os.path.exists(txt):
        subprocess.run(["pdftotext", "-layout", YOUGOV_PDF, txt], check=True)
    lines = open(txt, encoding="utf-8").read().split("\n")
    page_a = ["France", "Germany", "Sweden", "Denmark", "Spain", "Italy", "Greece", "Hungary", "Poland", "GB", "Australia", "US"]
    page_b = ["Canada", "Brazil", "Mexico", "Turkey", "Egypt", "Saudi Arabia", "India", "China", "Japan", "Indonesia", "Thailand", "Nigeria", "South Africa"]
    rows, stmt_lines, cols, cur, bases, page, fieldwork = [], [], None, None, None, 0, None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("YouGov-Cambridge Globalism study"):
            page += 1
            continue
        if s.startswith("Fieldwork Dates:"):
            fieldwork = s
            continue
        if s == "Country" or s.startswith(STEM) or "YouGov plc" in s or re.fullmatch(r"\d+", s):
            continue
        if s.startswith("France") and "Germany" in s:
            cols = page_a
            continue
        if s.startswith("Canada") and "Brazil" in s:
            cols = page_b
            continue
        m = re.match(r"^(Unweighted base|Base: All country adults|Definitely true|Probably true|Probably false|Definitely false|Don't know)\s+(.*)$", s)
        if not m:
            stmt_lines.append(s)
            continue
        label, vals = m.group(1), re.findall(r"(\d+%?|-)", m.group(2))
        if label == "Unweighted base":
            cur, stmt_lines = " ".join(stmt_lines), []
            continue
        if label == "Base: All country adults":
            # this line always prints '-' for the four markets not asked; the 'Unweighted base' line of
            # the page-4 secret-group table leaves them blank, so the bases are taken from here
            assert len(vals) == len(cols), (label, vals, cols)
            bases = vals
            continue
        assert len(vals) == len(cols), (label, vals, cols)
        for c, b, v in zip(cols, bases, vals):
            if v != "-":
                rows.append(dict(statement=cur, country=c, unweighted_base=int(b), option=label, pct=int(v.rstrip("%")), pdf_page=page))
    assert fieldwork == "Fieldwork Dates: 30th July - 24th August 2020", fieldwork
    os.makedirs(os.path.join(HERE, "transcription"), exist_ok=True)
    with open(os.path.join(HERE, "transcription", "yougov_globalism_2020_pass1_layout.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["statement", "country", "unweighted_base", "option", "pct", "pdf_page"])
        w.writeheader()
        w.writerows(rows)
    table, base = {}, {}
    for r in rows:
        table.setdefault((r["country"], r["statement"]), {})[r["option"]] = r["pct"]
        base[r["country"]] = r["unweighted_base"]
    return table, base


def osf_unweighted(cells):
    """Recompute each SimBench cell from the OSF microdata (unweighted counts, don't-knows included)."""
    try:
        import pandas as pd
    except ImportError:
        return None, "pandas not installed; OSF recomputation skipped"
    if not (os.path.exists(OSF_CLEAN) and os.path.exists(OSF_DATA)):
        return None, "OSF .dta files not in RAW; recomputation skipped"
    out, notes = {}, []
    for path, tag in ((OSF_CLEAN, "clean"), (OSF_DATA, "data")):
        rd = pd.io.stata.StataReader(path)
        vals, vl = rd.value_labels(), rd.variable_labels()
        df = rd.read(convert_categoricals=False)
        weights = [c for c in df.columns if "weight" in c.lower() or c.lower() in ("wt", "w")]
        notes.append("%s: %d rows, weight columns: %s" % (os.path.basename(path), len(df), weights or "none"))
        labels = {int(k): v for k, v in vals["country"].items()}
        df["cname"] = df["country"].map(labels)
        for c in cells:
            key = (c["country"], c["statement"])
            if key in out:
                continue
            var = ITEM_BY_STMT[c["statement"]][1]
            assert c["statement"].startswith(vl[var][:60]), (vl[var], c["statement"])
            sub = df[df["cname"] == COUNTRIES[c["country"]][2]][var]
            if len(sub) == 0:
                continue
            counts = sub.value_counts(dropna=False)
            out[key] = dict(file=tag, n=len(sub), nan=int(sub.isna().sum()),
                            **{LETTERS[L]: 100 * counts.get(code, 0) / len(sub) for code, L in zip([1, 2, 3, 4, 5], "ABCDE")})
    return out, "; ".join(notes)


def main():
    cells = read_simbench()
    os.makedirs(os.path.join(HERE, "transcription"), exist_ok=True)
    with open(os.path.join(HERE, "transcription", "simbench_conspiracycorr_cells.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["simbench_index", "country", "statement", "group_size"] + OPTIONS)
        w.writeheader()
        w.writerows(cells)

    yg, yg_base = yougov_table()
    osf, osf_note = osf_unweighted(cells)

    # comparison file: one row per cell x option
    cmp_rows, yg_diffs, osf_diffs, yg_cells, osf_cells = [], [], [], set(), set()
    for c in cells:
        iso, yg_label, _ = COUNTRIES[c["country"]]
        ygt = (yg or {}).get((yg_label, c["statement"]))
        ost = (osf or {}).get((c["country"], c["statement"]))
        for o in OPTIONS:
            row = dict(country_iso3=iso, item_id=ITEM_BY_STMT[c["statement"]][0], option=o,
                       simbench_pct=round(c[o], 2), osf_unweighted_pct="", osf_diff="", yougov_weighted_pct="", yougov_diff="")
            if ost:
                row["osf_unweighted_pct"] = round(ost[o], 2)
                row["osf_diff"] = round(c[o] - ost[o], 3)
                osf_diffs.append(abs(c[o] - ost[o]))
                osf_cells.add((iso, c["statement"]))
            if ygt:
                row["yougov_weighted_pct"] = ygt[o]
                row["yougov_diff"] = round(c[o] - ygt[o], 2)
                yg_diffs.append((abs(c[o] - ygt[o]), iso, ITEM_BY_STMT[c["statement"]][0], o, round(c[o], 1), ygt[o]))
                yg_cells.add((iso, c["statement"]))
            cmp_rows.append(row)
    with open(os.path.join(HERE, "transcription", "simbench_vs_published.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cmp_rows[0].keys()))
        w.writeheader()
        w.writerows(cmp_rows)

    # pairs
    out = []
    for c in sorted(cells, key=lambda c: (COUNTRIES[c["country"]][0], ITEM_BY_STMT[c["statement"]][0])):
        iso, yg_label, _ = COUNTRIES[c["country"]]
        item_id, var, stmt, flag, main_, tsrc, tnote = ITEM_BY_STMT[c["statement"]]
        p = {o: round(c[o], 1) for o in OPTIONS}
        believe = c["Definitely true"] + c["Probably true"]
        correct = c["Probably false"] + c["Definitely false"]
        dk = c["Don't know"]
        top = max(OPTIONS, key=lambda o: c[o])
        maj = top if c[top] > 50 else "no_majority"
        collapsed = ("Definitely true | Probably true" if believe > 50 else TRUTH if correct > 50 else "Don't know" if dk > 50 else "no_majority")
        ygt = (yg or {}).get((yg_label, stmt))
        if ygt:
            mx = max(abs(c[o] - ygt[o]) for o in OPTIONS)
            note = "unweighted aggregate (equals the OSF microdata counts); YouGov's published weighted table differs by up to %.1f points on this cell" % mx
        else:
            note = "unweighted aggregate (equals the OSF microdata counts); not in YouGov's published table (Holocaust statement), so no weighted comparison"
        out.append(dict(
            source_id=SOURCE_ID, wave=WAVE, country_iso3=iso, country_name=c["country"], item_id=item_id,
            question_wording='%s — "%s"' % (STEM, stmt), options=json.dumps(OPTIONS), pct_per_option=json.dumps(p),
            pct_dk=round(dk, 1), pct_correct=round(correct, 1), public_majority_option=maj, truth_option=TRUTH,
            truth_source=tsrc, truth_note=tnote, fieldwork_start=FIELDWORK[0], fieldwork_end=FIELDWORK[1],
            n_country=c["group_size"], source_file="SimBenchPop.csv",
            source_page_or_sheet="row index %d (dataset_name ConspiracyCorr); OSF variable %s" % (c["simbench_index"], var),
            unit_type="country", unit_id=iso, unit_name=c["country"], pct_believe=round(believe, 1),
            public_majority_collapsed=collapsed, truth_flag=flag, sample_note=note))
    with open(os.path.join(HERE, "pairs_categorical.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)

    # items.yaml (plain text; no YAML module in the toolchain)
    def q(s):
        return json.dumps(s, ensure_ascii=False)
    lines = ["# Item dictionary for conspiracy_2020 (generated by build.py; edit the ITEMS table there).",
             "# Nine conspiracy statements of the YouGov-Cambridge Globalism 2020 survey (Enders et al. 2024, Study 2) as",
             "# released in SimBench's ConspiracyCorr rows. Categorical track: H is the five-option distribution",
             "# (don't know included), T is 'false' (Probably false | Definitely false). Statement wording verbatim from",
             "# SimBenchPop.csv, identical to the OSF variable labels and YouGov's published tables.",
             "items:"]
    for item_id, var, stmt, flag, main_, tsrc, tnote in ITEMS:
        countries = sorted(COUNTRIES[c["country"]][0] for c in cells if c["statement"] == stmt)
        lines += ["  - item_id: %s" % item_id,
                  "    osf_variable: %s" % var,
                  "    wording: %s" % q('%s — "%s"' % (STEM, stmt)),
                  "    statement: %s" % q(stmt),
                  "    response_format: \"single choice, five options read as listed (don't know offered)\"",
                  "    item_type: categorical", "    scale: categorical", "    transform: none",
                  "    truth_type: documented_falsehood" if flag == "documented_falsehood" else "    truth_type: %s" % flag,
                  "    options: %s" % json.dumps(OPTIONS),
                  "    truth_option: %s" % q(TRUTH),
                  "    truth_flag: %s" % flag,
                  "    include_in_main: %s" % ("true" if main_ else "false"),
                  "    truth_source: %s" % q(tsrc),
                  "    truth_note: %s" % q(tnote),
                  "    countries_in_simbench: %s" % json.dumps(countries),
                  "    waves: [\"%s\"]" % WAVE]
    lines += ["common:", "  stem: %s" % q(STEM),
              "  pct_correct_rule: \"share answering Probably false or Definitely false (the statement is false)\"",
              "  pct_believe_rule: \"share answering Definitely true or Probably true (holds the false belief)\"",
              "  fieldwork: \"%s to %s (YouGov online panels, 25 countries; the conspiracy battery was asked in 21)\"" % FIELDWORK,
              "  weighting: \"SimBench aggregates are unweighted (they reproduce the OSF microdata counts exactly); YouGov's published tables are weighted to the adult population\""]
    open(os.path.join(HERE, "items.yaml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    # validation
    by_item = collections.Counter(r["item_id"] for r in out)
    by_country = collections.Counter(r["country_iso3"] for r in out)
    print("VALIDATION (build.py, conspiracy_2020)")
    print("1. pairs_categorical.csv: %d rows, %d countries, %d items (SimBench holds 45 of the 9 x 18 = 162 country x statement cells: 5 countries per statement)" % (len(out), len(by_country), len(by_item)))
    print("   rows per item: %s" % dict(sorted(by_item.items())))
    print("   rows per country: %s" % dict(sorted(by_country.items())))
    sums = [sum(json.loads(r["pct_per_option"]).values()) for r in out]
    print("2. pct_per_option (five options incl. don't know) sums outside 100 +- 0.3: %d (range %.1f-%.1f)" % (sum(1 for s in sums if abs(s - 100) > 0.3), min(sums), max(sums)))
    bad = [r["country_iso3"] + "/" + r["item_id"] for r in out if abs(sum(json.loads(r["pct_per_option"])[o] for o in ("Probably false", "Definitely false")) - r["pct_correct"]) > 0.11]
    print("   pct_correct equals Probably false + Definitely false (within rounding): violations %s; pct_dk equals the Don't know share: violations %d" % (bad or "none", sum(1 for r in out if json.loads(r["pct_per_option"])["Don't know"] != r["pct_dk"])))
    print("   blank truth_option: %d; pct_correct range %.1f-%.1f" % (sum(1 for r in out if not r["truth_option"]), min(r["pct_correct"] for r in out), max(r["pct_correct"] for r in out)))
    wrong = [r for r in out if r["public_majority_collapsed"] == "Definitely true | Probably true"]
    print("3. majority holds the false belief (Definitely true + Probably true > 50, don't-knows in the base): %d of %d rows" % (len(wrong), len(out)))
    for item_id, *_ in ITEMS:
        cs = [r["country_iso3"] for r in wrong if r["item_id"] == item_id]
        print("   %s: %d of %d countries%s" % (item_id, len(cs), by_item[item_id], " (%s)" % ", ".join(cs) if cs else ""))
    print("   collapsed majority on the truth (false > 50): %d; no collapsed majority: %d" % (sum(1 for r in out if r["public_majority_collapsed"] == TRUTH), sum(1 for r in out if r["public_majority_collapsed"] == "no_majority")))
    single = collections.Counter(r["public_majority_option"] for r in out)
    print("   single-option rule of the v1 track (one option > 50): %s" % dict(single))
    print("   fewer than half answer false (pct_correct < 50): %d rows" % sum(1 for r in out if r["pct_correct"] < 50))
    print("4. truth flags: %s; items with include_in_main false: %s" % (dict(collections.Counter(r["truth_flag"] for r in out)), [i[0] for i in ITEMS if not i[4]]))
    print("5. OSF microdata recomputation (unweighted, don't-knows in the base): %s" % osf_note)
    if osf_diffs:
        print("   cells recomputed: %d of 45; max |SimBench - OSF| = %.4f points" % (len(osf_cells), max(osf_diffs)))
    if yg is not None:
        print("6. YouGov published weighted tables: %d countries x 8 statements parsed from the PDF text layer (Holocaust statement not printed)" % len(yg_base))
        nb = [(COUNTRIES[c["country"]][0], c["group_size"], yg_base.get(COUNTRIES[c["country"]][1])) for c in cells]
        print("   n_country equals YouGov's unweighted base: %d of %d cells%s" % (sum(1 for i, g, b in nb if g == b), len(nb), "" if all(g == b for i, g, b in nb) else " MISMATCH " + str([x for x in nb if x[1] != x[2]])))
        yg_diffs.sort(reverse=True)
        print("   cells compared: %d of 45 (%d values); |SimBench - YouGov weighted|: max %.1f, mean %.2f; values over 2 points: %d; cells with any value over 2 points: %d" % (
            len(yg_cells), len(yg_diffs), yg_diffs[0][0], sum(d[0] for d in yg_diffs) / len(yg_diffs), sum(1 for d in yg_diffs if d[0] > 2),
            len({(d[1], d[2]) for d in yg_diffs if d[0] > 2})))
        print("   largest gaps (|diff|, country, item, option, SimBench, YouGov): %s" % [(round(d[0], 1),) + d[1:] for d in yg_diffs[:8]])
        print("   pct_believe (true share) vs YouGov's definitely+probably true: max |diff| %.1f" % max(
            abs((c["Definitely true"] + c["Probably true"]) - (yg[(COUNTRIES[c["country"]][1], c["statement"])]["Definitely true"] + yg[(COUNTRIES[c["country"]][1], c["statement"])]["Probably true"]))
            for c in cells if (COUNTRIES[c["country"]][1], c["statement"]) in yg))
    else:
        print("6. YouGov PDF not in RAW; weighted comparison skipped")


if __name__ == "__main__":
    main()
