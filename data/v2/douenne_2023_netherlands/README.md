# douenne_2023_netherlands

Douenne, Sund and van der Weele, *Do People Distinguish Income from Wealth Inequality? Evidence from the
Netherlands*, World Inequality Lab Working Paper 2024/15 (May 2024; also CEPR DP19174, June 2024; the author's
site lists it as R&R at The Economic Journal with Wasilewska added). Survey experiment in the LISS panel
(CentERdata, population-register sample), June-July 2023 wave, 4,501 of 6,351 invited responded (70.9%).
Two perceived-inequality items, each answered on a 0-100 slider after a video defining income, wealth and the
"10 people / pie" measure. Built 2026-11-25. Wave id `liss_2023`; one unit (NLD, country).

## Status per item

| item_id | wording status | H (mean, median, N) | T (year) | definition_match | status |
|---|---|---|---|---|---|
| income_top10_share | verbatim English translation (appendix C, Q1a) | 46.4, 44, 1,119 (Income arm) | 26 (2016, CPB post-tax-and-transfer) | yes | built |
| wealth_top10_share | verbatim English translation (appendix C, Q1b) | 49.8, 50, 1,108 (Wealth arm) | 62 excl. pensions (2018, CBS households); 48 incl. pensions in `definition_note` | approximate | built |

`unverified.csv` is empty: both in-scope items have a public figure and a truth value.

## Files

| File | Content |
|---|---|
| `pairs.csv` | 2 rows, shared v2 numeric schema (`source_id ... source_page_or_table`) |
| `items.yaml` | 2 items: verbatim wording, response format, item_type share, logit, truth source, notes |
| `sources.csv` | the WIL working paper (sha256), CPB DP 436 (sha256), the CBS longread (read online), the OWID/WID cross-check CSV (sha256) |
| `transcription/pass1_layout.csv`, `transcription/pass2_raw.csv` | 33 fields each, with pdf page, printed page, text line and context |
| `unverified.csv` | header only |
| `validate.py` | the checks printed under Validation (`python3 -I data/v2/douenne_2023_netherlands/validate.py`) |
| `data/raw/v2/douenne_2023_netherlands/` (gitignored) | the two PDFs and the OWID CSV |

## Extraction method

The 44-page WIL PDF carries the paper (pp. 1-20) and its online appendix (appendix pp. 1-23 = pdf pp. 22-44),
which includes Table A.2 (sample size per treatment cell), Table A.4 (summary statistics of the perceived
shares by treatment), appendix C "Survey (English translation)" with the questionnaire, and appendix D with
the video scripts and definitions. Everything was read from the text layer: pass 1 `pdftotext -layout`,
pass 2 `pdftotext -raw`, each recorded with its own line numbers. Page references in `pairs.csv` give the
printed page (main text or "online appendix p.N") and the pdf page.

* H: Table A.4 (appendix p.12, pdf p.33), "Average" and "50th percentile" rows, column 1 (Income treatment)
  and column 2 (Wealth treatment). These equal the figures in Section 3.1 (p.8) and the abstract. H is a mean
  (`h_stat = mean`); the median, IQR and SD are in the transcription files and `items.yaml`.
* N: Table A.2 (appendix p.10, pdf p.31) column totals, Income 1,119 and Wealth 1,108. The per-item number
  of valid answers is not printed; Figure I (p.9) pools both arms at N = 2,193, i.e. 34 fewer than
  1,119 + 1,108, so item non-response is at most about 1.5%.
* T: the values the paper states and showed to respondents as the "correct response" (p.2, Section 2.2,
  footnotes 7 and 9): 26% of total income to the top 10% (Bruil et al. 2022, CPB DP 436, post-tax-and-transfer,
  distributional national accounts for 2016, "reduce the top 10%'s income share from 31% to 26%") and 62% of
  total wealth to the top 10% excluding pension wealth (CBS Statistische Trends, 3 Dec 2020: "In 2018 was het
  aandeel 62 procent bij het vermogen exclusief pensioen, en 48 procent bij het vermogen inclusief pensioen",
  households). `t_flag = paper_stated_wid_cbs`; `t_reference_year` 2016 and 2018 come from the CPB paper and
  the CBS longread respectively, not from the WIL paper, which gives no year.
* Wording: appendix C prints the questionnaire in English translation (Q1a, Q1b; "Slider from 0% to 100%").
  The Dutch on-screen text is not in the working paper; `wording_status` records this. No separate online
  appendix exists beyond the one bound into the PDF, so the CEPR and WID document pages were not needed.

