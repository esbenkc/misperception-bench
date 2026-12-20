# andre_2024_climate_wtp

Andre, Boneva, Chopra and Falk (2024), *Nature Climate Change* 14:253-259. Gallup World Poll 2021/2022,
125 countries, N = 129,902. One perception-gap item: the perceived share of 100 other respondents in the
country willing to contribute 1% of household income every month to fight global warming (H, mean of the
0-100 answers) against the actual weighted Yes share on the same willingness question (T, same survey).

## Status

| item | rows | units | H range | T range | status |
|---|---|---|---|---|---|
| `climate_wtc1pct_perceived_share` | 125 | 125 countries | 19.4-64.7 | 36.6-93.6 | built; h_n blank (follow-up) |

Files: `pairs.csv` (shared v2 numeric schema plus `h_mean_table_s4`, `t_value_table_s4`,
`pct_dk_truth_question`), `items.yaml`, `sources.csv`, `unverified.csv` (no unverified rows; records the
open h_n follow-up), `transcription/` (both extraction passes of the three SI tables).


Built by `build.py` in this directory (`python3 -I build.py`; reads the downloads from `/tmp/v2dl/andre`, which are the files copied to `data/raw/v2/andre_2024_climate_wtp/`, and writes `pairs*.csv` and `transcription/`). The validation block below is its output.

## How the figures were extracted

H and T come from SI Table S12 ("National averages for WTC and perceived WTC after excluding missing
responses to either of the two questions", pp. S15-S17): the belief column is H, the willingness column
is T. Table S12 is used rather than Table S4 (the estimates behind the paper's Fig. 3, each question
averaged over its own non-missing respondents) because it computes H and T on the same respondent set,
which is the cleanest same-survey truth; Table S4's values are kept in `h_mean_table_s4` and
`t_value_table_s4`. The two tables differ by at most 1.3 points on H and 8.5 points on T (Table S17
shows the belief question has high missingness in some countries, e.g. Zambia 41.1%, Cambodia 39.5%).
`pct_dk` is the Table S17 missing share for the belief question (DK and Refused are coded missing).

Question wording is verbatim from the article's Methods section ("Survey questions"), which prints the
country placeholder as "[the United States]"; kept as printed in `items.yaml`.

## Two-pass transcription

Both passes are scripted from the SI PDF's text layer: pass 1 `pdftotext -layout`, pass 2 `pdftotext -raw`
(content-stream order), each parsed independently into `transcription/table_s{4,12,17}_pass{1,2}_*.csv`.
All cells agree (0 disagreements over 126 x 5 + 126 x 2 + 125 x 4 cells including the World rows). The
earlier search session's `/tmp/pcc_research/pgap_sub/andre2024_SI.txt` (a third, separate pdftotext run)
was used for the initial read and matches the printed rows quoted in the search note (US 48.7/33.2,
Germany 68.1/39.6, China 81.5/55.6, India 72.0/36.7).

## Validation

```
table_s4 pass1 rows 126 pass2 rows 126 countries 126
table_s12 pass1 rows 126 pass2 rows 126 countries 126
table_s17 pass1 rows 125 pass2 rows 125 countries 125
cells disagreeing: 0
VALIDATION: rows=125 units=125 items=1
  h_value range 19.4-64.7; t_value range 36.6-93.6; blank t_value: 0; outside [0,100]: 0
  countries where H > T: 0 of 125; mean gap (T-H) 30.9
  pct_dk (belief missing share) range 0.0-41.1
  S12 vs S4 |diff| max: H 1.3, T 8.5
```

## Decisions

* 2026-11-25: H and T taken from SI Table S12 (same respondents for both questions); Table S4 values kept
  alongside. Rationale above.
* 2026-11-25: h_stat = mean (the SI reports national averages of the 0-100 answers; no medians are
  printed). h_median blank.
* 2026-11-25: h_n left blank rather than filled with the paper's "approximately 1,000"; the exact per-country
  n is in the replication archive, which was unreachable.
* 2026-11-25: ISO3 assigned by hand from the printed country names (Kosovo XKX, Taiwan TWN, Hong Kong HKG).

## Caveats and follow-ups

* Fieldwork is given only as "Gallup World Poll 2021/2022"; `fieldwork_start`/`end` are the years.
* The belief question's missing share exceeds 25% in 15 countries (Table S17); `pct_dk` carries it per row.
* Follow-up: fetch per-country n from https://doi.org/10.15185/gccs.1 when the IZA host is reachable.
