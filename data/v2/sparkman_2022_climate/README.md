# sparkman_2022_climate

Sparkman, Geiger and Weber (2022), "Americans experience a false social reality by underestimating popular
climate policy support by nearly half", *Nature Communications* 13:4779 (CC BY). Ipsos eNation Omnibus, US
adults, N = 6,119, fieldwork April-May 2021 (Methods p.7; exact dates not printed). Respondents estimated,
as a free-response percent with no don't-know option, "the percent of Americans who" hold each of five
opinions (Table 2 wording, identical to the YPCCC polling items), then the same five for "those in their
state of residence". Truth is the contemporaneous YPCCC poll with the same wording (a separate sample; the
brief's `truth_type = same_survey`). Everything here is recomputed from the paper's open participant data,
so no number depends on reading a chart.

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs.csv` | unit x item | 377 (5 national, 15 party, 357 state) | `build.py` |
| `unverified.csv` | item x unit scope without a truth value | 8 | `build.py` |
| `items.yaml` | item | 7 | hand-written |
| `sources.csv` | document or data file | 12 | hand-written; sha256 of every raw file |
| `transcription/article_p{2,3,8}_pass1_layout.txt`, `_pass2_raw.txt` | article page text layer, two extractions | | `pdftotext -layout` / `pdftotext -raw` |
| `transcription/article_numbers_two_passes.csv` | printed actual/perceived value x pass | 10 | `build.py` (parsed from both passes) |
| `transcription/source_data_fig2.csv` | Source Data sheet "Figure 2" row (party x policy x perceived/actual) | 45 | `build.py` |
| `transcription/state_means.csv` | state: n, unweighted and weighted means and medians of all ten estimate columns, published gap vs recomputed gap | 51 | `build.py` |
| `validation/truth_crosscheck_ycom2021.csv` | state: Data File 3 truth vs YCOM 2021 release | 51 | `build.py` |
| `data/raw/v2/sparkman_2022_climate/` | downloads, gitignored | | see Re-fetching |

## Status per item

| item_id | target | units in `pairs.csv` | H (mean) | T | status |
|---|---|---|---|---|---|
| worry_climate_us | US adults | US; 3 parties; 51 states | 43.3 national | 66 (CCAM Dec 2020, adults) | verified; definition approximate ("climate change" vs "global warming") |
| carbon_tax_us | US adults | US; 3 parties; 51 states | 36.6 | 67 (PGW Dec 2020, registered voters) | verified; approximate (truth base = registered voters) |
| site_re_public_land_us | US adults | US; 3 parties; 51 states | 43.4 | 80 (PGW Dec 2020) | verified; approximate (registered voters) |
| re100_by_2035_us | US adults | US; 3 parties; 51 states | 39.5 | 66 (PGW Dec 2020) | verified; approximate (registered voters; PGW adds "wind, solar, or other") |
| green_new_deal_us | US adults | US; 3 parties; 51 states | 37.9 | 66 (PGW Dec 2020) | verified; approximate (registered voters; PGW adds the "members of Congress" framing) |
| worry_climate_state | own state | 51 states | 26.6-63.8 by state | 49-73 (YCOM state estimate, Data File 3) | verified against the authors' file; YCOM vintage inferred (see Truth) |
| carbon_tax_state | own state | 51 states | 23.1-55.1 by state | 55-76 (YCOM, Data File 3) | verified against the authors' file; vintage inferred |

Not built (in `unverified.csv`): own-state estimates for siting RE, 100% RE and the Green New Deal (Data File 3
prints NA at state level and YCOM has no matching item), and the party means of own-state estimates shown as
the "State" bars of Fig. 2 (the truth differs by each respondent's state).

## Provenance and extraction

**H.** Every H is computed with `python3 -I build.py` from Supplementary Data File 1
(`41467_2022_32412_MOESM4_ESM.csv`, 6,119 rows, no missing values in the ten estimate columns, all in
0-100, weights sum to 6,119). Column meaning from the codebook (Data File 2): `GRID_GTS1_1..5` = national
estimates (worry, carbon tax, siting RE, 100% RE, GND), `GRID_GTS2_1..5` = own-state estimates in the same
order, `MRK_STATE1` = state FIPS code, `QPID1`/`QPID_I` = party and lean, `Weight` = Ipsos weight.

* National rows: weighted mean and weighted median (`h_stat = mean (weighted, Ipsos weights)`), n = 6,119.
  The weighted means reproduce Table 1 and the p.3 text to one decimal (check 3).
* Party rows (`unit_type = group`, `US_dem_estimating_all`, `US_ind_estimating_all`, `US_rep_estimating_all`):
  partisans plus leaners (`QPID1` 1/2 or `QPID_I` 1/2; independents = `QPID_I` 3), which reproduces the
  Fig. 2 group sizes (2,777 / 1,022 / 2,320) and all 15 weighted means to 0.01 (check 4). The estimate
  target is US adults, so T is the national value; the YPCCC partisan actual support printed in the Fig. 2
  source data (e.g. Democrats 86.5% for a carbon tax, Republicans 43.5%) is recorded in `definition_note`.
* State rows (`unit_type = state`, `unit_id = US_<USPS>`, 50 states + DC): unweighted mean and median, as
  the paper's state figures are unweighted: 66 minus the unweighted state mean reproduces Fig. 4A and
  Suppl. Figs 2A, 2B, 3B, 4A and 4B for all 51 states to 0.01 (check 5). `h_n` is the state sample
  (7 for Alaska to 237 for Texas); eight states have n < 30 and carry a note in `definition_note`.
  Two kinds of state row: `*_us` items (residents of the state estimating the national share; T =
  national) and `*_state` items (residents estimating their own state; T = the state's YCOM estimate).

**T.** The authors' Supplementary Data File 3 carries the truth values they used: a `USA` row (66, 67, 80,
66, 66) and, per state, `Worried` and `CarbonTax` (the other three policies NA). Each national value was
traced to its YPCCC report, downloaded and read (`sources.csv`):

* worry: Climate Change in the American Mind, December 2020 (3-16 Dec 2020, 1,036 adults): 66% very or
  somewhat worried about global warming (PDF p.4, p.10). The March 2021 wave, closer to the Ipsos
  fieldwork, gives 65 (25 + 40; the report rounds to 64), kept as a cross-check only.
* the four policies: Politics & Global Warming, December 2020 (same fieldwork; 949 registered voters):
  carbon tax 67 (p.39), renewables on public land 80 (p.38), 100% renewable by 2035 66 (p.40), Green
  New Deal 66 (p.50), each "strongly" plus "somewhat" support. PGW reports registered voters only, while
  the Ipsos question asks about Americans, hence `definition_match = approximate` for all four.
* state truths: the Data File 3 values (`t_flag = ypccc_ycom_state_sdf3`). The authors say they used
  YPCCC's state-level MRP estimates "collected during the same year" but not which release. The YCOM
  2021 release (the only vintage still served, `storage.googleapis.com/projects.ypccc.tools/ycom/us/2021/`,
  released 2022) matches only 3 of 51 states for either item and differs systematically (worried
  +2.0 points on average, carbon tax -1.9; check 6), so Data File 3 is a different, earlier vintage,
  presumably the YCOM 2020 release available in spring 2021 (`t_reference_year = 2020`, inferred). The
  2021 values are kept in `validation/truth_crosscheck_ycom2021.csv`. YCOM 2021 also prints Hawaii equal
  to the national value for both items (a modelling gap), which Data File 3 does not.

## Transcription check

Only five pairs of numbers come from the PDF: Table 1 (actual and perceived for the four policies, p.3)
and the worry sentence on p.3 ("Mest = 43.3", "Mreal = 66"). Pass 1 = `pdftotext -layout`, pass 2 =
`pdftotext -raw`, parsed separately by `build.py` into `transcription/article_numbers_two_passes.csv`.
All ten values agree between passes, with Data File 3, with the Fig. 1 source data, and (perceived) with
the weighted means recomputed from the microdata (checks 2-3). Table 2 wording was read in both passes
of p.8 (identical apart from the raw pass dropping spaces inside long lines) and checked against the
codebook labels. Both passes were done by the same model session on 2026-11-25.

## Decisions

* 2026-11-25: H for state rows is the unweighted state mean, matching the published state figures; the
  weighted mean is kept in `transcription/state_means.csv`.
* 2026-11-25: party groups include leaners, as in the paper's Fig. 2.
* 2026-11-25: T for state rows is the authors' Data File 3 value, not the YCOM 2021 release, because the
  2021 release is a later vintage that reproduces none of the authors' values and has a Hawaii gap; the
  release vintage is recorded as inferred.
* 2026-11-25: `truth_type = same_survey` follows the brief (truth from the YPCCC poll with identical
  wording); `definition_note` on every row states that it is a separate YPCCC sample.
* 2026-11-25: Supplementary Fig. 3A (state gaps for 100% RE) in the Source Data equals 66 minus the state
  mean of the siting-RE column for all 51 states, so the published panel was computed from the wrong
  column; `pairs.csv` uses the 100% RE column (`GRID_GTS1_4`, codebook label "...by the year 2035") and the
  same slip is the likely reason Fig. 4B (average of four policy gaps) does not reproduce exactly. Not an
  input to any row.
* 2026-11-25: state rows with n < 30 are kept (the paper keeps them, with margins of error) and flagged.

## Follow-ups

* Confirm the YCOM release behind Data File 3 (YCOM 2020 files are no longer served; the YPCCC data
  download requires registration). If confirmed, set `t_reference_year` accordingly.
* Exact Ipsos fieldwork dates (the paper says April-May 2021) and the Ipsos panel documentation.
* Own-state estimates for the three policies without state truth could be built if a YCOM release with
  matching items appears (YCOM carries only a 20% RPS item, not the 2035 mandate).

## Validation results

Output of `python3 -I data/v2/sparkman_2022_climate/build.py`, 2026-11-25:

```
1. Rows: 377 in pairs.csv; by unit_type: country 5, group 15, state 357; items: ['carbon_tax_state', 'carbon_tax_us', 'green_new_deal_us', 're100_by_2035_us', 'site_re_public_land_us', 'worry_climate_state', 'worry_climate_us']
   h_value range 23.12-63.81; t_value range 49.0-80.0; outside [0,100]: 0; blank t_value: 0; blank h: 0; h_n range 7-6119
   state rows with n < 30: [('Alaska', 7), ('District of Columbia', 18), ('Hawaii', 25), ('Idaho', 29), ('Montana', 25), ('North Dakota', 20), ('Vermont', 21), ('Wyoming', 16)]
