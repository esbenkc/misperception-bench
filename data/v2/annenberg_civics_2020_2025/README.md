# annenberg_civics_2020_2025

Annenberg Public Policy Center (APPC) Constitution Day Civics Survey, waves 2020 to 2025, United States only.
Categorical source for the fact-question track (public answer distribution H vs the constitutional answer T),
plus one numeric slider item (2023) in `pairs.csv`. Built 2026-11-25.

| wave | fieldwork | mode | n (base) | source file |
|---|---|---|---|---|
| `appc_2020` | 4-9 Aug 2020 | phone (SSRS RDD CATI) | 1,009 | APPC_Appendix_Civics_2020.pdf |
| `appc_2021` | 3-8 Aug 2021 | phone | 1,007 | Appendix_APPC_Civics_Sept_2021.pdf |
| `appc_2022_phone` | 2-13 Aug 2022 | phone | 1,113 | Appendix_APPC_Civics_Sept_2022a.pdf (rights count: 2023 topline p.2) |
| `appc_2022_online` | 2-8 Aug 2022 | online (SSRS Opinion Panel; 38 by phone) | 1,584 | APPC_Con_Day_Topline_2023_final.pdf |
| `appc_2023` | 9-15 Aug 2023 | online (SSRS Opinion Panel; 40 by phone) | 1,482 | APPC_Con_Day_Topline_2023_final.pdf |
| `appc_2024` | 1-23 May 2024 | online (APPC Democracy Study National Panel, ABS; 79 by phone) | 1,590 pledge-takers of 1,620 | APPC_Con_Day_Topline_2024.pdf |
| `appc_2025` | 5-18 Aug 2025 | online (ASAPH panel wave 25) | 1,699 (press page: 1,684; topline used) | Constitution_Day_Topline_2025.pdf |

APPC warns that the 2022/23 change from phone to online raised scores (mode-effects white paper); the `mode`
column carries this and `appc_2022_phone` / `appc_2022_online` are the parallel samples of that year.

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | item x wave | 85 | `build.py` |
| `pairs.csv` | the 2023 slider item | 1 | `build.py` |
| `items.yaml` | item | 27 (26 categorical + 1 share) | `build.py` from its `ITEMS` table |
| `sources.csv` | document or web page | 11 | hand-written |
| `unverified.csv` | item not built, with reason | 5 | hand-written |
| `transcription/pass1_layout.csv` | item x wave, values as printed (pass 1) | 86 | `build.py` (typed tables) |
| `transcription/pass2_raw_check.csv` | item x wave, re-extracted tokens and match status (pass 2) | 86 | `build.py` |
| `data/raw/v2/annenberg_civics_2020_2025/` | downloads, gitignored | 8 PDFs | see `sources.csv` |

Schema of `pairs_categorical.csv` = `data/categorical/pairs_categorical_v1.csv` plus `mode` (phone/online) after
`n_country`. `pairs.csv` uses the v2 numeric schema.

## Status per item and wave

`x` = built, `.` = not asked or not printed. Values are `pct_correct`.

