# meta_yale_climate_2022_2023

Two fact items of the **Meta / Yale Climate Change Opinion Survey**, waves 2022 and 2023, per country: "is
climate change happening?" and "what causes it?". H is the weighted share of respondents per answer option, T is
the keyed option (IPCC AR6). Categorical track, v2 categorical schema with `unit_type`, `unit_id`, `unit_name`
(as `conspiracy_2020`) plus five extra columns described below. Built 2026-12-18.

**Sample warning.** Respondents are **Facebook monthly active users aged 18+**, surveyed on Facebook. Meta
weights the data to the demographics of each country's population, but the 2022 file's Readme says the data are
**not statistically representative** ("the sample was limited to monthly active Facebook users"). Every row says
this in `sample_note`.

| | |
|---|---|
| source_id / waves | `meta_yale_climate_2022_2023` / `ccos_2022`, `ccos_2023` |
| rows | 428 = 2 items x 2 waves x 107 countries and territories (the same 107 in both waves) |
| fieldwork | 2022-03-25 to 2022-04-14; 2023-08-03 to 2023-09-03 (wave level; no per-country dates published) |
| n_country | 2022: the sheet's "(Unweighted Base)" row, 291 (Bosnia and Herzegovina) to 3,732 (Germany). 2023: column `N`, rounded, 378 (Singapore) to 3,793 (India); meaning of `N` not documented, see Caveats |
| truth | "Yes" (happening); "Caused mostly by human activities" (cause). Source: IPCC AR6 WG1 SPM A.1 and A.1.3, opened and quoted |
| licence | CC0 (HDX: "Public Domain / No restrictions (CC0)") |

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | country x item x wave | 428 | `build.py` |
| `items.yaml` | item | 2 | `build.py` from its `ITEMS` table |
| `sources.csv` | file or page | 7 | hand-written; sha256 of every raw file |
| `unverified.csv` | cell group not built or fact not verified, with reason | 7 | hand-written |
| `transcription/ccos_2022_cells.csv` | cell of the two 2022 sheets as read (unrounded, with the Excel cell address; all 110 columns incl. the 3 groups) | 1,320 | `build.py` |
| `transcription/ccos_2023_cells.csv` | row of the 2023 CSV for `cc_hap` and `cc_cause` as read (with line number and `N`; all 110 units) | 1,089 | `build.py` |
| `data/raw/v3/meta_yale_climate_2022_2023/` | downloads, gitignored | 7 files | `sources.csv` |

Run: `/usr/bin/python3 -I data/v3/meta_yale_climate_2022_2023/build.py` (stdlib only; the xlsx files are read
with `zipfile` + `xml.etree`; sha256 of the three data files is asserted). Two runs give byte-identical output
(checked with `shasum` on all four generated files).

## Items

| item_id | 2022 sheet / 2023 variable | wording (verbatim) | options | keyed |
|---|---|---|---|---|
| `ccos_climate_change_happening` | `climate_happening` / `cc_hap` | "Climate change refers to the idea that the world's average temperature has been increasing over the past 150 years, will increase more in the future, and that the world's climate will change as a result. What do you think: Do you think that climate change is happening?" | Yes / No / Don't know | Yes |
| `ccos_climate_change_cause` | `climate_beliefs` / `cc_cause` | "Assuming climate change is happening, do you think it is…" | Caused mostly by human activities / Caused mostly by natural changes in the environment / Caused about equally by human activities and natural changes / Other / None of the above because climate change isn't happening | Caused mostly by human activities |

Wording is from the 2022 file's `Codebook` sheet (line breaks replaced by a space). `build.py` asserts that the
2021-2023 codebook's `All Questions` text for `cc_hap` and `cc_cause` is the same after whitespace and
apostrophe normalisation (the files mix `'` and `’`; option labels are stored with `'`), and that the response
levels match. The cause item was asked of all respondents (codebook `base` = "both"; same base as the first
item), not only of those who said "Yes".

## Columns

v1 categorical columns (`source_id ... source_page_or_sheet`), then `unit_type` (`country`), `unit_id` (ISO3),
`unit_name`, `truth_flag`, `sample_note`, and five source-specific columns:

* `pct_per_option` holds **all options including the non-response category** and sums to 100 (99.8 to 100.2
  after rounding to one decimal; the unrounded sum is asserted to be 100). The non-response label is the file's
  own: `Refused` in 2022, `No response` in 2023. The publisher keeps non-response in the base (Readme: percentages
  "are calculated based on all people who responded to a given question (even if their response was "Don't Know"
  or a person chose not to provide an answer)").