2. Two-pass transcription of the PDF numbers (actual/perceived) against Supplementary Data File 3 and the Fig. 1 source data:
   worry_climate: pass1 66.0/43.3 pass2 66.0/43.3 SDF3 actual 66.0 Fig1 source data 66.0 -> agree
   carbon_tax: pass1 67.0/36.6 pass2 67.0/36.6 SDF3 actual 67.0 Fig1 source data 67.0 -> agree
   site_re_public_land: pass1 80.0/43.4 pass2 80.0/43.4 SDF3 actual 80.0 Fig1 source data 80.0 -> agree
   re100_by_2035: pass1 66.0/39.5 pass2 66.0/39.5 SDF3 actual 66.0 Fig1 source data 66.0 -> agree
   green_new_deal: pass1 66.0/37.9 pass2 66.0/37.9 SDF3 actual 66.0 Fig1 source data 66.0 -> agree
   all agree: True
3. Recomputed weighted national means vs Table 1 / text (pass 1):
   worry_climate: recomputed 43.34 printed 43.3 -> agree
   carbon_tax: recomputed 36.64 printed 36.6 -> agree
   site_re_public_land: recomputed 43.44 printed 43.4 -> agree
   re100_by_2035: recomputed 39.47 printed 39.5 -> agree
   green_new_deal: recomputed 37.93 printed 37.9 -> agree
