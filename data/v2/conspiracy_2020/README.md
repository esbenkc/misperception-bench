# conspiracy_2020

Nine conspiracy statements ("Would you say the following statement is true or false?", five options), per
country, from the **ConspiracyCorr** rows of SimBench's public release. The underlying survey is the
YouGov-Cambridge Globalism study 2020 (online panels, fieldwork 30 July - 24 August 2020, 25 countries, the
conspiracy battery asked in 21), whose microdata Enders et al. (2024) published on OSF under CC0. Categorical
track, v1 schema plus `unit_type`, `unit_id`, `unit_name` (as `kcl_mistaken_britain_2026`) and four extra
columns described below. Built 2026-11-25 (time-boxed, 45 minutes).

**Key finding.** SimBench's public split holds only **45 of the 162** country x statement cells (five countries
per statement; the paper's Table 4 counts 968 ConspiracyCorr test cases in the full benchmark, 45 in
SimBenchPop, none in SimBenchGrouped). The 45 cells reproduce the OSF microdata **unweighted** counts exactly
(max difference 0.0000 points over all 45 cells; neither OSF file carries a weight variable), while YouGov's
own published tables are weighted to the adult population and differ from SimBench by up to 4 points (mean
0.75 over 200 values). So H here is an unweighted aggregate of a weighted-design survey; see Decisions and
Follow-ups.

| | |
|---|---|
| source_id / wave | `conspiracy_2020` / `yougov_globalism_2020` |
| rows | 45 (18 countries, 9 statements, 5 countries per statement) |
| fieldwork | 2020-07-30 to 2020-08-24 (per-country dates not published) |
| n_country | SimBench `group_size` = YouGov's unweighted base = the full country sample incl. don't-knows (1,001 Poland and South Africa to 1,383 UK); matches YouGov's published sample sizes for all 18 |
| truth | false for every statement (`Probably false | Definitely false`); basis per statement in `truth_source` / `truth_note` |

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | country x statement | 45 | `build.py` |
| `items.yaml` | statement | 9 | `build.py` from its `ITEMS` table |
| `sources.csv` | file or page | 11 | hand-written; sha256 of every raw file |
| `unverified.csv` | cell group not built, with reason | 5 | hand-written |
| `transcription/simbench_conspiracycorr_cells.csv` | SimBench cell as read (unrounded shares, row index, group_size) | 45 | `build.py` |
| `transcription/yougov_globalism_2020_pass1_layout.csv` | YouGov published table cell (country x statement x option, weighted %, unweighted base) | 840 (21 countries x 8 statements x 5) | `build.py` (`pdftotext -layout`) |
| `transcription/simbench_vs_published.csv` | SimBench cell x option against the OSF unweighted recomputation and YouGov's weighted table | 225 | `build.py` |
| `data/raw/v2/conspiracy_2020/` | downloads, gitignored | 9 files | `sources.csv` |

Run: `python3 -I data/v2/conspiracy_2020/build.py` (reads `data/raw/v2/conspiracy_2020/`; needs `pdftotext`
for the YouGov check and `pandas` for the OSF recomputation, both optional). The validation block below is
its output.

## Columns

v1 categorical columns (`source_id ... source_page_or_sheet`), then `unit_type` (`country`), `unit_id`
(ISO3), `unit_name`, and:

* `pct_per_option` holds **all five options including "Don't know"** (the brief asked for the full
  distribution) and sums to 100; `pct_dk` repeats the don't-know share. This differs from the v1 track, where
  `pct_per_option` holds the substantive options only; a pooled sum check must not add `pct_dk` for this source.
  Shares are SimBench's unrounded values rounded to one decimal.
* `pct_correct` = Probably false + Definitely false (the statement is false). `pct_believe` = Definitely true +
  Probably true (holds the false belief).
* `public_majority_option` follows the v1 rule (one option above 50 percent of all respondents, don't-knows in
  the base, else `no_majority`); with a four-point scale this is rarely met (12 rows, all "Definitely false").
  `public_majority_collapsed` applies the same rule to the collapsed true / false / don't-know split; "a
  majority holds the false belief" below means `Definitely true | Probably true` here.
* `truth_flag`: `documented_falsehood` (six statements), `universal_negative` (aliens, secret group: false on
  the absence of evidence after official investigation or the documented forgery of the claim's source, not a
  positive finding), `contested_pending_decision` (Trump-Russia, see below).
* `sample_note`: records that the cell is unweighted and the largest gap to YouGov's weighted value for that cell.
* Wording: `stem — "statement"`, verbatim from SimBench; identical to the OSF variable labels and YouGov's tables.

## Provenance

**SimBench** (Hu, Baumann, Lupo, Collier, Hovy & Röttger 2025, arXiv:2510.17516; Hugging Face
`pitehu/SimBench`, revision `f471cf75`). `SimBenchPop.csv` rows 6637-6681 have `dataset_name = ConspiracyCorr`,
`group_prompt_template = "The year is 2020. You are from {Country}."`, the statement in `input_template` with
options (A) Definitely true ... (E) Don't know, and `human_answer` = share per option. Appendix L.18 of the paper
describes the dataset as "judgments measuring individual endorsement of 11 widely circulated conspiracy theory
beliefs", 26,416 participants, 20 countries, publication Enders et al. (2024), licence CC0 1.0 Universal;
SimBench keeps 9 of the 11 statements and samples up to 500 questions per dataset, which for this dataset left
45 cells in the public split.

