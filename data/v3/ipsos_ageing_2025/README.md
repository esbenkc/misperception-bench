# ipsos_ageing_2025

Ipsos, *Attitudes to Ageing 2025* (Global Advisor; IndiaBus in India). 23,745 adults under 75 in 32 countries,
fieldwork 24 January to 7 February 2025. Three estimate items: "Out of every 100 people in ..., about how many do
you think are over 65 years old? / over 75 years old? / aged 18 or younger?" Built 2026-12-18. Wave id
`ipsos_global_advisor_2025_01`.

## Counts

| File | Content |
|---|---|
| `pairs.csv` | 96 rows = 32 countries x 3 items, v2 numeric schema plus `t_value_alt`, `t_alt_definition`, `t_value_midyear`, `sample_note` |
| `items.yaml` | 3 items, verbatim chart-title wording |
| `sources.csv` | Ipsos PDF, two UN WPP 2024 files, World Bank WDI cross-check (all with sha256) |
| `transcription/pass1_text_order.csv`, `pass2_position.csv`, `pass3_image_read.csv` | 99 cells each (33 labels x 3 pages; includes "Global Country Average", not built) |
| `transcription/wpp2024_single_age_2025.csv` | 6,464 rows: 32 countries x 101 single ages x 2 reference dates (1 Jan and 1 Jul 2025) |
| `extract_transcription.py` | writes pass 1, pass 2 and the WPP subset from `data/raw/v3/ipsos_ageing_2025/` (needs PyMuPDF) |
| `build.py` | joins the transcription files, asserts, writes `pairs.csv` and `unverified.csv` (standard library only) |
| `unverified.csv` | no unverified row; one line on what is not published |

## H

Mean score per country, printed as a whole percentage on pdf pp. 9, 10 and 11. Three readings:

1. Text order: the PDF text layer lists 33 values and then 33 labels in the same order (PyMuPDF `get_text()`).
2. Position: each value is paired with the label on the same baseline (PyMuPDF `get_text('dict')`, vertical distance
   under 1 pt for all 99 cells). This does not depend on text order.
3. Page image: values typed from the rendered page images of pp. 9, 10 and 11 (by the same model session that wrote
   the build, not by a person).

All 99 cells agree in the three readings (build.py asserts this). The first transcription in the hunt folder
(`extract/ipsos_ageing_2025_human_estimates.csv`, 96 rows) also equals this build.

`h_n` is the approximate sample size Ipsos states (about 1,000, 500, or 2,200 for India), not an exact per-country n.
`pct_dk` is blank: not published. Means are whole percentages, so H has a rounding error of up to 0.5 points.

## T

UN World Population Prospects 2024, medium variant, population by single age on 1 January 2025 (the reference date
nearest the fieldwork). Shares are computed in build.py from the single-age table:

| item | t_value | t_value_alt | definition_match |
|---|---|---|---|
| share_over_65 | ages 65+ | ages 66+ (strict "over 65") | approximate |
| share_over_75 | ages 75+ | ages 76+ | approximate |
| share_18_or_younger | ages 0-18 | ages 0-17 | yes |

`t_value_midyear` gives the primary band on 1 July 2025 (differs from 1 January by less than 0.6 points in all rows).
Cross-check: the 1 July 2025 65+ share equals World Bank WDI `SP.POP.65UP.TO.ZS` for 2025 within 0.005 points for all
32 countries. For 2025 the WPP 2024 values are projections (the estimates end in 2023).

Ipsos's own "actual percentage of population" values (pp. 12-14) are dots on scatter plots with no printed numbers and
no named source. They are not transcribed and not used.

## Caveats

* Sample: online adults under 75 (16-74 in most countries; 18-74 in Canada, Ireland, Malaysia, South Africa, Türkiye,
  United States; 20-74 Thailand; 21-74 Indonesia, Singapore; 18+ in India). Ipsos calls 18 samples representative of
  the general adult population under 75. The samples in Brazil, Chile, Colombia, Indonesia, Ireland, Malaysia, Mexico,
  Peru, Philippines, Singapore, South Africa, Thailand and Türkiye are "more urban, more educated, and/or more
  affluent"; India is urban, classes A-C. `sample_note` carries this per row.
* Great Britain: Ipsos surveyed Great Britain; the truth is for the United Kingdom (`definition_match = approximate`
  for all three GBR rows).
* "Over 65" is ambiguous between 65+ and 66+. The gap between the two is 0.6 to 1.6 points; both are in the row.
* The country name in the question is not printed ("..."); the response format is inferred.

## Not checked

* No human looked at the page images; the image reading is by the model.
* Exact per-country n, medians and don't-know shares: not published.
* The UN Data Portal API was not used (the bulk CSV files were).

## Validation

`python3 -I data/v3/ipsos_ageing_2025/build.py`, run twice on 2026-12-18 with identical `pairs.csv`:

```
VALIDATION: rows=96 units=32 items=3
  three readings (text order, position, page image): 99 cells each, disagreements: 0
  share_over_65: H 18-33, T 5.6-29.9, H>T in 30 of 32, mean |H-T| 9.7
  share_over_75: H 12-23, T 1.4-17.5, H>T in 31 of 32, mean |H-T| 9.7
  share_18_or_younger: H 10-43, T 13.9-35.4, H>T in 27 of 32, mean |H-T| 3.7
```
