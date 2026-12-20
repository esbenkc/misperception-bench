# moehring_2023_vaccine

Moehring et al. (2023), *Nature Communications* 14:126, MIT/Facebook COVID-19 Beliefs, Behaviors and Norms
survey, 23 countries, Jul 2020-Mar 2021. One perception-gap item: "Out of 100 people in your community,
how many do you think would take a COVID-19 vaccine if it were made available?" (H) against the survey's own
weighted share answering Yes to "If a vaccine for COVID-19 becomes available, would you choose to get
vaccinated?" (T, same survey).

## Status

| item | rows | units | H range (mean) | T range (narrow Yes) | status |
|---|---|---|---|---|---|
| `covid_vaccine_community_acceptance_perceived` | 23 | 23 countries | 47.1-73.6 | 45-85 | built |

Files: `pairs.csv` (shared v2 schema plus `t_value_broad_yes_plus_dk`, `t_value_fig1_wave19_yes`,
`pct_dk_truth_question_wave19`, `t_value_fig1_waves7_19_mean_yes`), `items.yaml`, `sources.csv`,
`unverified.csv` (the two parallel behaviour items, not built), `transcription/`.


Built by `build.py` in this directory (`python3 -I build.py`; reads the downloads from `/tmp/v2dl/moehring`, which are the files copied to `data/raw/v2/moehring_2023_vaccine/`, and writes `pairs*.csv` and `transcription/`). The validation block below is its output.

## How the figures were extracted

All numbers come from the CC BY Source Data zip; nothing is read off a chart.

* **T** = `Supplementary Information/FigureS3a.csv`, behavior `vaccine`, `survey_response_information_version`
  11 (the last update, early 2021): `level = low` / group `Narrow` is the weighted Yes share shown to
  respondents (T); `level = high` / `Broad` is Yes plus Don't know (`t_value_broad_yes_plus_dk`). Both are
  integers as published. Decision: T = narrow "Yes" (the share who would choose to be vaccinated; Don't know is
  not acceptance), broad kept in the extra column.
* **H** = `Figure2.txt`, the ggplot ridgeline export of the belief histograms (5-point bins, weighted counts;
  each bin appears twice in the export as the two corners of the step, de-duplicated by bin edges). `h_mean`
  is the count-weighted mean of bin midpoints; `h_median` the bin-interpolated median; `h_n` the summed
  weighted count. Period: October 2020-March 2021 (the experimental period, Fig. 2 caption).
* **Reference columns** from `Figure1.txt` (stacked No / Don't know / Yes shares by wave and country panel):
  wave-19 (March 2021) Yes and Don't-know shares, and the mean Yes share over waves 7-19.
* Country identity in `Figure1.txt` (`PANEL` 1-23) and `Figure2.txt` (`y` 1-23) is not in the files; it was
  read from the rendered figure pages (see Two-pass transcription). `FigureS3a.csv` carries country names.

## Two-pass transcription (figure-to-country mapping)

Pass 1 is the mapping recorded by the 2026-11-25 search session in
`data/candidates/search/domain_demography_health.md`; pass 2 is this session's reading of the rendered pages
(`pdftoppm` 110 dpi for both pages, 300 dpi crop of the Fig. 1 label strip). Fig. 2 (23 ridgelines, y = 1
bottom = France ... y = 23 top = Vietnam): both passes agree on all 23 positions. Fig. 1 (23 panels left to
right): the passes disagree on panels 12-15 (pass 1 Malaysia, Colombia, Pakistan, Argentina; pass 2
Argentina, Malaysia, Colombia, Pakistan). Resolved in favour of pass 2 by an objective check: each panel's
19-wave Yes series was fitted against each country's 11-version FigureS3a narrow series (best alignment,
sum of squared differences); panel 12 fits Argentina (SSE 32 vs 125+ for the others), 13 Malaysia (56 vs
224+), 14 Colombia (35 vs 116+), 15 Pakistan (21 vs 171+). The pass-1 note's four Fig. 1-derived values
for those countries were therefore wrong; nothing in `pairs.csv` depends on pass 1. Record:
`transcription/figure_country_mapping_two_pass.csv`; per-panel series in `transcription/fig1_panel_shares.csv`;
bins in `transcription/fig2_belief_bins.csv`; shown shares in `transcription/figS3a_vaccine_version11.csv`.

## Validation

```
VALIDATION: rows=23 units=23 items=1
  h_value range 47.1-73.6; t_value range 45-85; blank t: 0; outside [0,100]: 0
  H above T (narrow): ['EGY', 'PHL', 'TUR']
  |FigureS3a v11 narrow - Fig1 waves7-19 mean Yes| max: 11.4; mean signed (v11 - period mean): 4.1
  Fig1 panel mapping: pass1 vs pass2 disagree on 4 panels; Fig2 y mapping disagree on 0
  check Argentina: v11 narrow 70, Fig1 wave19 Yes (pass2 mapping) 75.5, waves7-19 mean 62.9
  check Malaysia: v11 narrow 76, Fig1 wave19 Yes (pass2 mapping) 82.2, waves7-19 mean 67.9
  check Colombia: v11 narrow 68, Fig1 wave19 Yes (pass2 mapping) 69.7, waves7-19 mean 63.1
  check Pakistan: v11 narrow 63, Fig1 wave19 Yes (pass2 mapping) 70.2, waves7-19 mean 65.9
```

## Decisions

* 2026-11-25: T = FigureS3a version-11 narrow "Yes" share (as the brief specifies); broad share and the
  Figure 1 period mean / final wave kept as reference columns. The version-11 value sits on average 4.1 points
  above the Oct 2020-Mar 2021 mean Yes share (acceptance rose over the window), so the gap H-T is
  conservative relative to a period-matched truth.
* 2026-11-25: h_stat = mean computed from bins; h_median also given (interpolated). pct_dk blank (the belief
  item has no don't-know option); the truth question's don't-know share is in `pct_dk_truth_question_wave19`.
* 2026-11-25: definition_match = approximate for every row ("your community" vs country-wide share).
* 2026-11-25: masks and distancing belief items not built (behaviour truths, outside the brief).

## Caveats and follow-ups

* Facebook-recruited sample weighted to the adult population (paper: "as representative ... as possible");
  not a probability sample. Recorded in `items.yaml` and every row's `definition_note`.
* `h_n` is a weighted response count (Facebook weights), not a raw n.
* Follow-up: the covidsurvey.mit.edu API (noted in the search file) may give monthly country shares that
  would allow a period-matched T; not fetched.
