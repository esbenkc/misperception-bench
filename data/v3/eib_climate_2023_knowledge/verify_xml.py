#!/usr/bin/env python3
"""Independent second read for eib_climate_2023_knowledge: read the workbook as a zip of XML files (no
openpyxl) and compare every cell of transcription/xlsx_cells_openpyxl.csv (value, row label in column B,
unweighted base) by its cell reference.

Run from the repo root (stdlib only):
    /usr/bin/python3 -I data/v3/eib_climate_2023_knowledge/verify_xml.py

Writes transcription/xml_second_read_summary.csv (one row per sheet) and
transcription/xml_second_read_spotcheck.csv (20 fixed cells with both readings). Exits non-zero on any mismatch.
"""
import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
XLSX = os.path.join(ROOT, "data", "raw", "v3", "eib_climate_2023_knowledge",
                    "eib_climate_survey_6_dataset_all_countries.xlsx")
CELLS = os.path.join(HERE, "transcription", "xlsx_cells_openpyxl.csv")
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/package/2006/relationships"}

# (sheet, question, row label prefix, column label, occurrence of that column label) - fixed spot-check list
SPOT = [
    ("Germany", "Q4", "China, the United States", "Total", 0),
    ("Germany", "Q5", "The sea level is rising", "Bayern", 0),
    ("France", "Q3", "Human activity", "Total", 0),
    ("France", "Q11", "The total amount of greenhouse", "Bretagne", 0),
    ("Italy", "Q6", "Is worsening world hunger", "Lombardia", 0),
    ("Spain", "Q8", "Has a negative impact", "Cataluña", 0),
    ("Poland", "Q12", "Making changes", "Mazowieckie", 0),
    ("Denmark", "Q4", "China, the United States", "Total", 0),
    ("Malta", "Q2", "A long-term shift", "Total", 0),
    ("USA", "Q2", "A long-term shift", "Total", 0),
    ("USA", "Q5", "The sea level is decreasing", "South Region", 0),
    ("China", "Q4", "China, the United States", "Total", 0),
    ("China", "Q7", "Triggers an increase in migrations", "East", 0),
    ("India", "Q3", "The ozone hole", "Total", 0),
    ("India", "Q13", "False", "Southern Zonal Council", 0),
    ("Japan", "Q9", "Reduce our consumption of dairy", "Kanto", 0),
    ("South Korea", "Q10", "Reducing the speed limit", "Total", 0),
    ("UAE", "Q10", "Watching fewer videos online", "Dubai", 0),
    ("UK", "Q6", "Has no influence on world hunger", "Scotland", 0),
    ("Canada", "Q12", "Getting rid of everything", "Quebec", 0),
]


def col_row(ref):
    m = re.match(r"([A-Z]+)(\d+)$", ref)
    return m.group(1), int(m.group(2))


def main():
    z = zipfile.ZipFile(XLSX)
    sst = []
    for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
        sst.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    sheets = {}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        target = rels[s.get("{%s}id" % NS["r"])]
        sheets[s.get("name")] = "xl/" + target.lstrip("/").replace("xl/", "")

    want = {}
    with open(CELLS, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        want.setdefault(r["sheet"], []).append(r)

    summary, mismatches, lookup = [], [], {}
    for sheet in sorted(want):
        cells = {}
        for c in ET.fromstring(z.read(sheets[sheet])).iter("{%s}c" % NS["m"]):
            v = c.find("m:v", NS)
            if v is None:
                continue
            cells[c.get("r")] = sst[int(v.text)] if c.get("t") == "s" else v.text
        base_row = {}
        n = bad = 0
        for r in want[sheet]:
            row = int(r["xlsx_row"])
            ref = f'{r["xlsx_col"]}{row}'
            raw = cells.get(ref)
            n += 1
            if r["value"].startswith("'"):
                # text cell (Spain, Melilla: base 0, the workbook prints a blank string)
                ok = raw is not None and repr(raw) == r["value"]
            else:
                ok = (raw is None and r["value"] == "") or (
                    raw is not None and r["value"] != "" and float(raw) == float(r["value"]))
            ok = ok and cells.get(f"B{row}") == r["row_label"]
            # unweighted base: nearest 'Unweighted basis' row above in the XML
            if (sheet, r["question"]) not in base_row:
                b = row
                while cells.get(f"B{b}") != "Unweighted basis":
                    b -= 1
                base_row[(sheet, r["question"])] = b
            b = base_row[(sheet, r["question"])]
            ok = ok and float(cells[f'{r["xlsx_col"]}{b}']) == float(r["unweighted_base"])
            if not ok:
                bad += 1
                mismatches.append((sheet, ref, raw, r["value"]))
            lookup.setdefault((sheet, r["question"], r["col_label"]), []).append((r, ref, raw))
        summary.append([sheet, sheets[sheet], n, bad])

    with open(os.path.join(HERE, "transcription", "xml_second_read_summary.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sheet", "xml_part", "cells_compared", "mismatches"])
        w.writerows(summary)
    with open(os.path.join(HERE, "transcription", "xml_second_read_spotcheck.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sheet", "question", "row_label", "col_label", "cell_ref", "value_openpyxl", "value_xml",
                    "pct_1dp", "agree"])
        for sheet, q, lab, col, _ in SPOT:
            hits = [(r, ref, raw) for r, ref, raw in lookup[(sheet, q, col)] if r["row_label"].startswith(lab)]
            assert hits, (sheet, q, lab, col)
            r, ref, raw = hits[0]
            w.writerow([sheet, q, r["row_label"], col, ref, r["value"], raw,
                        f"{round(float(raw) * 100, 1):.1f}", float(raw) == float(r["value"])])
    total = sum(s[2] for s in summary)
    print(f"second read (zipfile + XML): {total} cells in {len(summary)} sheets, {len(mismatches)} mismatches")
    for m in mismatches[:20]:
        print("  MISMATCH", m)
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