4. Party rows vs Fig. 2 source data (weighted means, partisans plus leaners):
   15 party rows, 15 agree within 0.01, 0 differ
5. State rows vs the published state figures (real minus unweighted state mean; Fig. 4A, Suppl. Figs 2-4):
   357 state figure values checked, 306 agree within 0.01; differing, by panel: {'worry_climate_us': 0, 'worry_climate_state': 0, 'carbon_tax_us': 0, 'carbon_tax_state': 0, 'site_re_public_land_us': 0, 're100_by_2035_us': 51, 'green_new_deal_us': 0}
   Suppl. Fig. 3A ('100% RE') equals 66 minus the unweighted state mean of the siting-RE column (GRID_GTS1_3) in 51/51 states: the published panel was computed from the wrong column; pairs.csv uses the 100% RE column (GRID_GTS1_4) with truth 66
6. State truths (Supplementary Data File 3) vs YCOM 2021 release (validation/truth_crosscheck_ycom2021.csv):
   worried: 3/51 states match after rounding; YCOM2021 minus SDF3 mean +1.97 (range -6.8 to +3.5)
   carbon tax: 3/51 match; YCOM2021 minus SDF3 mean -1.87 (range -8.2 to +0.3)
   YCOM 2021 national: worried 65.228, reducetax 65.831 (truth used: 66 and 67 from the Dec 2020 national surveys)