| item | 2020 | 2021 | 2022 ph | 2022 on | 2023 | 2024 | 2025 | truth |
|---|---|---|---|---|---|---|---|---|
| appc_branches_named (all three) | 51 | 56 | 47 | 72 | 66 | 65 | 70 | Art. I-III |
| appc_first_amendment_speech | 73 | 74 | 63 | 77 | 77 | 74 | 79 | First Amendment |
| appc_first_amendment_religion | 47 | 56 | 24 | 54 | 40 | 39 | 48 | First Amendment |
| appc_first_amendment_press | 42 | 50 | 20 | 38 | 28 | 29 | 34 | First Amendment |
| appc_first_amendment_assembly | 34 | 30 | 16 | 42 | 33 | 27 | 36 | First Amendment |
| appc_first_amendment_petition | 14 | 20 | 6 | 22 | 9 | 11 | 12 | First Amendment |
| appc_first_amendment_bear_arms (correct = not named) | 97 | 97 | 91 | 85 | 78 | 78 | 79 | Second Amendment |
| appc_first_amendment_count (all five) | . | . | 1 | 16 | 5 | 7 | 9 | First Amendment |
| appc_final_say_constitutionality | 51 | 51 | 46 | 46 | 54 | 56 | . | Art. III, Marbury |
| appc_five_four_ruling | 54 | 61 | 55 | 74 | 71 | 73 | . | Art. III |
| appc_veto_override_fraction | 47 | . | . | . | . | . | . | Art. I s.7 |
| appc_senate_term_years | . | 35 | . | . | . | . | . | Art. I s.3 |
| appc_house_term_years | . | 36 | . | . | . | . | . | Art. I s.2 |
| appc_facebook_first_amendment (inaccurate) | . | 39 | 46 | 45 | 47 | . | . | state-action doctrine |
| appc_unreasonable_searches_bill_of_rights | . | . | 78 | . | . | . | . | Fourth Amendment |
| appc_congress_cannot_establish_religion | . | . | 76 | . | . | . | . | Establishment Clause |
| appc_veto_override_two_thirds_accuracy | . | . | 76 | . | . | . | . | Art. I s.7 |
| appc_president_may_ignore_ruling (inaccurate) | . | . | 73 | . | . | . | . | Art. III, Cooper v. Aaron |
| appc_atheists_same_rights | . | . | 88 | . | . | . | . | Art. VI; Torcaso |
| appc_undocumented_no_rights (inaccurate) | . | . | 57 | . | . | . | . | Fourteenth Amendment; Plyler |
| appc_supreme_court_handgun_right | . | . | 82 | . | . | . | . | Heller (2008) |
| appc_judge_can_compel_testimony (inaccurate) | . | . | 63 | . | . | . | . | Fifth Amendment |
| appc_house_control_party | . | . | . | . | . | 56 | . | 118th Congress, R majority |
| appc_senate_control_party | . | . | . | . | . | 55 | . | 118th Congress, D majority |
| appc_justices_appointed | . | . | . | . | . | 86 | . | Art. II s.2 |
| appc_justices_life_term | . | . | . | . | . | 85 | . | Art. III s.1 |
| appc_scotus_unanimous_share (`pairs.csv`, mean estimate) | . | . | . | . | 35 vs ~50 | . | . | APPC footnote (topline_stated) |

Open-recall items are stored as the toplines code them. `appc_branches_named` has the three "named k branches"
categories in `pct_per_option` and the printed "could not name any" (2024-25: 0 recalled) in `pct_dk`. The First
Amendment per-right items are binary (`Named` = share naming the right, `Not named` = 100 minus that); `pct_dk`
carries the printed "can't name any" share for 2020-2023, which is a subset of `Not named`, and is blank for 2024-25
where only the 0-5 count is printed. For these per-right rows a `Not named` majority is a recall failure, not a
belief that the right does not exist, so they are not inheritance test cases in the sense of the categorical track;
`appc_first_amendment_count` (0-5 rights named, truth 5) and the bear-arms row (wrongly named, truth `Not named`) are
the cleaner summaries. Accuracy-scale items keep the four substantive options; `truth_option` joins the two correct
ones with ` | ` and `pct_correct` is the printed NET (which can differ from the option sum by one point through
rounding: 2022 phone Facebook NET 46 vs 21 + 24).

