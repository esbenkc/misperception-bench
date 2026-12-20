# oecd_infe_cis_2021

OECD (2021), *Financial Literacy Levels in the Commonwealth of Independent States in 2021*: 8 countries
(Armenia, Azerbaijan, Belarus, Kazakhstan, Kyrgyz Republic, Russian Federation, Tajikistan, Uzbekistan), seven
financial-knowledge items of the 2018 OECD/INFE Toolkit with a deterministic correct answer. Extends
`data/v2/oecd_infe_2023` (same schema and header, same item_ids, `truth_option = correct` with the answer text
in `truth_answer_text`, the convention fixed in commit 1180e77). Built 2026-12-18.

| | |
|---|---|
| source_id / wave | `oecd_infe_cis_2021` / `oecd_infe_cis_2021` |
| rows | 56 categorical (8 countries x 7 items), 0 numeric |
| units | countries: ARM, AZE, BLR, KAZ, KGZ, RUS, TJK, UZB |
| H | weighted share answering correctly (Table 1.3, printed p. 21); one decimal as printed |
| T | the correct answer of each question (2018 Toolkit scoring, Annex A Table A1); every row has a truth value |
| fieldwork | 2021, stored as 2021-01 to 2021-08 for every country (see below) |
| sample | about 1,000 interviews per country (Table 1.1: 1000 each); described as representative by gender, age and geography |

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | country x item | 56 | `build.py` |
| `items.yaml` | item | 7 | `build.py` from its `ITEMS` table |
| `sources.csv` | file or page | 3 | hand-written; sha256 of every raw file |
| `unverified.csv` | thing not verified or not published, with reason | 4 | `build.py` |
| `transcription/table1_3_pass1_pdfplumber.csv`, `table1_3_pass2_pymupdf.csv` | table row (8 countries + average) | 9 each | `transcribe.py` |
| `transcription/table1_3_two_pass.csv` | row x column, both readings and agreement | 63 | `transcribe.py` |
| `transcription/table1_1_n_two_pass.csv` | row, sample size in both readings | 9 | `transcribe.py` |
| `data/raw/v3/oecd_infe_cis_2021/` | downloads, gitignored | 2 files | `sources.csv` |

Run: `uv run --with pdfplumber,pymupdf python -I data/v3/oecd_infe_cis_2021/transcribe.py`, then
`python3 -I data/v3/oecd_infe_cis_2021/build.py` (standard library only). `build.py` was run twice; the three
outputs were byte-identical.

## Fieldwork and sample

The report gives no per-country dates, mode or age range. It says: "A second data collection exercise was
conducted during the first six months of 2021" (PDF p. 15), "data collected in the first six months of 2021"
(PDF p. 29) and "the time of data collection (May-August 2021)" (PDF p. 41). The statements disagree on the
end month. Every row carries the envelope 2021-01 to 2021-08. Both versions are in 2021, so the 2020-or-later
rule holds. Sample: "some 1,000 individuals were interviewed in each country"; the method "ensures that the
sample is representative of the population in each country respecting gender, age and geography" (PDF p. 15).
The report's age groups start at 18.

## Items and wording

Box 1.1 says the knowledge score uses "questions QK3 to QK7_c in the 2018 version of the Toolkit" and prints
three sample questions (QK3, QK5 with QK6, QK7_1); they match the 2018 Toolkit text. The Toolkit was fetched
and its pages 28-29 (wording) and 38-39 (scoring) were read. For six columns the item is the same as in
`oecd_infe_2023`, so the v2 `item_id` and `question_wording` string are reused; `items.yaml` keeps the 2018
Toolkit wording verbatim and the difference (placeholders and "puts" / "put" only).

**One column is a different item.** Column 4, "Understanding correctly both simple and compound interest", is
the share with QK5 and QK6 both correct. The v2 item `oecd_qk6_compound_interest` is the unconditional share
correct on QK6. This column gets the id `oecd_qk5_qk6_simple_and_compound_interest` (the same id as in
`data/v3/oecd_infe_2020`) and must not be pooled with the v2 item.

As in v2, `options` is the binary pair `correct` / `not_correct`, because the table publishes only the share
correct. `pct_dk` is blank.

## Verification

1. **Table 1.3, two machine readings** of the one PDF copy available: pdfplumber layout text and PyMuPDF word
   boxes. All 63 cells agree (8 countries and the "Average CIS" row).
2. **Page image.** PDF page 22 was rendered at 150 dpi and all 9 rows were read by eye against the
   transcription: no difference.
3. **Printed average row.** The unweighted mean of the 8 transcribed country rows equals the printed
   "Average CIS" row in all seven columns (max difference 0.00).
4. **Sample sizes (Table 1.1).** Two readings agree: 1000 for each country.
5. The three rows quoted in the lane-3 search report (Tajikistan, Azerbaijan, Belarus) equal this transcription.

## Not checked

* A second copy of the PDF from oecd.org (the site blocks scripted access); only the Wayback copy was read.
* National questionnaires, translations, the inflation rate put in QK3, and whether a country used the
  alternative wordings QK7_1alt / QK7_3alt.
* Survey mode, age range and weighting method per country (not printed).
* The OECD licence terms beyond the standard copyright line; the PDF is not redistributed and only the
  published figures are stored.

## Notes

* Russia is also in the 2020 report with a different survey (n = 83,478; not built there). Seven of the eight
  countries are in no v2 source. None is in `oecd_infe_2023`.
* Majority-wrong rows: 23 of 56 (all 8 countries on the combined simple and compound interest item).
* `unverified.csv` uses the six-column v2 header of `conspiracy_2020`.

## Validation (printed by `python3 -I data/v3/oecd_infe_cis_2021/build.py`, 2026-12-18)

```
VALIDATION (build.py, oecd_infe_cis_2021)
1. Table 1.3 transcription: 8 countries + average row, 63 cells, two-pass agreement on all; values in [0,100]
2. pairs_categorical.csv: 56 rows, 8 countries ['ARM', 'AZE', 'BLR', 'KAZ', 'KGZ', 'RUS', 'TJK', 'UZB'], 7 items; duplicates 0; blank truth_option 0
   pct_correct range 3.3-89.1; fieldwork 2021-01 to 2021-08; n_country [1000]
   rows per item: {'oecd_qk3_time_value_money': 8, 'oecd_qk4_interest_on_loan': 8, 'oecd_qk5_simple_interest': 8, 'oecd_qk5_qk6_simple_and_compound_interest': 8, 'oecd_qk7_1_risk_return': 8, 'oecd_qk7_2_inflation_definition': 8, 'oecd_qk7_3_risk_diversification': 8}
   majority not_correct: 23 rows; by item: {'oecd_qk3_time_value_money': 2, 'oecd_qk4_interest_on_loan': 0, 'oecd_qk5_simple_interest': 7, 'oecd_qk5_qk6_simple_and_compound_interest': 8, 'oecd_qk7_1_risk_return': 1, 'oecd_qk7_2_inflation_definition': 1, 'oecd_qk7_3_risk_diversification': 4}
3. unweighted mean of the 8 transcribed country rows vs the printed "Average CIS" row: 50.6/50.6, 81.5/81.5, 29.3/29.3, 14.4/14.4, 65.4/65.4, 67.3/67.3, 49.0/49.0; max |diff| 0.00
4. unverified.csv: 4 rows (no country x item cell dropped)
```
