# inflation_perceived_2025

Perceived change in prices in general over the past 12 months, from five household surveys, against the
official CPI/HICP 12-month rate for the fieldwork month. One item (`perceived_inflation_12m`), 45 rows,
36 countries, five waves: ECB Consumer Expectations Survey 12/2025 (11 euro-area countries), Bank of
England/Ipsos Inflation Attitudes Survey Nov 2025 (UK), Bank of Japan Opinion Survey Nov-Dec 2025 (Japan),
Bank of Canada CSCE 2025Q4 (Canada), and the BIS 31-country household survey of March-April 2025.
Countries in both the BIS wave and a central-bank wave (BE DE ES FR IT NL GB JP CA) appear twice with
different `wave` values; `unit_id` + `wave` is the key.

## Status

| wave | rows | H (median) range | T range | n | status |
|---|---|---|---|---|---|
| `ecb_ces_2025-12` | 11 | 2.1 (FR) - 10.1 (EL) | 0.7 (FR) - 3.8 (AT) | 999-3,295 | built |
| `boe_ias_2025-11` | 1 | 4.69 (interpolated) | 3.2 | 2,117 | built; banded item, band distribution in `h_band_distribution_json` |
| `boj_opinion_2025-11` | 1 | 15.0 (mean 17.8 trimmed, 18.4 simple) | 2.75 | 2,017 | built; T via BIS copy of the Statistics Bureau series (follow-up) |
| `boc_csce_2025q4` | 1 | 4.02 | 2.22 | not published | built; T computed from the StatCan index (StatCan publishes 2.2) |
| `bis_household_2025-03` | 31 | 5 - 80 (TR) | -0.1 (CN) - 57.0 (AR) | about 1,000 each, not published | built; integer medians, heaping at 5 and 10 |

Files: `pairs.csv` (shared v2 schema plus `h_question_wording`, `h_band_distribution_json`, `h_mean_simple`,
`t_value_alt`, `t_value_alt_note`), `items.yaml`, `sources.csv`, `unverified.csv` (what was not built and
why), `transcription/` (the extracted cells per survey).


Built by `build.py` in this directory (`python3 -I build.py`; reads the downloads from `/tmp/v2dl (inflation/, bis/)`, which are the files copied to `data/raw/v2/inflation_perceived_2025/`, and writes `pairs*.csv` and `transcription/`). The validation block below is its output.

## How the figures were extracted

* **ECB**: `ecb.CES_aggregate_indicators.en.xlsx`, sheet Inflation, rows with Var `c1020`, Breakdown
  `Country`, wave `12/2025`: N, Mean (winsorised at the 2nd/98th percentiles) and Median (interpolated), read
  with openpyxl. Truth: Eurostat `prc_hicp_manr` December 2025 via the dissemination API (JSON-stat), the same
  figures the 2026-11-25 search note quotes (AT 3.8 ... FR 0.7).
* **Bank of England**: `long-run.xlsx`, column dated 2025-11-01: the nine Q.1 band shares (as published,
  integers) and the Bank's interpolated median (4.6915, stored to two decimals). Unweighted base (2,117) and
  the fieldwork dates (7-10 November 2025) from `detailed-results-november-2025.xlsx` sheet 0004. Truth: ONS
  D7G7 November 2025 (3.2).
* **Bank of Japan**: `ishiki2601.pdf` text layer, Question 13 (printed p.31): average (trimmed 0.5% tails)
  +17.8, simple average +18.4 (note 1), median +15.0; valid responses 2,017 (p.1). Second reading: the
  2026-11-25 search note read the same figures from its own pdftotext run (17.8 / 18.4 / 15.0 / 2,017), so
  the two readings agree. Truth: Japan CPI all items y/y November 2025 as redistributed by the BIS
  (WS_LONG_CPI, 2.75); the Statistics Bureau's own table was not opened (e-Stat file listings are
  JavaScript pages; the Bureau moved to a 2025-base CPI in August 2026). The search note's secondary-source
  figure of 2.9 for November 2025 does not match the BIS series (2.75); the official table should settle it
  (follow-up).
