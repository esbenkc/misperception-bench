# moreincommon_2022_2023

Perception-gap rows from two More in Common (US) reports: *Defusing the History Wars* (YouGov, 2022; wave
`mic_history_2022`) and *Promising Revelations: Undoing the False Impressions of America's Faithful* (YouGov,
2023-24; wave `mic_faith_2023_24`). One group (a party, or respondents outside a faith group) estimates the share
of a target group that agrees with a statement; the target group's actual share, measured in the same survey, is
T. `truth_type = same_survey`, `t_flag = same_survey_printed`. Unit = the (estimator, target) pair,
`unit_type = group`, `unit_id` like `US_rep_estimating_dem`, with `estimator` and `target` columns. Built
2026-11-25.

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs.csv` | estimator x target x statement | 53 (32 history, 21 faith) | `build.py` |
| `items.yaml` | statement (or trait) | 28 (15 history, 13 faith) | hand-written |
| `sources.csv` | document | 3 | hand-written; sha256 of each raw PDF |
| `transcription/pass1_textlayer.csv` | chart row read off the `pdftotext` text layer (-layout and -raw) | 39 | hand-transcribed from the text layer; `build.py` checks every token string against `pdftotext -raw` |
| `transcription/pass2_visual.csv` | the same chart rows read off the rendered pages (`pdftoppm -r 110`) | 39 | hand-transcribed from the images |
| `unverified.csv` | item not built, or built with a caveat | 2 | hand-written |
| `data/raw/v2/moreincommon_2022_2023/` | the three PDFs, gitignored | | re-fetch with the URLs in `sources.csv` |

Rebuild and validate: `python3 -I data/v2/moreincommon_2022_2023/build.py` (needs `pdftotext`).

## Status per item

All 28 items are built; no item was withheld for a missing truth value. Status codes: `verbatim` = statement and
estimate stem both printed; `partial` = statement printed verbatim, estimate stem only paraphrased.

| item_id | targets (estimators) | rows | H | T | wording |
|---|---|---|---|---|---|
| hw_declaration_constitution_freedom | democrats (republicans, independents) | 2 | 45, 51 | 92 | verbatim |
| hw_washington_lincoln_admired | democrats | 2 | 42, 47 | 87 | verbatim |
| hw_not_disempowered | democrats | 2 | 46, 50 | 87 | verbatim |
| hw_achievements_ugly_errors | democrats; republicans (democrats, independents) | 4 | 55, 55; 41, 53 | 95; 91 | verbatim |
| hw_constitution_preserved | democrats | 2 | 40, 47 | 80 | verbatim |
| hw_not_personally_responsible | democrats | 2 | 43, 44 | 83 | verbatim |
| hw_teachers_political_beliefs | democrats | 2 | 43, 46 | 83 | verbatim |
| hw_not_ashamed_american | democrats | 2 | 42, 52 | 71 | verbatim |
| hw_responsibility_learn_past | republicans | 2 | 35, 53 | 93 | verbatim |
| hw_mlk_rosa_parks | republicans | 2 | 38, 54 | 93 | verbatim |
| hw_slavery_jim_crow | republicans | 2 | 32, 47 | 83 | verbatim |
| hw_america_better_progress_equality | republicans | 2 | 31, 44 | 77 | verbatim |
| hw_shared_and_group_history | republicans | 2 | 30, 46 | 72 | verbatim |
| hw_progress_reducing_prejudice | republicans | 2 | 50, 48 | 83 | verbatim |
| hw_minorities_still_prejudice | republicans | 2 | 30, 41 | 52 | verbatim |
| pr_good_christian_republican | evangelicals (non-Evangelicals) | 1 | 55 | 20 | partial |
| pr_good_christian_democratic | mainline_protestants | 1 | 33 | 11 | partial |
| pr_good_catholic_republican | catholics | 1 | 39 | 20 | partial |
| pr_good_lds_republican | latter_day_saints | 1 | 32 | 19 | partial |
| pr_good_jew_democratic | jews | 1 | 40 | 28 | partial |
| pr_good_muslim_democratic | muslims | 1 | 36 | 34 | partial |
| pr_party_most_important_identity | evangelicals (non-Evangelicals; Evangelicals themselves), catholics | 3 | 41; 37; 37 | 4; 4; 10 | partial |
| pr_share_republican | evangelicals, catholics | 2 | 63, 53 | 46, 31 | partial |
| pr_religion_important | jews_under_30 (jews_over_30), muslims_under_30 (muslims_over_30) | 2 | 35, 46 | 69, 94 | partial |
| pr_being_jewish_important | jews_under_30 | 1 | 44 | 78 | partial |
| pr_being_muslim_important | muslims_under_30 | 1 | 51 | 92 | partial |
| pr_all_religions_belong | evangelicals, muslims, catholics, religious_nones (religious Americans) | 4 | 47, 52, 57, 67 | 78, 75, 79, 82 | partial |
| pr_church_state_separation | muslims, evangelicals | 2 | 46, 46 | 58, 57 | partial |

## Provenance

**Defusing the History Wars** (`mic_history_wars_2022.pdf`, 68 pp., December 2022; URL and sha256 in
`sources.csv`). The perception-gap charts are Figure 0.1 (Democrats as target, PDF p.9) and Figure 0.2
(Republicans as target, p.10), reprinted unchanged as Figures 1.2 (p.22) and 1.1 (p.21). Each chart prints three
labelled dots per statement (the out-party's estimate, Independents' estimate, the target party's actual share
agreeing) and a "Gap %" column equal to actual minus the out-party estimate. Question text printed under each
chart: "[Democrats] Do you agree or disagree with the following statements? [Republicans/Independents] What
percentage of Democrats do you think agree with the following statements?" (and the mirror). The response
format of the estimate (slider or typed number) is not described; "agree" is "somewhat or strongly agree" by the
appendix tables. Methodology (pp.16-17): three YouGov surveys of adult U.S. citizens, weighted to be
representative (Survey 1: 12 May - 2 Jun 2022, N=2,500; Survey 2: 14-28 Jul 2022, N=1,500; Survey 3: 26 Aug -
1 Sep 2022, N=1,500). Which survey carried the estimate battery is not stated. The appendix note on item 7
(p.53) says: "Several questions were fielded in multiple surveys. The data above were collected in American
Identity Survey 2 among the full sample. The question was re-fielded to a partial sample in American Identity
Survey 3 and this more recent data is presented in the perception gap charts elsewhere in the study." So the
charts' actual values are Survey 3 partial-sample data for at least the seven statements the appendix tabulates;
`fieldwork_start/end` are the Survey 3 dates for all 32 rows, `h_n` is blank (partial-sample n not stated), and
`definition_note` records the basis. The appendix's Survey 2 full-sample party figures differ from the charts
by up to 6 points, consistent with the note (Dem/Rep agree, Survey 2 vs chart): responsibility to learn 91 vs
93 (Rep); achievements and ugly errors 94/91 vs 95/91; not ashamed 65 vs 71 (Dem); slavery and Jim Crow 89 vs
83 (Rep); MLK and Rosa Parks 94 vs 93 (Rep); shared and group history 78 vs 72 (Rep); Washington and Lincoln 84
vs 87 (Dem). The perception-gap method (p.17) averages per-person gaps; the charts' estimate dots are read as
the mean estimate (`h_stat = mean`), which the printed Gap % confirms arithmetically for every row.

**Promising Revelations** (`promising_revelations_full.pdf`, 140 pp., released 17 September 2024; URL and sha256
in `sources.csv`). Methodology (pp.10-11): YouGov online, Survey 1 25 Sep - 30 Oct 2023 with 4,200 U.S. adults
plus oversamples of 500 Jewish, 500 Muslim, 100 Latter-day Saint and 500 Bay Area respondents (Jewish and Muslim
oversampling paused 10-19 Oct 2023); Survey 2 10-22 Jan 2024, 2,000 recontacts. The survey carrying the
perception-gap items is not stated; every figure is sourced "More in Common/YouGov, 2024"; `fieldwork_start/end`
span both surveys and `t_reference_year` is 2023. The appendix (p.136) defines the perception gap as the
difference between the estimate of a group's views by respondents outside that group ("we simply averaged across
estimates", so `h_stat = mean`) and the group's measured share. The estimate stem is only paraphrased (footnote
21, p.25: "we asked respondents to estimate the percentage of Evangelicals who believe that 'being a good
Christian means supporting the Republican party'"), so all 13 faith items carry `wording_status: partial` in
`items.yaml`; the statements themselves are printed verbatim on the figures and (for the belonging statement)
under Figure 3.1 with the agree/disagree stem. Figures used: 1.13 and 1.14 (p.25), 1.20 (p.29), 1.A (p.38),
1.C (p.40), 2.9 (p.53), 2.10 (p.55), 3.2 (p.58, with the per-group distributions of Figure 3.1), 3.12 (p.67).
Figures 1.14 and 1.20 restate two Figure 1.13 rows with identical values (one row each in `pairs.csv`). The
Evangelicals' estimate of their own group (37 vs 4) is printed only in the body text of p.25 and is one row with
`estimator = evangelicals`. Figures 2.9 and 2.10 are within-group, cross-age gaps (Jews/Muslims over 30
estimating those under 30), kept as group pairs. Figure 1.A/1.C rows are trait shares (share identifying as
Republican), not statements. `pct_dk`, `h_median` and `h_n` are not printed for any row.

## Transcription check

Every number went through two passes. Pass 1 (`transcription/pass1_textlayer.csv`) was read off the
`pdftotext -layout` and `-raw` output of each figure page and records the raw token string as printed (e.g.
"92 51 45"); `build.py` check 2 re-runs `pdftotext -raw` on the cited page and asserts the token string is
present (for the 2022 charts also on the reprint page, 21 or 22). Pass 2 (`transcription/pass2_visual.csv`)
was read independently off the rendered pages (`pdftoppm -r 110`), using the dot colours and legend to assign
each value to estimator or actual. All 39 chart rows agree on every value (check 1); the restated rows of
Figures 1.14 and 1.20 match Figure 1.13 (check 3); and the printed Gap % equals |actual - estimate| for every
row (check 4), with one rounding exception (Figure 1.C prints 21 for 53 - 31). One assignment needed the gap
rule: in Figure 0.2 the two estimate labels for "America has made significant progress in reducing prejudice"
are adjacent (48, 50); Gap % 33 = 83 - 50 and the blue dot make the Democrats' estimate 50 and the Independents'
48 (the candidate-search notes had read it as 48). Both passes were done by the same model session.

## Decisions

* 2026-11-25: unit is the (estimator, target) pair; Independents' estimates are separate rows (`estimator =
  independents`), not merged with the out-party estimate. A statement asked about both parties
  (hw_achievements_ugly_errors) is one item with two targets.
* 2026-11-25: 2022 fieldwork recorded as Survey 3 (26 Aug - 1 Sep 2022) on the strength of the appendix note;
  stated for 7 of the 16 statements, assumed for the rest (`definition_note`). The Survey 2 full-sample figures
  are kept here as a cross-check, not as T.
* 2026-11-25: 2023-24 rows are built although the estimate stem is paraphrased (`wording_status: partial`), because
  the H and T numbers are verified; the wording limitation is logged in `unverified.csv` and `items.yaml`.
* 2026-11-25: `t_reference_year` is 2022 and 2023 (fieldwork year of the actual-share measurement).
* 2026-11-25: within-group cross-age gaps (Figures 2.9, 2.10) and the Evangelicals' self-estimate are kept, with
  the estimator named in `estimator` so they can be filtered.

## Follow-ups

* The 2023-24 estimate stem and response format (slider / typed), and `pct_dk`, are not in the PDF; More in Common
  offers subgroup data on request (us@moreincommon.com, appendix p.137).
* The 2022 estimate battery's survey and sample size (partial sample of Survey 3) are not stated; the
  "Americans' Views" toplines were not found online.
* The July 2024 omnibus violence item (`unverified.csv`) would need a topline before it could be built.
* More in Common's 2025 "Perception Gaps" reports (Trump's Return, Shared Ideals, Divergent Realities, Americans'
  Environmental Blind Spot) were not read; candidates for a later wave.

## Validation results

`python3 -I data/v2/moreincommon_2022_2023/build.py`, 2026-11-25:

```
1. Two-pass check: 39 transcription rows, 0 disagreements 
2. Text-layer check: pass-1 token strings not found in pdftotext -raw of the cited page: none
3. Restated charts (Figures 1.14, 1.20) agree with Figure 1.13: yes
4. Printed Gap % equals |actual - primary estimate|: all rows (Figure 1.C prints 21 for 53 - 31 = 22, accepted as rounding)
5. pairs.csv rows: 53 (mic_history_2022: 32, mic_faith_2023_24: 21)
   mic_history_2022: h range 30-55, t range 52-95, units 4, items 15
   mic_faith_2023_24: h range 32-67, t range 4-94, units 10, items 13
6. Values outside [0,100]: 0; blank t_value: 0
7. Items in pairs.csv without an items.yaml entry: none; items.yaml entries unused: none
8. Rows per unit: US_dem_estimating_rep=8, US_evangelical_estimating_evangelical=1, US_ind_estimating_dem=8, US_ind_estimating_rep=8, US_jews_over30_estimating_jews_under30=2, US_muslims_over30_estimating_muslims_under30=2, US_noncatholic_estimating_catholic=4, US_nonevangelical_estimating_evangelical=5, US_nonjewish_estimating_jewish=1, US_nonlds_estimating_lds=1, US_nonmainline_estimating_mainline=1, US_nonmuslim_estimating_muslim=3, US_religious_estimating_nones=1, US_rep_estimating_dem=8
RESULT ok
```
