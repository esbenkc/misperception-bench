# oecd_infe_2020

OECD/INFE 2020 International Survey of Adult Financial Literacy (OECD, June 2020): 26 countries and
economies, seven financial-knowledge items of the 2018 OECD/INFE Toolkit with a deterministic correct answer.
Extends `data/v2/oecd_infe_2023` (same schema and header, same item_ids, `truth_option = correct` with the
answer text in `truth_answer_text`, the convention fixed in commit 1180e77). Built 2026-12-18.

**Key finding: only 2 of the 26 countries pass the repo's fieldwork rule.** The report prints no per-country
fieldwork dates. Its only statement is footnote 22 (printed p. 53): the scores "were calculated from data
collected throughout 2019 and the first quarter of 2020". A country is built only when a national source that
was opened gives fieldwork in 2020. That holds for the Czech Republic (January 2020) and Italy (January to
February 2020). Portugal straddles the line (13 December 2019 to 4 February 2020) and is not built. The other
23 countries are not built. All 179 printed cells are transcribed and verified in `transcription/`, so more
countries can be added when their fieldwork dates are found.

| | |
|---|---|
| source_id / wave | `oecd_infe_2020` / `oecd_infe_2020` |
| rows | 14 categorical (2 countries x 7 items), 0 numeric |
| units | countries: CZE, ITA |
| H | weighted share answering correctly (Table 3, printed p. 20); one decimal as printed |
| T | the correct answer of each question (2018 Toolkit scoring, Annex A Table A1); every row has a truth value |
| fieldwork | CZE 2020-01; ITA 2020-01 to 2020-02 (national sources, see `transcription/fieldwork_evidence.csv`) |
| sample | national adult samples (CZE n = 1003; ITA n = 2036, ages 18-79 per the Bank of Italy) |

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | country x item | 14 | `build.py` |
| `items.yaml` | item | 7 | `build.py` from its `ITEMS` table |
| `sources.csv` | file or page | 7 | hand-written; sha256 of every raw file |
| `unverified.csv` | country not built, with the printed figures and the reason | 24 | `build.py` |
| `transcription/table3_pass1_pdfplumber.csv` | country (Table 3 as read by pdfplumber from the Wayback copy) | 26 | `transcribe.py` |
| `transcription/table3_pass2_pymupdf.csv` | country (Table 3 as read by PyMuPDF from the oecd.org copy) | 26 | `transcribe.py` |
| `transcription/table3_two_pass.csv` | country x column, both readings and agreement | 182 | `transcribe.py` |
| `transcription/table1_n_two_pass.csv` | country, sample size in both readings | 26 | `transcribe.py` |
| `transcription/fieldwork_evidence.csv` | country with a national fieldwork source (quote, page) | 3 | hand-written |
| `data/raw/v3/oecd_infe_2020/` | downloads, gitignored | 7 files | `sources.csv` |

Run: `uv run --with pdfplumber,pymupdf python -I data/v3/oecd_infe_2020/transcribe.py` (reads the two PDFs,
writes `transcription/table*.csv`), then `python3 -I data/v3/oecd_infe_2020/build.py` (standard library only;
reads `transcription/`, writes `pairs_categorical.csv`, `items.yaml`, `unverified.csv`). `build.py` was run
twice; the three outputs were byte-identical.

## Items and wording

Table 3's seven columns are QK3 to QK7_3 of the 2018 Toolkit. The 2018 Toolkit was fetched (Wayback copy) and
its pages 28-29 (wording) and 38-39 (scoring) were read. For six columns the item is the same as in
`oecd_infe_2023`, so the v2 `item_id` and the v2 `question_wording` string are reused. `items.yaml` keeps the
2018 Toolkit wording verbatim (`wording_2018_toolkit`) and the difference (`wording_difference_to_v2`). The
differences are placeholders (`<brothers>`, `<X> percent`, `<friend/acquaintance>`, `<no fee, tax free>`)
and "puts" / "put"; the three true/false statements are identical.

