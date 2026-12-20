# unicef_changing_childhood_2022_2023

One knowledge item, the meaning of "climate change" (two read-out options, one correct), per country, from the
public microdata of the **UNICEF-Gallup Changing Childhood Project**: the 2022-23 Gallup World Poll module
(55 countries) and the 2021 21-country survey. Categorical track, v2 categorical columns (as `conspiracy_2020`:
v1 columns plus `unit_type`, `unit_id`, `unit_name`, `truth_flag`, `sample_note`) plus six trailing columns
described below. Country aggregates only; no respondent-level row is committed. Built 2026-12-18.

| | |
|---|---|
| source_id / waves | `unicef_changing_childhood_2022_2023` / `unicef_cc_2022_23` (55 rows), `unicef_cc_2021` (21 rows) |
| rows | 76 categorical, 0 numeric |
| units | countries: 55 in 2022-23; the 21 of 2021 are a subset of them |
| H | weighted share per option (Gallup weight `wgt` / `WT`), base = respondents who have heard of climate change |
| T | option 2 in both waves; 2022-23: UNICEF calls it "the correct definition as per the UNFCCC" |
| fieldwork | 2022-23: April 2022 - February 2023 (range only); 2021: per country, 11 January - 3 June 2021 |
| sample | 2022-23: probability sample, national, age 15+. 2021: two age cohorts (15-24 and 40+), telephone |
| main analysis | 2022-23 item `include_in_main: true`; 2021 item `false` (cohort sample, partial definition match) |

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | country x wave | 76 | `build.py` |
| `items.yaml` | item (one per wave, the option wording differs) | 2 | `build.py` from its `ITEMS` table |
| `sources.csv` | file or page, with sha256 | 12 | hand-written |
| `unverified.csv` | thing not verified or not built, with reason | 10 | hand-written |
| `transcription/aggregates_long.csv` | wave x country x base x answer code: unweighted count and weighted share (4 decimals) | 1,339 | `build.py` |
| `transcription/published_figure_check.csv` | figure printed by UNICEF against the recomputation | 8 | `build.py` |
| `transcription/fieldwork_2021_technical_report.csv` | 2021 country: fieldwork dates, verbatim line, PDF page | 21 | parsed twice (pdfplumber, pypdf), see Verification |
| `data/raw/v3/unicef_changing_childhood_2022_2023/` | downloads, gitignored | 12 files | `sources.csv` |

Run: `python3 -I data/v3/unicef_changing_childhood_2022_2023/build.py` (standard library only; checks the sha256
of both CSVs). The Validation block below is its output. Two runs give byte-identical files.

## The item

2022-23, UN5 [WP22828]: *When you hear the phrase "climate change," which of the following comes to mind?*
1 "Seasonal changes in weather that occur every year"; 2 "More extreme weather events and a rise in average world
temperatures resulting from human activity"; 3 (Neither/Something else); 8 (DK); 9 (Refused). Options 1 and 2 are
read out and rotated; if the respondent says "both", the interviewer asks which is closer.

2021, Q27 [WP22126]: same stem. 1 "Seasonal changes in temperature and weather"; 2 "Changes in the world's weather
resulting in more extreme weather events and a rise in average world temperatures." (no mention of human
activity); value 3 (Neither/Something else) is in the codebook only.

Both follow *"Have you ever heard of climate change?"* [WP22125].