The 2023 numeric item CTVOTE9 ("what percent of cases were decided by a 9-0 or 8-1 vote") is in `pairs.csv`: h = the
printed average 35 (mean; n 1,482; don't know printed `*`), banded distribution 0-20: 39, 21-40: 19, 41-60: 22,
61-80: 15, 81-100: 4 (`transcription/pass1_layout.csv`). T = 50 with `t_flag = topline_stated`, from APPC's own
footnote "2023 Term ~50% 8-1, 9-0" (the 41-60 band is starred as correct). Cross-checks: CRS R47689 says "nearly half"
of the October Term 2022 merits decisions (56) were unanimous; ABC News (5 Jul 2023) counts more than half of 58
opinions as 9-0 or 8-1. `definition_match = approximate`.

## Extraction method and two-pass check

Pass 1: every table was read from `pdftotext -layout` output page by page and typed into the `ROWS` tables of
`build.py` with the full printed row (including the historical columns and the N) as the expected token list.
Pass 2: `build.py` runs `pdftotext -raw` on each PDF (content-stream order, a different text extraction), locates
each row by its question code and row label, and checks that the typed tokens appear contiguously in the row (plus
up to four continuation lines for wrapped labels). Result: all 86 rows (85 categorical + CTVOTE9) match
(`transcription/pass2_raw_check.csv`, column `status`); the first run had 13 anchoring failures (wrapped labels,
the 2023 topline's three-line row labels, a footnote digit glued to "0 Rights/Freedoms1") that were fixed by
re-anchoring, not by changing values. Page numbers in `source_page_or_sheet` are the PDF page of the row found by
pass 2. Both passes were done by the same model session on 2026-11-25; the rendered pages were not re-read.

Printed `*` (less than 0.5 percent) is stored as 0.5 in `pct_per_option` and `pct_dk` (2021 Senate "1 year", 2022
phone branches refused, Facebook and 5-4 "Don't know/Refused" in the online waves, CTVOTE9 don't know); printed `-`
is stored as 0. "Refused" is not an option and is excluded from `pct_per_option` (kept in
`transcription/pass1_layout.csv`), so option shares plus `pct_dk` sum to 100 minus refused, within rounding.

## Decisions (2026-11-25)

* Truth for every categorical item is the constitutional text or the controlling case, cited in `truth_source`;
  where APPC prints "Correct answer =" the coding agrees with it. The "final say" item is coded Supreme Court as APPC
  does (judicial review), although the question's "final responsibility" is contestable; noted in the item.
* 2024 party-control items take the 118th Congress at the May 2024 fieldwork: Republican House (222-213 at opening,
  history.house.gov), Democratic Senate majority (49 R, 48 D + 3 I caucusing with the Democrats, CRS R47470;
  Manchin's 31 May 2024 move to independent postdates fieldwork and changed no majority).
* The 2022 phone First Amendment count (0-5) is printed only in the 2023 topline, so that row's `source_file` is
  the 2023 topline.
* n for 2024 is the 1,590 pledge-takers that the topline says form the reported base, not the 1,620 completes.
* The 2021 January 6 "right to petition" item is not built: APPC codes no correct answer (`unverified.csv`).
* CTVOTE9 keeps APPC's approximate truth (`topline_stated`) rather than a count of our own; no row without a truth.
* The 2020 appendix URL is the press-page path `/appc-appendix-civics-survey-2020/`, which serves the PDF; the
  re-fetch is byte-identical (sha256) to the earlier download. The 2021 SCOTUS appendix URL follows the wp-content
  pattern of its siblings and was not confirmed from a press page (file unused).

## Follow-ups

* Replace the CTVOTE9 truth with a published count of October Term 2022 decisions by vote split (Supreme Court
  Database `majVotes`/`minVotes`, or the Epstein-Martin-Nelson term data report); SCOTUSblog's Stat Pack archive
  has no OT2022 edition.
* 2024/2025 toplines print no don't-know or refused shares for most items; the 2025 press page reports n = 1,684
  against the topline's 1,699.
* The 2016-2019 columns printed alongside (Freedom Forum SSRS surveys) are pre-2020 and were used only as pass-2
  tokens, not built.
* `scripts/validate_categorical.py` was not extended to this source (it reads `data/categorical/` only); the
  checks below are printed by `build.py`.

## Validation (printed by `python3 -I data/v2/annenberg_civics_2020_2025/build.py`, 2026-11-25)

```
1. pairs_categorical.csv: 85 rows, 26 items, waves: {'appc_2020': 10, 'appc_2021': 12, 'appc_2022_phone': 19, 'appc_2022_online': 11, 'appc_2023': 11, 'appc_2024': 14, 'appc_2025': 8}
   blank truth_option or pct_correct: 0
   pct_correct range: 1.0 to 97.0
   values outside [0,100]: none
   pct_per_option (+ pct_dk) outside 96-104 (refused excluded): none
2. pass 2 (pdftotext -raw) vs pass 1: 86 rows checked, 86 match, 0 not: none
3. inheritance test cases (public majority on a wrong option): 25, all First Amendment per-right rows with a 'Not named' majority (religion, press, assembly, petition; see the note above)
4. pairs.csv: 1 row; h=35 t=50 (topline_stated); blank truth: False
```
