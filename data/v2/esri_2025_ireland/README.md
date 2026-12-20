# esri_2025_ireland

ESRI Research Series 225, *The role of misperceptions in attitudes to immigration* (Timmons, Fox, Carron-Kee,
Murphy and Lunn, published January 2026, doi 10.26504/rs225). Online survey of 1,200 adults in Ireland (RED C and
Ipsos B&A panels, quota sampled, weighted to Census 2022 by age, gender, education and urban/rural), fieldwork
28 May to 24 June 2025 (section 2.4.1; footnote 13: soft launch 28-29 May, 1,092 completes 10-19 June). Seven
immigration quantities, each asked as a natural frequency ("Out of every 100 X, how many...") on an interactive
pictograph of 100 person icons; no don't-know option (`pct_dk` blank). H is the weighted mean with the highest 5 per
cent of guesses excluded (footnote 15, p.21: "We report means throughout with the highest 5 per cent of guesses
excluded. Very similar results are observed when comparing medians."); medians are not printed, so `h_median` is
blank. T is the official statistic named in Appendix II, `truth_type = official`.

## Files

| File | One row per | Rows |
|---|---|---|
| `pairs.csv` | item (unit Ireland) | 7 |
| `items.yaml` | item | 7 |
| `sources.csv` | document | 1 |
| `unverified.csv` | item lacking a public figure or a truth | 0 (header only) |
| `transcription/pass1_layout_tables_3x.csv` | item, from Tables 3.1-3.3 (`pdftotext -layout`) | 7 |
| `transcription/pass2_raw_table_a.csv` | item, from executive-summary Table A (`pdftotext -raw`) | 7 |
| `transcription/appendix_ii_official_sources.csv` | item, question text and official statistic as printed in Appendix II | 7 |
| `data/raw/v2/esri_2025_ireland/RS225_1.pdf` | download (gitignored), sha256 in `sources.csv` | |

## Status per item

| item_id | H (mean) | n | T | T source (year) | definition | status |
|---|---|---|---|---|---|---|
| born_abroad_share | 27.8 | 1,200 | 20.68 | LFS 2024 Q1 less NI-born estimate (2024); printed range 18.8-21.7 | approximate | built |
| born_outside_eu_uk_na_share | 13.5 | 1,200 | 9.15 | LFS 2024 Q1 (2024); printed range 7.0-9.2 | approximate | built |
| men_born_abroad_share | 15.3 | 1,200 | 10 | LFS 2024 Q1, derived (2024) | approximate | built |
| recent_migrants_outside_eu_uk_na_share | 55.8 | 1,200 | 72.26 | CSO PEA24, immigrants May 2022-Apr 2024 by citizenship (2024) | approximate | built; wording inferred (see decisions) |
| employment_rate_born_abroad | 51.5 | 400 | 76.8 | LFS 2024 Q1 (2024) | approximate | built |
| tertiary_education_born_abroad | 34.4 | 403 | 58.5 | LFS 2024 Q1 (2024) | approximate | built; foreign-born question text not printed |
| social_housing_born_abroad | 43.8 | 403 | 6.1 | LFS 2024 Q1 (2024) | approximate | built; Appendix label slip noted |

`h_n` is the number asked: the four core questions went to all 1,200 respondents, the other three to random
subsets (section 3.1.3: employment n = 400, education n = 403, social housing n = 403). The trimmed mean drops the
highest 5 per cent of guesses from that base. Standard deviations (Tables 3.1-3.3) are in
`transcription/pass1_layout_tables_3x.csv`. Page references are printed page numbers (pdf page in brackets):
Figure 3.1 p.22 (33), Table 3.1 p.23 (34), Table 3.2 p.24 (35), Table 3.3 p.27 (38), Table A p.vii (8), Appendix II
Tables A.1 p.66 (77) and A.3 pp.68-69 (79-80).

## Extraction method and two-pass outcome

Both passes read the PDF text layer with different tools from different printed locations:

* Pass 1: `pdftotext -layout`, Tables 3.1, 3.2 and 3.3 (official estimate, participant guess, SD, t).
* Pass 2: `pdftotext -raw`, executive-summary Table A (p.vii), which restates official estimate and guess for all
  17 quantities in the report.

All 7 guesses and all 7 official figures agree across the two passes (compared 2026-11-25 with an inline
`python3 -I` script: 7 items, 0 mismatches; differences are only in formatting, "10%" vs "10.0", "18.8-21.7%" with
footnote marker vs "18.8-21.7"). Page 23 (Table 3.1) was also rendered (`pdftoppm`, 90 dpi) and read visually; it
matches. Question wording and truth sources were transcribed from Appendix II (Tables A.1 and A.3) in the layout
pass and are recorded as printed in `transcription/appendix_ii_official_sources.csv`, including two printing
defects in the report (next section).

## Decisions (2026-11-25)

* Truth where the report prints a range: take the most recent official vintage (LFS 2024 Q1, the vintage closest to
  the 2025 fieldwork), and where the authors adjust it to the question's "island of Ireland" definition, take the
  adjusted figure. Hence born_abroad_share T = 20.68 (LFS 21.7 less the 1.01 point NI-born estimate of Appendix II
  Note 1), not the Census 2022 18.79 nor the authors' t-test midpoint 20.3; born_outside_eu_uk_na_share T = 9.15
  (LFS), not Census 6.92. Alternatives and the Appendix II "reasonable range" are in `definition_note`.
* men_born_abroad_share: H is the direct guess as a share of the population (15.3); T is the report's derived 10%
  (47.9% of the foreign-born are men). The report's ratio comparison (54.6 vs 47.9) is a quotient of two guesses and
  is not built.
* recent_migrants_outside_eu_uk_na_share: Appendix II Table A.1 prints the inside-UK/EU/NA question text on both
  rows (source typo); the row carrying 72.26% is labelled "Born Outside EU, UK and North America" in Tables 3.2 and
  A. Built with the printed text and the label in `items.yaml`; T by citizenship (CSO does not publish place of
  birth for the series; Note 2), `definition_match = approximate`.
* social_housing_born_abroad: Appendix II labels the 6.1% row "born in the Republic of Ireland"; the main text
  (p.26) and Tables 3.3 and A assign 6.1% to households headed by someone born outside Ireland and 9.2% to
  Irish-headed households. The table label is treated as a slip; T = 6.1.
* tertiary_education_born_abroad: only the Ireland-born question text is printed; `items.yaml` carries it with a
  bracketed note rather than an invented foreign-born sentence.
* All seven rows are `definition_match = approximate`: the survey defines immigrants as born outside the island of
  Ireland while official sources count those born outside the State (NI-born as foreign-born), the LFS groups North
  America with Australia/Oceania, and the recent-migration series is by citizenship.
* Scope kept to the seven quantities in the brief. The report's other directly asked items (Table A) are listed
  under follow-ups with their figures; none is built here.
* `h_n` records the number asked (1,200 / 400 / 403), not the post-trim base, which the report does not print.

## Follow-ups

* Ten further directly asked quantities in the same report have public figures and official truths and could be
  added as rows: residence applications since 2022 (Ukraine 29.3 vs 28.1; other international protection 18.3 vs
  11.5; work/education 19.2 vs 46.0; family 15.1 vs 3.2; categories not exhaustive, Appendix II Table A.2), prison
  population by citizenship (Irish 66.7 vs 79.3; non-Irish 28.2 vs 20.7; outside UK/EU/NA 18.5 vs 7.7; Irish Prison
  Service 2023, n = 393), emigrants (Irish-born 51.3 vs 48.7; born outside UK/EU/NA 19.5 vs 26.8; n = 401), and the
  Ireland-born comparators for employment (67.5 vs 72.7), tertiary education (43.6 vs 42.2) and social housing
  (36.7 vs 9.2).
* Medians: footnote 15 says medians give very similar results but none is printed; the ESRI may release the
  microdata (ISSDA) from which medians and the post-trim n could be computed.
* Distributions: Figure A.2 (pp.71-72) prints histograms in 5-point bins for the four core items; not transcribed.
* The on-screen text of the outside-UK/EU/NA recent-migrants item and of the foreign-born education item could be
  confirmed from the questionnaire if the ESRI publishes it.

## Validation

Output of the inline `python3 -I` check run on 2026-11-25:

```
1. columns match schema: True
2. rows: 7 items: 7 units: ['IRL']
3. h_value in [0,100] and t_value in (0,100]: all ok
4. blank h_value or t_value: none
5. t_value == h_mean never (no self-reference): True
6. h_value range: 13.5 - 55.8 | t_value range: 6.1 - 76.8
7. truth_type values: ['official'] | definition_match: ['approximate']
8. h_n per item: {'born_abroad_share': '1200', 'born_outside_eu_uk_na_share': '1200', 'men_born_abroad_share': '1200', 'recent_migrants_outside_eu_uk_na_share': '1200', 'employment_rate_born_abroad': '400', 'tertiary_education_born_abroad': '403', 'social_housing_born_abroad': '403'}
9. items.yaml ids == pairs item ids: True
10. h_value equals pass-1 guess for all rows: True
```