7. unverified.csv: 8 rows
```

## Re-fetching raw inputs

```
mkdir -p data/raw/v2/sparkman_2022_climate/yale
B=https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-022-32412-y/MediaObjects/41467_2022_32412
curl -L -o data/raw/v2/sparkman_2022_climate/sparkman2022.pdf https://www.nature.com/articles/s41467-022-32412-y.pdf
for f in MOESM1_ESM.pdf MOESM3_ESM.pdf MOESM4_ESM.csv MOESM5_ESM.xlsx MOESM6_ESM.csv MOESM8_ESM.xlsx; do
  curl -L -o data/raw/v2/sparkman_2022_climate/41467_2022_32412_$f "${B}_$f"; done
curl -L -o data/raw/v2/sparkman_2022_climate/yale/politics-global-warming-december-2020b.pdf https://climatecommunication.yale.edu/app/uploads/2021/01/politics-global-warming-december-2020b.pdf
curl -L -o data/raw/v2/sparkman_2022_climate/yale/climate-change-american-mind-december-2020.pdf https://climatecommunication.yale.edu/app/uploads/2021/02/climate-change-american-mind-december-2020.pdf
curl -L -o data/raw/v2/sparkman_2022_climate/yale/climate-change-american-mind-march-2021.pdf https://climatecommunication.yale.edu/app/uploads/2021/06/climate-change-american-mind-march-2021.pdf
curl -L -o data/raw/v2/sparkman_2022_climate/yale/ycom_us_2021_data.tsv https://storage.googleapis.com/projects.ypccc.tools/ycom/us/2021/data.tsv
curl -L -o data/raw/v2/sparkman_2022_climate/yale/ycom_us_2021_questions.tsv https://storage.googleapis.com/projects.ypccc.tools/ycom/us/2021/questions.tsv
P=data/raw/v2/sparkman_2022_climate/sparkman2022.pdf; T=data/v2/sparkman_2022_climate/transcription
for p in 2 3 8; do pdftotext -f $p -l $p -layout $P $T/article_p${p}_pass1_layout.txt; pdftotext -f $p -l $p -raw $P $T/article_p${p}_pass2_raw.txt; done
python3 -I data/v2/sparkman_2022_climate/build.py
```
The nature.com and springer static-content URLs served curl directly on 2026-11-25 (a browser User-Agent was
sent); the Yale report PDFs and the archived 2021 map data did too. The YPCCC "data download" form on the
YCOM page requires registration and was not used.