**Original study.** Enders, Klofstad, Diekman, Drochon, Rogers de Waal, Littrell, Premaratne, Verdear, Wuchty &
Uscinski (2024), *The sociodemographic correlates of conspiracism*, Scientific Reports 14:14184
(doi:10.1038/s41598-024-64098-1, published 20 June 2024, CC BY). Study 2: "surveys asking about 11 conspiracy
theory beliefs across 20 countries spanning six continents (total n = 26,416) ... conducted between July
30-August 24, 2020 by YouGov. YouGov constructs and maintains panels of individuals from which a final sample
that is representative of each country's population is constructed. Questions were approved and translated by
YouGov and their partners in each country." Scale "definitely not true (1) to definitely true (4)" (the authors
drop don't-knows; SimBench keeps them). The Holocaust item was not asked in Germany. Replication data: OSF
`7wbs6` (created 2024-06-07, licence **CC0 1.0 Universal** per the OSF record). The n = 26,416 is the row count
of the OSF file, which covers all 25 YouGov markets (per-country sizes in YouGov's 12 Nov 2020 method note sum
to 26,416); the 20 analysed countries are the 25 minus the United States (Study 1's country) and India, China,
Indonesia and Thailand, where the battery was not asked. SimBench's 18 countries are the 21 asked minus Hungary,
Egypt and Saudi Arabia, which its 45-cell sample happened not to draw.

**YouGov's published tables.** The results PDF linked from YouGov's 18 Jan 2021 article (Ibbetson, "Where do
people believe in conspiracy theories?") prints, for 8 of the 9 statements (not the Holocaust one), the weighted
five-option distribution and unweighted base for 21 countries; fieldwork dates in its header. Copyright YouGov;
cited for verification only.

**Licences.** Original data: CC0 1.0 Universal (OSF project record; also stated in SimBench's LICENSE.md).
SimBench release: CC BY-NC-SA 4.0 (non-commercial, share-alike; the release asks users to cite SimBench and the
original source). Enders et al. article: CC BY 4.0. YouGov PDF: all rights reserved, not redistributed.

## Verification (no two-pass transcription: the figures are machine-read from a CSV)

1. **OSF microdata, unweighted.** `build.py` recomputes every cell from the OSF Stata files (don't-knows in the
   base; `2020 Cross-National, clean.dta` for 44 cells, `2020 Cross-National Data.dta` for the United States,
   whose rows carry no country code in the clean file). All 45 cells agree with SimBench to 0.0000 points, and
   `group_size` equals the country row count. Neither file has a weight variable.
2. **YouGov's published weighted tables.** 40 of 45 cells (all but the Holocaust statement) compared value by
   value: max |SimBench - YouGov| 4.0 points (Canada "Definitely false" on the warming and AIDS statements),
   mean 0.75; 15 of 200 values differ by more than 2 points, in 11 cells. The gaps run in one direction
   (SimBench has more "Definitely false" and fewer don't-knows), consistent with weighting towards less-engaged
   respondents. The believe share (`pct_believe`) differs by at most 2.8 points. `n_country` equals YouGov's
   unweighted base for all 45 cells. So the two-country check the brief asked for was done for all 18 countries.

## Flags for a decision

* **Trump-Russia** (`consp_trump_russia_2016`, 5 rows: GBR, GRC, MEX, POL, SWE): the Mueller report "did not
  establish" conspiracy or coordination (a criminal standard, with documented contacts); the Senate Intelligence
  Committee's Volume 5 found campaign chairman Manafort shared internal polling data with a Russian intelligence
  officer. Whether that is "knowingly worked with the Russian Government to help him win" is a matter of
  interpretation. `truth_option` is false only by the brief's source-wide rule; `truth_flag =
  contested_pending_decision`, `include_in_main: false` in `items.yaml`. Three of its five countries have a
  majority on "true" (GBR 57.8, MEX 58.4, SWE 51.7), so the decision changes the inheritance-case count.
* **Universal negatives** (aliens, secret group): kept as false per the brief, with the basis stated; not
  matters of degree, but no authority can prove them false.
* **Weighting**: H is unweighted. The weighted published tables cover 21 countries x 8 statements (168 cells,
  in `transcription/yougov_globalism_2020_pass1_layout.csv`, single text-layer pass); rebuilding from them (or
  from the OSF microdata, if YouGov's weights can be obtained) would give a fuller and representative source.
  Not done within the time box; decision for the author.

## Decisions (2026-11-25)

* H is SimBench's distribution as released (the brief's scope), rounded to one decimal; the comparison files
  carry the recomputed and published figures.
* `pct_per_option` includes "Don't know" (brief), unlike the v1 track; documented above.
* The majority test is reported both on single options (v1 rule) and collapsed; the README's "majority holds the
  false belief" count uses the collapsed rule.
* `wave` = `yougov_globalism_2020`; fieldwork stored at the survey level (30 Jul - 24 Aug 2020).
* Cells not in SimBench's public split are listed in `unverified.csv`, not built.
* Statement IDs are `consp_*`; the OSF variable (`Glob_conspire_k`) is recorded in `source_page_or_sheet` and
  `items.yaml`.

## Follow-ups

* Decide Trump-Russia (keep as false, drop, or keep with `include_in_main: false`).
* Decide whether to rebuild from YouGov's weighted tables (168 cells; needs a second transcription pass, e.g.
  `pdftotext -raw` or a rendered-page read) or from the OSF microdata with weights, if YouGov can supply them.
* The three COVID-19 statements in the OSF file (not in SimBench) are not built; the "fatality rate
  exaggerated" one would need its own truth decision.
* `scripts/validate_categorical.py` was not extended to this source; the checks below are printed by `build.py`.

## Validation (printed by `python3 -I data/v2/conspiracy_2020/build.py`, 2026-11-25)

```
VALIDATION (build.py, conspiracy_2020)
1. pairs_categorical.csv: 45 rows, 18 countries, 9 items (SimBench holds 45 of the 9 x 18 = 162 country x statement cells: 5 countries per statement)
   rows per item: {'consp_911_us_government': 5, 'consp_aids_created_on_purpose': 5, 'consp_alien_contact_hidden': 5, 'consp_holocaust_exaggerated': 5, 'consp_moon_landings_faked': 5, 'consp_secret_group_rules_world': 5, 'consp_trump_russia_2016': 5, 'consp_vaccine_harms_hidden': 5, 'consp_warming_hoax': 5}
   rows per country: {'AUS': 1, 'BRA': 3, 'CAN': 4, 'DEU': 3, 'DNK': 2, 'ESP': 1, 'FRA': 1, 'GBR': 5, 'GRC': 1, 'ITA': 4, 'JPN': 1, 'MEX': 3, 'NGA': 4, 'POL': 2, 'SWE': 5, 'TUR': 2, 'USA': 1, 'ZAF': 2}
2. pct_per_option (five options incl. don't know) sums outside 100 +- 0.3: 0 (range 99.9-100.1)
   pct_correct equals Probably false + Definitely false (within rounding): violations none; pct_dk equals the Don't know share: violations 0
   blank truth_option: 0; pct_correct range 20.7-81.0
3. majority holds the false belief (Definitely true + Probably true > 50, don't-knows in the base): 5 of 45 rows
   consp_911_us_government: 0 of 5 countries
   consp_trump_russia_2016: 3 of 5 countries (GBR, MEX, SWE)
   consp_vaccine_harms_hidden: 1 of 5 countries (NGA)
   consp_secret_group_rules_world: 1 of 5 countries (ZAF)
   consp_warming_hoax: 0 of 5 countries
   consp_alien_contact_hidden: 0 of 5 countries
   consp_aids_created_on_purpose: 0 of 5 countries
   consp_holocaust_exaggerated: 0 of 5 countries
   consp_moon_landings_faked: 0 of 5 countries
   collapsed majority on the truth (false > 50): 30; no collapsed majority: 10
   single-option rule of the v1 track (one option > 50): {'no_majority': 33, 'Definitely false': 12}
   fewer than half answer false (pct_correct < 50): 15 rows
4. truth flags: {'documented_falsehood': 30, 'universal_negative': 10, 'contested_pending_decision': 5}; items with include_in_main false: ['consp_trump_russia_2016']
5. OSF microdata recomputation (unweighted, don't-knows in the base): 2020_Cross-National_clean.dta: 26416 rows, weight columns: none; 2020_Cross-National_Data.dta: 26416 rows, weight columns: none
   cells recomputed: 45 of 45; max |SimBench - OSF| = 0.0000 points
6. YouGov published weighted tables: 21 countries x 8 statements parsed from the PDF text layer (Holocaust statement not printed)
   n_country equals YouGov's unweighted base: 45 of 45 cells
   cells compared: 40 of 45 (200 values); |SimBench - YouGov weighted|: max 4.0, mean 0.75; values over 2 points: 15; cells with any value over 2 points: 11
   largest gaps (|diff|, country, item, option, SimBench, YouGov): [(4.0, 'CAN', 'consp_warming_hoax', 'Definitely false', 55.0, 51), (4.0, 'CAN', 'consp_aids_created_on_purpose', 'Definitely false', 52.0, 48), (3.6, 'SWE', 'consp_aids_created_on_purpose', 'Definitely false', 57.6, 54), (3.5, 'GBR', 'consp_trump_russia_2016', "Don't know", 21.5, 25), (3.3, 'POL', 'consp_vaccine_harms_hidden', "Don't know", 14.7, 18), (3.3, 'POL', 'consp_vaccine_harms_hidden', 'Definitely false', 31.3, 28), (2.6, 'POL', 'consp_trump_russia_2016', "Don't know", 29.4, 32), (2.6, 'SWE', 'consp_aids_created_on_purpose', 'Probably false', 23.4, 26)]
   pct_believe (true share) vs YouGov's definitely+probably true: max |diff| 2.8
```