## Two-pass outcome

33 fields (means, medians, quartiles, SDs for the Income, Wealth and Both arms, cell and arm sizes, total N,
Figure I N, the three truth values at each place they are printed, fieldwork months and both question texts)
were transcribed from the layout text and, independently, from the raw content-stream text. All 33 agree;
nothing had to be resolved. `validate.py` recomputes the comparison and checks that `pairs.csv` and
`items.yaml` carry the transcribed values. Both passes were done by the same model session; no human
spot-check yet.

## Cross-checks (not used for T)

* CBS longread (fetched 2026-11-25): 62% / 48% for 2018, households; the page also gives 47.8% and 49.2% for
  the pension-inclusive share under alternative pension-return assumptions, with 48% as the headline.
* CPB page for DP 436: "taxes and government spending reduce the top 10%'s income share from 31% to 26%";
  the PDF states the accounts are "for the year 2016".
* WID.world via the Our World in Data mirror (`owid_income-share-top-10-before-tax-wid_NLD.csv`): top-10%
  pre-tax national income share for the Netherlands 29.37 (2019), 29.37 (2020), 29.65 (2021), 29.98 (2022).
  Pre-tax, so above the 26% post-tax truth; consistent with the paper's claim that its figures "closely match"
  WID. The OWID wealth-share and after-tax grapher slugs returned 404, and the WID country page prints no
  figures as text, so the top-10% net personal wealth share was not cross-checked.

## Decisions

* 2026-11-25: H is the single-question treatment arm (Income arm for income, Wealth arm for wealth), the
  figures the paper reports as its headline (46.4 vs 26, 49.8 vs 62). The Both arm (46.3 / 53.9, N = 1,099)
  is recorded in `items.yaml` and `definition_note` only, not as extra rows, so each item has one row per unit.
* 2026-11-25: T is the paper's stated truth. The paper names the sources (CPB/Bruil et al. 2022 matching
  WID.world and CBS for income; CBS 2020 longread for wealth); the reference years were taken from those
  sources. The pension-inclusive 48% is kept in `definition_note` as the alternative wealth truth.
* 2026-11-25: wealth `definition_match = approximate` on two grounds recorded in `definition_note`: the CBS
  figure is per household while the question and video are individual-level (joint assets split in half),
  and a third of the Wealth arm (378 of 1,108) saw the pension-inclusive definition (the paper finds no
  difference in perceptions, Figure A.3). Income `definition_match = yes`: the video defines income as
  after-tax income including transfers, which is the CPB post-tax-and-transfer concept.
* 2026-11-25: `h_n` is the arm size from Table A.2, with the Figure I pooled N (2,193) noted, because the
  per-item count of valid answers is not printed.
* 2026-11-25: `pct_dk` left blank: slider with no don't-know option.
* 2026-11-25: wording taken from the paper's own English translation of the questionnaire; the Dutch
  original is a follow-up.

## Follow-ups

* Dutch on-screen wording: the LISS data archive (dataarchive.lissdata.nl) or the authors' replication files
  would give the original text of Q1a/Q1b; `wording_status` should then change to `verbatim`.
* Per-item valid N: only recoverable from the microdata (available on request per the paper).
* WID.world top-10% net personal wealth share for the Netherlands (adults, equal-split) for a like-for-like
  cross-check of the 62% household figure.
* Human spot-check of `pairs.csv` against the PDF.

## Validation

`python3 -I data/v2/douenne_2023_netherlands/validate.py`, run 2026-11-25:

```
1. pairs.csv: 2 rows; columns match the shared schema: True
   ranges 0-100, no blank t_value, h_stat = mean, pct_dk blank: ok
   items: {'income_top10_share': ('46.4', '44', '1119', '26', '2016', 'yes'), 'wealth_top10_share': ('49.8', '50', '1108', '62', '2018', 'approximate')}
2. two-pass comparison: 33 fields in pass 1 (layout), 33 in pass 2 (raw); disagreements: none; fields in one pass only: none
3. pairs.csv values equal the transcribed fields (h_mean, h_median, h_n, t_value): ok
4. items.yaml item_ids ['income_top10_share', 'wealth_top10_share'] == pairs.csv item_ids: True
   wording in items.yaml equals the transcribed appendix text for both items: ok
5. unverified.csv: 0 rows
RESULT: all checks passed
```
