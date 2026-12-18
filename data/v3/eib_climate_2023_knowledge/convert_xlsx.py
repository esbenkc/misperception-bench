#!/usr/bin/env python3
"""Step 1 of 2 for eib_climate_2023_knowledge: read the EIB aggregated workbook once with openpyxl and write
a long cell table that build.py (stdlib only) reads.

Run from the repo root:
    uv run --with openpyxl python -I data/v3/eib_climate_2023_knowledge/convert_xlsx.py

Input : data/raw/v3/eib_climate_2023_knowledge/eib_climate_survey_6_dataset_all_countries.xlsx
Output: data/v3/eib_climate_2023_knowledge/transcription/xlsx_cells_openpyxl.csv

One output row per (sheet, question block Q2..Q13, printed row, kept column). Kept columns:
  * the 35 country sheets: 'Total' and every column under the group header 'SD4 Region';
  * sheet 'UE27': the 27 country columns under the group header 'Country' (cross-check of the national totals);
  * sheet 'UE USA China India Japan': columns USA, China, India, Japan (cross-check).
All printed rows of a block are kept (for Q10 also the summary rows such as 'Only correct answers').
Values are written with repr() so no precision is lost. Nothing is computed here.
"""
import csv
import os
import re
import sys

import openpyxl
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
XLSX = os.path.join(ROOT, "data", "raw", "v3", "eib_climate_2023_knowledge",
                    "eib_climate_survey_6_dataset_all_countries.xlsx")
OUT = os.path.join(HERE, "transcription", "xlsx_cells_openpyxl.csv")

NON_COUNTRY = ["PR", "UE USA China India Japan", "Countries vs Europe 27", "UE27"]


def kept_columns(sheet, group_row, label_row):
    """Return [(col_index, group, label)] for the columns kept on this sheet."""
    heads = [(j, c) for j, c in enumerate(group_row) if c is not None]
    if sheet == "UE USA China India Japan":
        return [(j, "", c) for j, c in enumerate(group_row) if c in ("USA", "China", "India", "Japan")]
    want = "Country" if sheet == "UE27" else "SD4 Region"
    cols = []
    if sheet != "UE27":
        assert label_row[3] == "Total", (sheet, label_row[:5])
        cols.append((3, "", "Total"))
    for j, c in heads:
        if c.strip() == want:
            nxt = min([k for k, _ in heads if k > j] or [len(label_row)])
            cols += [(k, want, label_row[k]) for k in range(j, nxt) if label_row[k] is not None]
    return cols


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    names = wb.sheetnames
    assert names[:4] == NON_COUNTRY and len(names) == 39, names
    out = []
    for sheet in names:
        if sheet in ("PR", "Countries vs Europe 27"):
            continue
        rows = [list(r) for r in wb[sheet].iter_rows(values_only=True)]
        nblocks = 0
        for i, r in enumerate(rows):
            m = isinstance(r[0], str) and re.match(r"Q(\d+) ", r[0])
            if not m or not 2 <= int(m.group(1)) <= 13:
                continue
            q = "Q" + m.group(1)
            nblocks += 1
            # header: group row = first row after the title with any text in columns >= 3
            h = i + 1
            while not any(c is not None for c in rows[h][3:]):
                h += 1
            if sheet == "UE USA China India Japan":
                group_row, label_row = rows[h], rows[h]
            else:
                group_row, label_row = rows[h], rows[h + 1]
            b = h
            while rows[b][1] != "Unweighted basis":
                b += 1
                assert b < h + 6, (sheet, q)
            cols = kept_columns(sheet, group_row, label_row)
            k = b + 1
            blanks = 0
            while k < len(rows) and blanks < 2:
                lab = rows[k][1]
                if lab is None:
                    # the comparison sheet prints a significance-letter row after each data row
                    blanks += 1
                    k += 1
                    continue
                blanks = 0
                for j, grp, clab in cols:
                    v = rows[k][j]
                    out.append([sheet, q, r[0], k + 1, lab, get_column_letter(j + 1), grp, clab,
                                repr(rows[b][j]), "" if v is None else repr(v)])
                k += 1
        assert nblocks == 12, (sheet, nblocks)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sheet", "question", "block_title", "xlsx_row", "row_label", "xlsx_col", "col_group",
                    "col_label", "unweighted_base", "value"])
        w.writerows(out)
    print(f"wrote {len(out)} cells to {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