**Other items with a factual correct answer: none.** I read all 5 questions of the 2022 module (information
source, trust in six sources, identity, heard of climate change, definition) and all 32 questions of the 2021
questionnaire. The rest are opinions, self-reports or perceptions (e.g. Q23 "better or worse for children today
than for their parents", which has no single sourced truth per country). "Heard of climate change" is a
self-report; it is kept only as a covariate column.

## Decisions

* **Base = respondents who have heard of climate change.** This is the base of every figure UNICEF published
  (report Figure 1 note and footnote 5), and in 2021 the item was asked only of them. `n_country` is the
  unweighted size of that base (422 to 1,876 in 2022-23; 517 to 1,273 in 2021). The base is a selected part of
  the population: 39.6 percent (Nepal) to 98.5 percent (Germany) in 2022-23. Compare countries with that in mind.
* **All-respondent shares are given too (2022-23 only).** In the 2022-23 file all respondents have an answer to
  WP22828, also those who had not heard of climate change (the item list prints no skip). So
  `pct_per_option_all_respondents` and `pct_correct_all_respondents` hold the shares in the full national sample
  (base `n_all_respondents`; DK and Refused in the base). This is the population-level reading: "share of people
  15+ who pick the correct meaning". It runs from 16.8 (Pakistan) to 84.4 (Greece). For 2021 these two columns
  are empty, because the item was not asked of the others. Which base enters the paper is a decision for the
  author; both are in the file.
* **`pct_per_option`** holds the three substantive codes; **`pct_dk`** = DK + Refused. The four sum to 100
  (v1 rule). `public_majority_option`: an option above 50 percent of the base, else `no_majority`.
* **2021 is one row per country, both cohorts pooled with `WT`.** The technical report says each cohort's weights
  are projected to its population and normalised to n, so the pooled row estimates the population aged 15-24 or
  40+ (with a phone). UNICEF publishes 2021 by cohort; the per-cohort correct shares and n are in `sample_note`,
  and the 15-24 share is in `pct_correct_age_15_24`.
* **`pct_correct_age_15_24` / `n_age_15_24`** (both waves): the form UNICEF reports for young people (base:
  15-24, heard). In 2022-23 the cohort is small in some countries (n = 25 United Kingdom, 47 France, 50 Spain);
  do not use those cells alone.
* **Two items, not one.** The option wording changed between the waves, and the 2021 option does not name the
  cause. The 21 countries in both waves are not a clean time pair (different wording, sample and mode).
* **Fieldwork dates.** 2021: per country from the Gallup technical report. 2022-23: UNICEF publishes only
  "April 2022 to February 2023"; all 55 rows carry 2022-04-01 to 2023-02-28 (the days are fillers).

## Extra columns (after `sample_note`)

`pct_heard_of_climate_change` (weighted, all respondents, DK/Refused in the base), `n_all_respondents`
(unweighted country sample), `pct_per_option_all_respondents` (JSON, 2022-23 only, with a "(DK/Refused)" key),
`pct_correct_all_respondents`, `pct_correct_age_15_24`, `n_age_15_24`.

## Truth

Option 2 in both waves.

* 2022-23: UNICEF's press release of 7 December 2023 says respondents "chose the correct definition as per the
  United Nations Framework Convention on Climate Change (UNFCCC)"; the report (pp. 10-13) calls option 2 "the
  correct definition". UNFCCC Article 1(2), opened and quoted in `truth_note`: climate change is "a change of
  climate which is attributed directly or indirectly to human activity ...". Reference year 2022.
  `definition_match: close` (lay paraphrase). `truth_flag = official_definition`.
* 2021: inferred from the questionnaire. Only respondents with code 2 continue to the climate block, and the
  interviewer then reads "when I say 'climate change,' I mean the idea that human activities have resulted in
  rising average world temperatures and more extreme weather events". The option itself leaves out the human
  cause. `definition_match: partial`, `truth_flag = official_definition_partial_match`, `include_in_main: false`.
* The IPCC glossary was **not** opened and is not cited. Caveat for the paper: the IPCC uses "climate change"
  for any change over time, natural or human. The item's truth rests on the UNFCCC usage that UNICEF names.
* Forced choice between two read-out options: a guess gives about 50 percent, and 24 of the 55 countries in
  2022-23 have a majority on the wrong option.

## Sample

* 2022-23 (report p. 30, About page): Gallup World Poll, "probability-based and nationally representative of the
  population aged 15+", about 1,000 per country (India 3,000, Russia 2,006), whole country including rural
  areas. Mode is face-to-face or telephone by region (Gallup methodology); not stored per country. Margin of
  error about +/-4 points per country; larger for the heard base.
* 2021 (technical report): telephone only, about 500 interviews aged 15-24 and 500 aged 40+ per country (India
  1,500 in total); RDD plus recontact and age-targeted samples for the young cohort; people without phone access
  are not covered; response rates 2 to 50 percent. **Not an adult-population sample.**

## Licence

Checked on 2026-12-18. The download page states no licence. The microsite Terms of Use (last updated
13 September 2021) say: "The contents of the site are only for your personal use only and not for commercial use"
and "Unless explicitly noted, all materials provided by the UNICEF on this site are licensed under the Creative
Commons Attribution-Noncommercial-No Derivatives 4.0 Unported license", with the attribution "A survey conducted
by UNICEF and Gallup." The About page invites users to "review the questionnaires, methodologies, full microdata
and codebooks" and to do their own analyses. The two Gallup methodology PDFs carry an all-rights-reserved notice
("not to be copied, quoted, published or divulged"); only fieldwork dates are taken from them.

What this means here: the microdata are **not** redistributed (raw files are gitignored). Whether country shares
computed from the data count as a "derivative" under the ND term is **unclear**. Research use with attribution
looks intended; a public, CC-licensed release of these aggregates is not clearly covered, and commercial use is
excluded. Decision for the author; a mail to Changing-Childhood@unicef.org would settle it. unicef.org/legal was
fetched but not read and not saved.

## Verification

1. **Independent recomputation of every cell.** A separate pandas script (pivot tables, not the code path of
   `build.py`) recomputed all option shares, the DK share, the heard share and the all-respondent correct share
   for all 76 rows: 435 values, max absolute difference 0.05 (rounding to one decimal); `n_country` equal in all
   rows. The script is not committed.
2. **Earlier independent computation.** The 13 country values listed in the data-hunt report (lane 3; e.g.
   Pakistan 19.4, Iraq 29.7, Germany 84.0, Greece 87.0) equal `pct_correct` here exactly.
3. **UNICEF's printed figures** (`transcription/published_figure_check.csv`): 6 of 8 reproduce within 0.5 points
   (Pakistan 19, Bangladesh 37 for 15-24; medians 48, 45, 85, 50). Two do not: Sierra Leone 15-24 (printed 26,
   recomputed 30.9 on the stated base; 25.8 if all 15-24 respondents are the base) and the median share who
   heard of climate change (printed 80, recomputed 78.7; 79.8 if DK/Refused are dropped). Both are in
   `unverified.csv`. UNICEF printed no other per-country figure that I found, so 52 of the 55 country values
   have no published counterpart.
4. **2021 fieldwork dates**: parsed from the technical report with two PDF text extractors (pdfplumber and
   pypdf): the 21 strings and pages agree; `build.py` checks the file against its own hand-typed table.
5. **Assertions in `build.py`**: sha256 of both CSVs, row counts (58,146 and 22,043), 55 and 21 countries, one
   WP5 code per country name, weights positive and normalised to n per country, only known answer codes, the 2021
   skip pattern (blank exactly when not heard), no blank answer in 2022-23, 76 rows, no duplicates, ISO3 codes,
   values 0-100, sums 100 +/- 0.25, base n at least 100, fieldwork 2020 or later.

Not checked: see `unverified.csv` (per-country 2022-23 dates and mode, the 2021 report's published figures, the
IPCC glossary, translations, the licence question, Gallup's coverage exclusions per country). Standard errors and
design effects were not computed.

## Validation (printed by `python3 -I data/v3/unicef_changing_childhood_2022_2023/build.py`, 2026-12-18)

```
VALIDATION (build.py, unicef_changing_childhood_2022_2023)
1. raw files: sha256 of both CSVs match; rows read 58146 (2022-23, 55 countries) and 22043 (2021, 21 countries); weights normalised to n in every country
2. pairs_categorical.csv: 76 rows = 55 (unicef_cc_2022_23) + 21 (unicef_cc_2021); duplicates 0; ISO3 codes valid; all 21 countries of 2021 are in 2022-23
   three options + DK/Refused sum to 100 within 0.25: all rows (range 99.9-100.1)
3. unicef_cc_2022_23: pct_correct (base: heard) 19.4 (PAK) to 87.0 (GRC); pct_heard 39.6 (NPL) to 98.5 (DEU); n_country (heard, unweighted) 422-1876
   majority option: {'correct': 22, 'no_majority': 9, 'seasonal (wrong)': 24}
   n 15-24 who heard (unweighted): 25-536
3. unicef_cc_2021: pct_correct (base: heard) 22.6 (IND) to 87.6 (JPN); pct_heard 42.0 (NGA) to 98.3 (USA); n_country (heard, unweighted) 517-1273
   majority option: {'correct': 11, 'no_majority': 1, 'seasonal (wrong)': 9}
   n 15-24 who heard (unweighted): 229-499
   unicef_cc_2022_23 pct_correct_all_respondents: 16.8 (PAK) to 84.4 (GRC)
4. published figures reproduced within 0.5 points: 6 of 8
   Pakistan, 15-24, heard: correct: printed 19, recomputed 19.48, agrees (press release 7 Dec 2023)
   Sierra Leone, 15-24, heard: correct: printed 26, recomputed 30.91, DOES NOT AGREE (press release 7 Dec 2023)
   Bangladesh, 15-24, heard: correct: printed 37, recomputed 36.55, agrees (press release 7 Dec 2023)
   median of 55 countries, all ages: heard of climate change: printed 80, recomputed 78.69, DOES NOT AGREE (report 2023 p. 2 and p. 10)
   median of 55 countries, heard: seasonal option: printed 48, recomputed 48.22, agrees (report 2023 p. 2 and p. 10)
   median of 55 countries, heard: correct option: printed 45, recomputed 44.68, agrees (report 2023 p. 2 and p. 10)
   median of 55 countries, 15-24: heard of climate change: printed 85, recomputed 84.96, agrees (press release 7 Dec 2023)
   median of 55 countries, 15-24, heard: correct option: printed 50, recomputed 49.54, agrees (report 2023 p. 3 and Figure 1)
5. 2021 fieldwork dates: 21 countries, transcription file agrees with build.py
```
