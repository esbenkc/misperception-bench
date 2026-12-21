# data/v3: new source extractions (2026-12-18)

See [the run guide](READINESS.md) for the 36 new question groups and the country-level filters.

The original extraction contains thirteen source folders. These tables remain separate from
`data/pairs.csv`, `data/pairs_categorical.csv` or the v2 tracks. The columns start with the v2 core columns in the
same order; extra columns per source come after them.

Raw downloads are in `data/raw/v3/<source>/` (git-ignored, about 560 MB). Each `build.py` reads only the saved raw
files and the `transcription/` files and rewrites the CSVs.

Check everything: `python3 data/v3/validate.py` (duplicate keys, numeric values, truth option among the options,
option shares that sum to about 100, fieldwork year, missing files).

## Numeric track (`pairs.csv`): 1,102 rows

| Source | Rows | Items | Units | Truth | Sample |
|---|---|---|---|---|---|
| `bursztyn_2024_gender_norms` | 240 | 4 | 60 countries | same survey (second-order) | Gallup World Poll, representative |
| `meta_gender_equality_2020_2021` | 452 | 4 | 125 countries | same survey (second-order) | NOT representative (Facebook users) |
| `fetzer_2020_covid_beliefs` | 232 | 4 | 58 countries | same survey (second-order) | NOT representative (snowball) |
| `geiger_2025_pluralistic_ignorance` | 55 | 5 | 11 countries | YouGov Globalism 2020 (external survey) | NOT a probability sample (access panel) |
| `ipsos_ageing_2025` | 96 | 3 | 32 countries | UN WPP 2024 | online adults 16-74 |
| `eb_sp519_immigrant_share` | 27 | 1 | 27 EU countries | Eurostat | probability sample |

## Categorical track (`pairs_categorical.csv`): 7,418 rows

| Source | Rows | Items | Units | Sample |
|---|---|---|---|---|
| `eib_climate_2023_knowledge` | 5,922 | 21 | 35 countries plus regions | online quota |
| `dhs_knowledge_2020plus` | 868 | 5 | 26 countries plus regions (62 country rows) | DHS, women 15-49 |
| `meta_yale_climate_2022_2023` | 428 | 2 | 107 countries | NOT representative (Facebook users) |
| `unicef_changing_childhood_2022_2023` | 76 | 2 | 55 countries | Gallup; 2021 wave is two age cohorts only |
| `oecd_infe_cis_2021` | 56 | 7 | 8 countries | about 1,000 per country |
| `eb_sp519_immigrant_share` | 54 | 2 | 27 EU countries | probability sample |
| `oecd_infe_2020` | 14 | 7 | 2 countries | national adult samples |

## Read this before you use the rows

* **Most numeric rows are second-order beliefs** (what share of people in my country agree), with the truth taken
  from the same survey (924 rows). Geiger uses an earlier external survey (55 rows). Ipsos ageing and
  EB 519 use official population statistics (123 rows). See [the readiness audit](READINESS.md).
* **Four sources are not nationally representative** (see the tables). The `sample_note` column says so per row.
  They need a methodology decision before they go into a headline number.
* **Sub-national rows:** EIB and DHS have region rows (`unit_type = region`). Filter on `unit_type = country` for
  country-level analysis.
* **Fieldwork before 2020:** DHS India (2019-06 to 2021-04) and Mauritania (2019-11 to 2021-04) started in 2019.
* **Don't know:** in DHS (fertile period), Meta/Yale and EB 519 the non-response share is one of the options in
  `pct_per_option` and is repeated in `pct_dk`. Do not add them.
* **Not checked by a second reader.** Each folder was built by one extraction pass. Rows the pass could not verify
  are in that folder's `unverified.csv` and are not in the pairs files.
* **Documentation is uneven.** Six folders have no `README.md` yet (bursztyn, fetzer, geiger, meta_gender, eb_sp519,
  eib); their method notes are in the `build.py` docstring and in the `definition_note` / `truth_note` columns.
  Four of them (bursztyn, fetzer, geiger, meta_gender) also have no `sources.csv`.

## Checked, no rows

* `dechezlepretre_climate_knowledge`: already in the v1 categorical track (`climate_attitudes_nber30265`, 280
  rows). The folder holds the check and the reasons. Its `build.py` needs `pdfplumber`.

## Reproducibility (2026-12-18)

Every `build.py` except the one above was run again from the saved raw files. All 12 rewrote byte-identical outputs.

## Started, not in this folder

Raw files were downloaded but no rows were built for: CES 2022 (party control), WVS-7 Q91-Q93, and six more
Eurobarometer surveys (FL525, FL528/FL485, FL535/FL588, SP557, SP563, Standard EB EU knowledge, EP QA13).