* **Bank of Canada**: Valet CSV, series `CES_C1_PERCEPTIONS` 2025Q4 = 4.02 (the Bank publishes the median;
  the series description carries the wording). Fieldwork 30 October-18 November 2025 from the 2025Q4 release
  page; the sample size is not published per quarter. Truth: Statistics Canada v41690973 (CPI all-items,
  2002=100) November 2025 vs November 2024, 165.4 / 161.8 = 2.22% (StatCan's published rounded rate is 2.2).
* **BIS**: `statistics-qt2509c-survey-dataset_1.xlsx`, sheet Survey data, column `Q4__01` ("Q4. Perceived
  inflation", "Median value across respondents", %) for the 31 country rows; the wording from the Online Annex
  questionnaire (Q4). Truth: national CPI all items y/y March 2025 from the BIS WS_LONG_CPI dataset (unit 771,
  compiled from national statistical offices), April 2025 in `t_value_alt`; Vietnam is not in that dataset
  and takes the NSO release figure (+3.13%, March 2025). `h_n` is blank (the article says about 1,000 per
  country; exact n not published).

No PDF-derived number enters `pairs.csv` except the BoJ cells (two readings, agree) and the BIS questionnaire
wording (text, not a number).

## Validation

```
VALIDATION: rows=45 units=36 waves=5 items=1
  per wave rows: {'ecb_ces_2025-12': 11, 'boe_ias_2025-11': 1, 'boj_opinion_2025-11': 1, 'boc_csce_2025q4': 1, 'bis_household_2025-03': 31}
  h_value range 2.1-80.0; t_value range -0.1-57.04; blank t: 0; t<=-1 (log1p undefined): 0
  h_mean present: 12; h_n present: 13; H below T: ['ARG/bis_household_2025-03']
  median gap (H-T) across rows: 3.8
```

## Decisions

* 2026-11-25: one item across surveys; the survey is the `wave`; wording stored per row. h_value = median
  everywhere (the only statistic all five publish); means where published.
* 2026-11-25: late-2025 reference month. The ECB file runs to 09/2026 but Eurostat's `prc_hicp_manr` as
  served by the API on 2026-11-25 ends at 2025-12 (dataset label "1997-2025", updated 2026-02-06), so 12/2025
  is the latest ECB month with a Eurostat HICP; the BoE (Nov 2025), BoJ (Nov-Dec 2025) and BoC (2025Q4) waves
  were chosen to match. Later waves exist and are listed in `unverified.csv`.
* 2026-11-25: BIS truth = March 2025 (first fieldwork month), April in `t_value_alt`; a single CPI source
  (BIS long CPI series) for 30 of 31 countries so vintages are consistent; Vietnam from the NSO.
* 2026-11-25: BIS rows included for all 31 countries because the dataset publishes the per-country median
  and the annex the wording; Argentina and Turkey carry a note that the article excludes them from its pooled
  analysis. Argentina is the only row with H below T (median 40 vs CPI 57).
* 2026-11-25: transform = log1p on the percentage figure (documented in `items.yaml`); the logit is not
  defined for an unbounded rate.
* 2026-11-25: Canada truth computed from the index rather than transcribed from a StatCan percent-change
  table, flagged `statcan_18100004_computed`.

## Caveats and follow-ups

* The five surveys differ in mode and sample (ECB online panel; BoE online quota; BoJ mail, 50% response;
  BoC online panel; BIS Cint online panel with age/gender quotas), and their medians are not strictly
  comparable; the BIS medians are integers.
* Japan truth: replace the BIS copy with the Statistics Bureau/e-Stat table and reconcile 2.75 vs 2.9.
* Bank of Canada: per-quarter n not published; Bank overview says about 2,000 households.
* Germany BOP-HH perception aggregate, the 09/2026 ECB wave, the Aug 2026 BoE and BoJ waves: see
  `unverified.csv`.
