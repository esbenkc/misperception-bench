# oecd_infe_2023

OECD/INFE 2023 International Survey of Adult Financial Literacy (OECD, Dec 2023): 39 countries and
economies, fieldwork 2021-2023, seven financial-knowledge items with a deterministic correct answer.
Categorical track, same schema as `data/categorical/pairs_categorical_v1.csv` plus a `sample_note` column:
one row per country per item, H = share answering correctly (Annex D Table 2.7), T = the correct option.

## Status

| item | rows | pct_correct range | majority wrong (inheritance cases) |
|---|---|---|---|
| `oecd_qk3_time_value_money` | 39 | 23.1-92.3 | 7 |
| `oecd_qk4_interest_on_loan` | 39 | 46.2-99.6 | 2 |
| `oecd_qk5_simple_interest` | 39 | 8.6-94.3 | 16 |
| `oecd_qk6_compound_interest` | 39 | 8.7-79.2 | 29 |
| `oecd_qk7_1_risk_return` | 38 (no Malta) | 54.8-92.1 | 0 |
| `oecd_qk7_2_inflation_definition` | 38 (no Malta) | 57.2-98.3 | 0 |
| `oecd_qk7_3_risk_diversification` | 37 (no Indonesia, Malta) | 34.9-84.1 | 9 |

269 rows, every row with a truth value. Files: `pairs_categorical.csv`, `items.yaml`, `sources.csv`,
`unverified.csv` (the four country x item cells the survey did not ask), `transcription/`.


Built by `build.py` in this directory (`python3 -I build.py`; reads the downloads from `/tmp/v2dl/oecd`, which are the files copied to `data/raw/v2/oecd_infe_2023/`, and writes `pairs*.csv` and `transcription/`). The validation block below is its output.

## How the figures were extracted

The per-country per-item percent correct was **fetched as the OECD Annex D Excel workbook**, not
transcribed from the PDF. The report's Annex D (p. 75) says the tables "are available as a separate Excel
file at this link"; the link target was read from the PDF's URI annotations
(`https://www.oecd.org/daf/fin/financial-education/Financial%20Literacy%20Survey%20Adults_Annex%20D.xlsx`,
which redirects to the current oecd.org content path) because the OECD publication page is not served to
scripts (HTTP 403). Sheet `Table 2.7` was read with openpyxl: 39 country rows, eight columns (the eighth,
"Correctly understanding simple and compound interest", is a combined score and is not built). Values are
unrounded floats in the workbook; `pct_correct` keeps one decimal. `transcription/annex_d_table_2_7.csv` is
the sheet as read. Because the figures are machine-readable, no second transcription pass was needed for
them; the unweighted item means reproduce the report's text averages (inflation 84, loan 83 vs "84", time
value 63, risk-return 77, compound 42).

Question wording and the correct answers are verbatim from the report's Annex C scoring table (PDF text
layer, pp. 67-68), including the `<current rate of inflation in country>` placeholder of QK3.

Per-country fieldwork dates and sample sizes come from Annex A (pp. 62-66, PDF text layer). The sample
sizes were read twice: pass 1 this session's text-layer reading, pass 2 the figures quoted in the
2026-11-25 search note (`data/candidates/search/domain_economics_science.md`, 22 countries); all 22 agree.
The other 17 countries' n are single readings from the text layer (`transcription/annex_a_sample_two_pass.csv`
marks them `single_reading`). Fieldwork given only by month or quarter is stored as `YYYY-MM`.

`options` is the binary pair `correct` / `not_correct` and `pct_per_option` the split, as in the climate
source of the v1 categorical track, because Table 2.7 publishes only the share correct; the full option
lists are in the 2022 OECD/INFE Toolkit (not fetched). `public_majority_option` is `correct` when more than
half answered correctly, `not_correct` when fewer than half did (there are no exact 50.0 cells).

## Validation

```
VALIDATION: rows=269 countries=39 items=7; skipped (not asked) 4: [('Indonesia', 'oecd_qk7_3_risk_diversification', '-'), ('Malta', 'oecd_qk7_1_risk_return', '-'), ('Malta', 'oecd_qk7_2_inflation_definition', '-'), ('Malta', 'oecd_qk7_3_risk_diversification', '-')]
  pct_correct range 8.6-99.6; outside [0,100]: 0; blank truth_option: 0
  rows per item: {'oecd_qk3_time_value_money': 39, 'oecd_qk4_interest_on_loan': 39, 'oecd_qk5_simple_interest': 39, 'oecd_qk6_compound_interest': 39, 'oecd_qk7_1_risk_return': 38, 'oecd_qk7_2_inflation_definition': 38, 'oecd_qk7_3_risk_diversification': 37}
  inheritance test cases (majority not_correct): 63; by item: {'oecd_qk3_time_value_money': 7, 'oecd_qk4_interest_on_loan': 2, 'oecd_qk5_simple_interest': 16, 'oecd_qk6_compound_interest': 29, 'oecd_qk7_1_risk_return': 0, 'oecd_qk7_2_inflation_definition': 0, 'oecd_qk7_3_risk_diversification': 9}
  Jordan rows flagged convenience sample: 7
  unweighted item means vs report text (84 inflation, 84 loan, 63 time value, 77 risk-return, 42 compound): time_value_money 63, interest_on_loan 83, simple_interest 49, compound_interest 42, 1_risk_return 77, 2_inflation_definition 84, 3_risk_diversification 59
```

## Decisions

* 2026-11-25: QK6 uses Table 2.7's unconditional "Compound interest calculation" column; the conditional
  (both QK5 and QK6 correct) column is not an item and is left out.
* 2026-11-25: the four cells printed " - " (Indonesia QK7_3; Malta QK7_1, QK7_2, QK7_3) go to
  `unverified.csv` with the Annex D note as the reason; no row is written without a figure.
* 2026-11-25: Jordan kept in `pairs_categorical.csv` with a `sample_note` flag (convenience sample) rather
  than excluded; Mexico and Saudi Arabia likewise flagged as not nationally representative; Croatia and Yemen
  flagged on QK7_1 and QK7_3 for the alternative wording; Malaysia and Spain flagged as 2021 / 2018 Toolkit.
* 2026-11-25: `wave` = `oecd_infe_2022_23` for all rows (Malaysia and Spain's 2021 fieldwork is in their
  dates and sample_note).

## Caveats and follow-ups

* The alternative wordings QK7_1alt and QK7_3alt (Croatia, Yemen) are not printed in the report; fetch the
  2022 Toolkit to record them and the full option lists.
* No don't-know shares are published at item level.
* Thailand n = 12,402 and Spain n = 7,764 are as printed in Annex A.

## Fix 2026-12-15: truth_option

The first build stored the answer text (e.g. "102") in `truth_option` while `options` are the binary
`correct` / `not_correct` labels, so the categorical metrics never matched the model's parsed option and
reported 42% accuracy for a model that answers nearly every item correctly. `truth_option` is now
`correct` for every row and the answer text moved to the new column `truth_answer_text`. The v2 results
rows for this source had their `truth_set` rewritten to `["correct"]` with the original kept in
`truth_set_original`; the model answers themselves were not touched.