**One column is a different item.** Column 4, "Understanding correctly both simple and compound interest", is
the share with QK5 and QK6 both correct (the Toolkit's scoring of QK6). The v2 item
`oecd_qk6_compound_interest` is the unconditional share correct on QK6. So this column gets the new id
`oecd_qk5_qk6_simple_and_compound_interest` and must not be pooled with the v2 item. The 2020 report does not
print the unconditional share.

Notes printed under Table 3, for countries that are not built: Colombia and Peru changed QK4 to a yes/no
question; Thailand used the 2015 Toolkit and reworded the inflation item ("Did you know that inflation is the
rise in the price of goods/services?"); Malta asked only 4 knowledge questions and its survey "was carried out
in between OECD's 2016 and 2018 survey cycles"; France collected the knowledge items only.

As in v2, `options` is the binary pair `correct` / `not_correct`, because the table publishes only the share
correct. `pct_dk` is blank.

## Verification

1. **Table 3, two machine readings.** Pass 1: pdfplumber layout text of the Wayback copy. Pass 2: PyMuPDF word
   boxes of the oecd.org copy (a different file with a different hash). All 179 printed cells agree, and both
   readings leave the same 3 Malta cells empty. Ten cells print with a stray space in the text layer
   (three for Malaysia, e.g. "77 .6", and the seven of the Thailand row); `transcribe.py` joins them, and the page image confirms the values.
2. **Page image.** PDF page 22 was rendered at 150 dpi and all 26 country rows were read by eye against the
   transcription: no difference.
3. **Printed average row.** The unweighted mean of the transcribed rows reproduces the printed "Average" row
   for all seven columns (59.9, 84.4, 57.1, 26.3, 77.1, 78.0, 58.9; the last three exclude Malta, as the note says).
4. **Sample sizes (Table 1).** Two readings agree for 24 countries, including both built ones. Slovenia (1019)
   and Thailand (11129) print with a stray space; pass 1 does not parse them, pass 2 and the page image do.
   Neither country is built.
5. **Fieldwork.** The quotes in `transcription/fieldwork_evidence.csv` were read in the saved documents
   (Bank of Italy paper PDF p. 7; Czech Ministry of Finance press release; Portuguese report PDF p. 24).
   The Czech n (1003) equals OECD Table 1. Italy: "circa 2.000" against 2036 in Table 1.

## Not checked

* National fieldwork dates for the other 23 countries. No national report was opened for them. Some may have
  2020 fieldwork (the footnote allows the first quarter of 2020); most are expected to be 2019 or earlier.
* That the OECD used exactly the national samples described in the Italian and Czech sources (the n matches
  for the Czech Republic and is close for Italy; both national sources name the OECD project).
* The national questionnaires (translations, the inflation rate put in QK3, use of QK7_1alt / QK7_3alt).
* Don't-know and wrong-option shares: not published.

## Decisions (2026-12-18)

* Portugal is not built (fieldwork starts in 2019). To build it, set `INCLUDE_STRADDLING = True` in `build.py`.
  Decision for the author.
* `question_wording` is the v2 string for the six shared items, so that pooled prompts are identical.
* Italy is also in `oecd_infe_2023` (fieldwork 2023), which gives a 2020 / 2023 time pair for six items.
* `unverified.csv` uses the six-column v2 header of `conspiracy_2020` (it has a column for the printed figure).

## Validation (printed by `python3 -I data/v3/oecd_infe_2020/build.py`, 2026-12-18)

```
VALIDATION (build.py, oecd_infe_2020)
1. Table 3 transcription: 26 countries, 179 printed cells, two-pass agreement on all 182 cell slots; values in [0,100]
2. pairs_categorical.csv: 14 rows, 2 countries ['CZE', 'ITA'], 7 items; duplicates 0; blank truth_option 0
   pct_correct range 21.0-84.0; majority not_correct: 2 rows [('CZE', 'oecd_qk5_qk6_simple_and_compound_interest'), ('ITA', 'oecd_qk5_qk6_simple_and_compound_interest')]
   fieldwork: {'CZE': '2020-01 to 2020-01', 'ITA': '2020-01 to 2020-02'}; n: {'CZE': '1003', 'ITA': '2036'}
3. unverified.csv: 24 countries not built (fieldwork not verified as 2020+: 23; straddling 2019/2020: 1)
4. check against the printed "Average" row (59.9, 84.4, 57.1, 26.3, 77.1, 78.0, 58.9): unweighted mean of the transcribed rows over all 26 / all but Malta: 59.9/61.7, 84.4/84.1, 57.1/55.8, 26.3/26.3, 77.1/77.1, 78.0/78.0, 58.9/58.9
```
