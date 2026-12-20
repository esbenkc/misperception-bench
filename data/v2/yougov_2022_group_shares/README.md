# yougov_2022_group_shares

YouGov / U.S. News, "From millionaires to Muslims, small subgroups of the population seem much larger to many
Americans" (Taylor Orth, with Carl Bialik; 15 March 2022). Two online surveys of 1,000 US adult citizens each,
14-20 January 2022 (survey 1: race, education, income, family, gender and sexuality; survey 2: religion, politics,
other groups), weighted on gender, age, race, education (ACS 2018) and 2016/2020 presidential vote. 45 group-share
estimates to the stem "If you had to guess, what percentage of American adults..." (0-100). Wave id
`yougov_usnews_2022_01`, unit US.

## Files

| File | One row per | Rows |
|---|---|---|
| `pairs.csv` | item (unit US) | 44 |
| `unverified.csv` | item without a usable truth value (household income over $1 million: YouGov prints 0) | 1 |
| `items.yaml` | item (stem + chart label, response format, truth source, YouGov's own truth) | 45 |
| `sources.csv` | document, dataset or page used | 23 |
| `transcription/datawrapper_gwI93_v8_means.tsv`, `datawrapper_ePQos_3_medians.tsv` | chart row (label, YouGov true value, estimate) | 45 each |
| `transcription/truth_official.csv` | item: official truth value, source, year, definition match (hand-sourced) | 45 |
| `build.py` | joins the three tables, computes the HINC-01 income shares, writes `pairs.csv` / `unverified.csv`, prints validation: `python3 -I data/v2/yougov_2022_group_shares/build.py` | |

## Extraction

* H: YouGov's Datawrapper dataset endpoints, which carry the exact numbers plotted. `gwI93/8` = weighted mean
  estimates (chart intro: "calculated by averaging weighted responses (ranging from 0% to 100%, rounded to the
  nearest whole percentage)"); `ePQos/3` = weighted medians. Downloaded fresh on 2026-11-25 into /tmp/v2_yougov
  and byte-identical to the copies from the search pass (/tmp/dh_dl/yougov); sha256 in `sources.csv`. `h_value`
  = mean, `h_median` = median, `h_n` = 1,000 (the sample of the survey carrying the item; per-item n and
  don't-know shares are not published, so `pct_dk` is blank). No PDF numbers: the two-pass rule does not apply;
  `build.py` asserts that the true value printed in the mean chart equals the one in the median chart and the one
  transcribed into `truth_official.csv` for all 45 rows.
* Wording: the stem is verbatim from the chart description; the group wording is the chart row label (typos
  "athiests", "advaned" kept in `chart_label`). No topline with per-item wording was found (search notes), so every
  item carries `wording_status: stem_plus_chart_label`.
* T: an official or authoritative source per item, chosen at the vintage nearest the January 2022 fieldwork,
  with YouGov's own printed true value kept in `t_value_yougov`. `t_flag` names the source:

| t_flag | items | source |
|---|---|---|
| census_vintage2021_18plus | 7 | Census Vintage 2021 estimates, residents 18+ on 1 July 2021: White alone non-Hispanic, Black alone, Hispanic, Asian alone, AIAN alone, Texas, California |
| census_vintage2021_city | 1 | New York city 2021 estimate over the US total (all ages) |
| census_cps2021_18plus | 3 | CPS ASEC 2021 educational attainment, population 18+: high school or higher, bachelor's or higher, advanced degree |
| census_cps_hinc01_2021 | 3 | CPS ASEC 2022 table HINC-01, households with 2021 income at or above $25,000 / $50,000 / $100,000 (computed in `build.py`) |
| census_hvs_2021q4 | 1 | homeownership rate, Q4 2021 |
| census_cps_nov2020 | 1 | reported turnout of citizens 18+, November 2020 |
| census_acs2021_derived | 1 | 16.5 million veterans (ACS 2021) over residents 18+ |
| bls_2021_derived | 1 | 14.012 million union members (2021) over residents 18+ |
| cdc_nhanes_2017_mar2020 | 1 | adult obesity 41.9% |
| cdc_data_tracker_2022_01_20 | 1 | completed primary series, 18+, on 20 Jan 2022 (73.7%) |
| gallup_2021 | 4 | LGBT identification 2021 (transgender, bisexual, gay + lesbian); personal gun ownership Oct 2021 |
| gallup_2021q4 | 2 | party identification with leaners, Oct-Dec 2021 (47 R, 42 D: the figures YouGov used) |
| gallup_2018 | 1 | vegetarian 5% (last Gallup reading before fieldwork) |
| pew_2021 | 5 | NPORS 2021 Christian, Catholic, atheist; smartphone (Feb 2021); read a book (Jan-Feb 2021) |
| pew_2020 | 1 | Jewish adults 2.4% |
| pew_2017 | 1 | Muslims 1.1% of the total population |
| yougov_stated | 10 | no official source found: income over $500k, first-generation immigrants, left-handed, passport, married, at least one child, flown on a plane, pet, own a car, driver's licence |

  `definition_match`: `yes` 20, `approximate` 14 (household or all-ages or 20+ denominators, leaners, derived
  ratios; each `definition_note` says which), `unknown` 10 (yougov_stated).

## Decisions

* 2026-11-25: official vintage rule as in `data/README.md`: one current official figure per item, YouGov's
  printed figure kept alongside. Four items differ from YouGov's figure by more than 2 points: Christian (63 Pew
  2021 vs 70, Pew 2014 vintage), fully vaccinated (73.7 adults vs 66, the all-ages share), voted in 2020 (66.8
  citizens vs 61.7, all residents), household income over $100k (35.8 vs 33.6, older CPS year).
* 2026-11-25: "household income over $1 million" is held in `unverified.csv`: YouGov prints a true value of 0,
  no official adult share exists (ACS/CPS top-code at $200,000) and a zero truth is undefined on the logit scale.
* 2026-11-25: the Census API now requires a key ("Missing Key" on every ACS endpoint, 2026-11-25), so ACS 2021
  tables that would give adult-level foreign-born, veteran and marital shares were replaced by the www2 CPS
  tables where those exist and by `yougov_stated` otherwise (follow-ups below).
* 2026-11-25: the by-category chart (`7bXuQ/7`) is stored but not used; its means equal `gwI93`.

## Validation (build.py output, 2026-11-25)

```
pairs 44, unverified 1; HINC shares {'income_over_25k': 82.56, 'income_over_50k': 63.8, 'income_over_100k': 35.76}
h_mean range 21.07 76.4 | h_median range 12.0 80.0
t range 0.7 90.5 | blank or zero t: 0 | outside 0-100: 0
definition_match {'yes': 20, 'unknown': 10, 'approximate': 14}
|official - yougov| > 2 points: income_over_100k (33.6 vs 35.76), christian (70 vs 63), fully_vaccinated (66 vs 73.7), voted_2020 (61.7 vs 66.8)
```

## Follow-ups

* Replace the ten `yougov_stated` truths where an official figure exists: ACS 2021 B05003 foreign-born 18+
  (needs a Census API key or the table download), CPS 2021 Table A1 married 18+ (www2 URL returned 404),
  FHWA Highway Statistics 2020 DL-1C licensed drivers over adults, State Department passports in circulation,
  IRS SOI or CPS microdata for household income over $500,000.
* Locate the YouGov/U.S. News topline (per-item wording, n, don't-know shares); none was found by the search pass.
* The race items use "alone" categories of residents 18+; "alone or in combination" would raise Black, Asian and
  AIAN by roughly 1-2 points. White is white alone non-Hispanic (62.1); white alone of any origin is 77.1.
