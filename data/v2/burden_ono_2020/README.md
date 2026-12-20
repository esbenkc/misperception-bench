# burden_ono_2020

Burden and Ono 2020, "Ignorance is Bliss? Age, Misinformation, and Support for Women's Representation",
Public Opinion Quarterly 84(4):838-859 (doi:10.1093/poq/nfaa059). YouGov online panel, February 2019,
3,000 US adults (3,241 interviewed, matched down to 3,000; weighted by YouGov's post-stratification weight
on age, race, gender, education and 2016 vote). Fielded February 2019, published 2020 (article; Dataverse
2020-11-17): included under the publication-date rule only, as the search notes flag.

## Files

| File | One row per | Rows |
|---|---|---|
| `pairs.csv` | unit x item: US x Congress item (1) + state x state-legislature item (50) | 51 |
| `unverified.csv` | unit without a truth value (District of Columbia: no state legislature in the NCSL table) | 1 |
| `items.yaml` | item | 2 |
| `sources.csv` | document or dataset | 4 |
| `transcription/ncsl_2019_pass1_webfetch.csv` | NCSL 2019 state row, reading 1 (WebFetch summary of the page) | 50 |
| `transcription/ncsl_2019_pass2_curl_parse.csv` | NCSL 2019 state row, reading 2 (curl + HTML table parse; keeps the chamber cells and the territories/Total rows) | 56 |
| `build.py` | rebuild `pairs.csv` and `unverified.csv` and print the validation block: `python3 -I data/v2/burden_ono_2020/build.py` | |

Raw inputs (gitignored, sha256 in `sources.csv`): `data/raw/v2/burden_ono_2020/Burden_Ono_POQ_replication.dta`,
the do-file, `rieti_20e066.pdf`, `ncsl_women_in_state_legislatures_2019.html`.

## Extraction

* H: `build.py` reads the Stata file with pandas (`python3 -I`), drops the code 998 (skipped: 5 respondents on the
  Congress item, 3 on the state item) and computes the weighted mean and weighted median of the 0-100 slider per
  unit (weight `weight`, "Gen Pop Weight"). `h_value` = weighted mean, `h_median` = weighted median, `h_n` = valid
  answers, `pct_dk` = share who skipped the slider (no don't-know option was offered). States come from
  `inputstate` (FIPS codes with value labels). Check against the paper: unweighted Congress mean 38.4 / median 35
  reproduce the DP's "mean of 38% and median of 35%" (p.17); the weighted figures (39.17 / 37) and the pooled state
  figures (36.0 / 33) match the search notes.
* T, Congress: 23.7% as the paper states for the time of the survey (DP p.9: House 23.4%, Senate 25.0%, full
  Congress 23.7%; equals 127 of 535 seats of the 116th Congress). Two readings: the RIETI text layer and the PMC
  copy of the published article both print "23.7% in the full Congress". `t_flag = paper_stated_116th_congress`.
* T, states: the NCSL "Percentage of Women in the Legislature" column of its 2019 table, read twice by different
  methods (pass 1: WebFetch summary; pass 2: curl of the same page parsed as an HTML table). All 50 states agree on
  women, seats and percent. Consistency check: for 49 states the printed percent equals women/seats; for Michigan
  NCSL prints 57 women but the chamber cells give 42 + 11 = 53 and the printed 35.8% equals 53/148, so the printed
  percent is kept and the row's `definition_note` says so (NCSL's printed women total 2,166 also exceeds the sum
  of its state rows, 2,138, by the same kind of discrepancy). `t_flag = ncsl_2019`, `t_reference_year = 2019`.

## Decisions

* 2026-11-25: `fieldwork_start` / `fieldwork_end` are `2019-02` (the paper gives only "February 2019").
* 2026-11-25: the NCSL table is dated 25 July 2019, five months after fieldwork; state shares move by a seat or two
  through special elections and appointments, so the vintage is close but not exact. The authors coded their own
  state percentages but did not ship them in the replication file (16 variables only).
* 2026-11-25: state rows are kept whatever the state n (3 in Alaska and Wyoming up to 299 in California; 21
  states below 30); `h_n` lets the analysis filter. DC (n=10) goes to `unverified.csv`: no state legislature, no
  NCSL row.
* 2026-11-25: no row without a truth value; nothing else excluded.

## Validation (build.py output, 2026-11-25)

```
rows 51 (US 1, states 50); unverified 1
h_mean range 19.26 47.57 | t range 13.8 52.4
blank t: 0 | h_n min/median/max 3 44 299 | states with n<30: 21
US row: h_mean 39.17, h_median 37.0, h_n 2995, pct_dk 0.17, t_value 23.7
unweighted congress mean/median 38.4 35.0 | state all-resp weighted 36.0 33.0 n 2997
```

## Follow-ups

* Cross-check the state truths against CAWP's "Women in State Legislatures 2019" fact sheet (cawp.rutgers.edu
  returned HTTP 403 on 2026-11-25) or a February 2019 snapshot of the NCSL page (web.archive.org not reachable
  from this tool).
* The Japanese parallel survey (DP p.22, "exactly the same questions") is not in the replication data.