* `pct_dk`: the "Don't know" share for the happening item; empty for the cause item (no such option).
* `pct_no_response`: the `Refused` / `No response` share (max 2.6 / 4.3 for happening, 18.0 / 12.2 for cause).
* `pct_correct`: share on the keyed option, non-response in the base.
* `pct_near_miss`: cause item only, share answering "Caused about equally by human activities and natural
  changes". This option is **not** scored correct (see Truth).
* `public_majority_option`: v1 rule (one option above 50 percent of all respondents, else `no_majority`).
* `source_unit_label`: the unit name exactly as printed in the file (e.g. "North MAcedonia", "Congo Drc").
* `truth_reference_year` (2021) and `definition_match` (`yes`), as in the numeric track.
* `n_country`: see Caveats for 2023.

## Units

Both files have 110 units: 107 countries and territories and 3 pooled groups. `build.py` asserts that the 107
are the same in both waves. ISO3 comes from the 2023 file's alpha-2 `country_code` through a table in
`build.py`; 2022 labels are joined to those codes by name, with 8 explicit aliases (e.g. "Lao People's
Democratic Republic" = `la`, "Turkey" = `tr`).

* Territories with an ISO code, built as `country` and flagged in `sample_note`: Hong Kong (HKG), Taiwan (TWN),
  Puerto Rico (PRI).
* **Kosovo** has no ISO 3166-1 code. The file uses `xk`; the row uses `XKX` (user-assigned, World Bank / EU
  usage), flagged in `sample_note`.
* The 3 pooled groups (Asian & Pacific Islands; Caribbean / Other Caribbean; Sub-Saharan Africa / Other
  Sub-Saharan Africa) are **not built**: each pools many small countries, so it is neither a country nor a
  v2-style `group`. They are in `unverified.csv` and in the transcription files.

## Truth

Source opened: IPCC AR6 WG1 Summary for Policymakers (PDF, sha256 in `sources.csv`), read from the text layer.

* Happening, A.1 (p. 4): "It is unequivocal that human influence has warmed the atmosphere, ocean and land.
  Widespread and rapid changes in the atmosphere, ocean, cryosphere and biosphere have occurred."
* Cause, A.1.3 (p. 5): "The likely range of total human-caused global surface temperature increase from
  1850–1900 to 2010–2019 is 0.8°C to 1.3°C, with a best estimate of 1.07°C. [...] natural drivers changed
  global surface temperature by –0.1°C to +0.1°C". (In `truth_note` the dashes are written as hyphens.)

Decisions for the cause item: "Caused mostly by human activities" is the only keyed option. "Caused about
equally by human activities and natural changes" contradicts A.1.3 and is scored not correct; its share is kept
in `pct_near_miss` so an analysis can show both. "Other" and "None of the above because climate change isn't
happening" are not correct. `truth_flag = scientific_consensus` for both items.

Judgement call to know about: the happening question defines climate change as past warming **plus** future
warming and resulting change. The past part is an observed fact; the future part is a projection. "Yes" is keyed
on the observed part.

## Results at a glance (output of `build.py`)

```
pairs_categorical.csv: 428 rows, 107 units, 2 items, 2 waves
  ccos_climate_change_happening ccos_2022: n=107 pct_correct min 67.2 (LAO) median 86.8 max 96.1 (HUN); majority on truth in 107; max no-response 2.6
  ccos_climate_change_happening ccos_2023: n=107 pct_correct min 64.2 (HTI) median 84.2 max 93.5 (SLV); majority on truth in 107; max no-response 4.3
  ccos_climate_change_cause ccos_2022: n=107 pct_correct min 18.5 (IDN) median 41.8 max 65.3 (ESP); majority on truth in 26; max no-response 18.0
  ccos_climate_change_cause ccos_2023: n=107 pct_correct min 18.2 (HTI) median 39.1 max 61.3 (PRT); majority on truth in 16; max no-response 12.2
  2022 empty 'Refused' cells read as 0: 21 (all units incl. groups, both items)
  transcription cells: 2022 1320, 2023 1089
```

For the cause item the public majority is on the truth in 26 (2022) and 16 (2023) of 107 units; in one unit per
wave it is on "about equally"; the rest have no majority. The happening item has a majority on the truth
everywhere, so it carries little misperception signal by itself.

## Verification

No PDF transcription: all figures are machine-read. Checks done on 2026-12-18:

1. **Asserts in `build.py`**: sha256 of the three data files; 110 units per sheet/variable; 107 built units,
   identical across waves; 428 rows; no duplicate (wave, unit, item); ISO3 format and a 1:1 code table; every
   share in 0-100; unrounded option sum = 100 per unit (within 1e-6), rounded sum within 0.3; 2023 `pct` =
   100 x `prop` = 100 x `freq`/`N`; one `N` per unit and variable; option labels equal the codebook's.
2. **Second parser, all cells.** A separate script re-read every built option share from the raw files with a
   different reader: 2022 through `openpyxl` (1,070 of 1,070 cells equal after rounding; all 214 bases equal),
   2023 by plain line splitting of the CSV without the `csv` module (1,070 of 1,070). The script is not in the
   repo (it was a one-off check).
3. **Spot-check, 16 cells printed** (random, fixed seed), raw value against the built value:

| wave | unit | item | option | location in raw file | raw | built |
|---|---|---|---|---|---|---|
| ccos_2022 | TZA | cause | Other | climate_beliefs!CU5 | 6.02293779330579 | 6.0 |
| ccos_2022 | ARG | cause | Caused mostly by natural changes in the environment | climate_beliefs!E3 | 13.8117730007246 | 13.8 |
| ccos_2022 | HKG | happening | Yes | climate_happening!AS2 | 85.4489919908329 | 85.4 |
| ccos_2022 | MYS | cause | Caused mostly by natural changes in the environment | climate_beliefs!BL3 | 8.81124045545507 | 8.8 |
| ccos_2022 | NLD | cause | Caused about equally ... | climate_beliefs!BQ4 | 33.4544925073253 | 33.5 |
| ccos_2022 | BEL | cause | Caused about equally ... | climate_beliefs!L4 | 32.1094815305225 | 32.1 |
| ccos_2022 | TTO | happening | No | climate_happening!CW3 | 2.80038340309644 | 2.8 |
| ccos_2022 | NPL | cause | Caused about equally ... | climate_beliefs!BP4 | 27.1975664620022 | 27.2 |
| ccos_2023 | AZE | happening | No response | line 852 | 1.14383092594234 | 1.1 |
| ccos_2023 | LKA | happening | Don't know | line 606 | 4.68050303680633 | 4.7 |
| ccos_2023 | BGR | happening | No response | line 693 | 0.574532852584599 | 0.6 |
| ccos_2023 | NGA | happening | Don't know | line 959 | 15.9237335263235 | 15.9 |
| ccos_2023 | GRC | cause | Caused mostly by natural changes in the environment | line 1240 | 5.99081215728414 | 6.0 |
| ccos_2023 | MKD | cause | Caused mostly by natural changes in the environment | line 1282 | 12.7368391236762 | 12.7 |
| ccos_2023 | URY | cause | None of the above because climate change isn't happening | line 1435 | 1.05910168423488 | 1.1 |
| ccos_2023 | CAN | happening | No | line 787 | 10.8485889776191 | 10.8 |

4. **Lane-report value**: Albania 2022 "mostly human" 42.3 (lane 4) = cell B2 42.3276, built 42.3.
5. **Fieldwork dates** were read from two opened sources that agree: the HDX API record (resource descriptions)
   and the Yale publication pages ("Interview dates: March 25 – April 14, 2022"; "August 3 – September 3,
   2023"). The lane reports had them from search snippets only.

## Caveats

* **Not representative**: Facebook monthly active users 18+ (see top). Internet and Facebook reach differ a lot
  between the 107 units, so cross-country differences mix belief differences with sample-selection differences.
* **Empty "Refused" cells (2022)**: 21 cells in the `Refused` row of `climate_happening` are empty
  (none in `climate_beliefs`; groups included). They are read as 0; the other options of those units sum to 100, which the
  build asserts. In 2023 the "No response" row is absent for 11 units of `cc_hap` and is also set to 0 on the same
  check. These zeros are derived, not printed.
* **`n_country` in 2023** is the file's `N`, rounded. The 2023 file has no Readme and does not say whether `N`
  is the unweighted base. It is an integer for every unit except Brazil (1536.48), which `sample_note` records.
  The sum of `N` over the 110 units is 139,146.48; the Yale page reports 139,136 respondents and the codebook
  139,289. Treat 2023 `n_country` as approximate.
* **Rounding**: shares are rounded to one decimal; the unrounded values are in `transcription/`.
* **Wording across waves**: the question text is the same in both waves. Translations and the per-country
  survey language were not checked.
* **Overlap**: the lane reports say another climate source (Dechezleprêtre et al., NBER) has a similar
  human-cause item for about 20 countries. Not compared here.

## Not checked

* The Yale report PDFs (2022 and 2023) and their Appendix I (survey method, weighting targets, response rates,
  languages) were not opened; only the publication summary pages were.
* The built shares were not compared with the charts or tables printed in the Yale reports.
* The Meta methodology page linked in the Readme (dataforgood.fb.com) was not opened.
* The ISO3 table was written by hand from the file's alpha-2 codes; it is asserted to be 1:1 and three letters,
  but not checked against an external ISO list or the repo's `countries.csv`.
* The 2021 wave (31 countries) and the 2023 behaviours / weather companion files were not opened.
* No human has checked any cell; both readings were done by the same model session with two different parsers.
