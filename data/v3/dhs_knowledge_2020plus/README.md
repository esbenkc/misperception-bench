# dhs_knowledge_2020plus

Five knowledge items from the Demographic and Health Surveys (The DHS Program, ICF), read from the open DHS
Indicator Data API: when in the menstrual cycle a woman is most likely to become pregnant (seven-category
distribution, national), and four HIV facts (share answering correctly, national and sub-national). Surveys with
fieldwork ending in 2020 or later: **27 surveys in 26 countries** (Kenya has two) and **551 sub-national
region units**. Categorical track, same columns as `data/v2/conspiracy_2020` plus the extra columns listed
below. Built 2026-12-18.

**The public here is women aged 15-49, not all adults** (Jordan: ever-married women 15-49). Every row says so
in `sample_note`. All 26 countries are low- or middle-income.

| | |
|---|---|
| source_id / wave | `dhs_knowledge_2020plus` / the DHS `SurveyId` (e.g. `KE2022DHS`) |
| rows | 868 in `pairs_categorical.csv`: 62 national, 806 regional |
| units | 26 countries (27 surveys); 551 regions in 26 surveys (463 `region_set = primary`, 88 `other_level`) |
| fieldwork | 2019-06 to 2026-02 by survey, month precision (`transcription/surveys.csv`); all end in 2020 or later; India (2019-06 to 2021-04) and Mauritania (2019-11 to 2021-04) started in 2019 |
| n | `n_country` = the API's weighted denominator for the unit (women 15-49); `n_unweighted` where the API gives it |
| truth | the correct answer per item; medical facts with a WHO source for the four HIV items; the DHS-keyed answer (an approximation) for the fertile period |

## Items and rows

| item_id | API indicator | wording (model questionnaire) | truth | national | regional |
|---|---|---|---|---|---|
| `dhs_fertile_period` | `FP_KFTP_W_BEF/DUR/AFT/HLF/OTH/NON/DKN` | DHS-8 Q241 + Q242: "From one menstrual period to the next, are there certain days when a woman is more likely to become pregnant?" / "Is this time just before her period begins, during her period, right after her period has ended, or halfway between two periods?" | Halfway between two periods | 27 | 0 |
| `dhs_hiv_mtct_medicines` | `HA_KMTC_W_DRG` | DHS-8 Q1009: "Are there any special medicines that a doctor or a nurse can give to a woman infected with HIV to reduce the risk of transmission to the baby?" (DHS-7 Q1010: "special drugs") | Yes | 26 | 551 |
| `dhs_hiv_healthy_looking_person` | `HA_CKNA_W_HLT` | DHS-7 Q1007: "Is it possible for a healthy-looking person to have HIV?" | Yes | 3 | 85 |
| `dhs_hiv_condom_reduces_risk` | `HA_KHVP_W_CND` | DHS-7 Q1004: "Can people reduce their chance of getting HIV by using a condom every time they have sex?" | Yes | 3 | 85 |
| `dhs_hiv_mtct_breastfeeding` | `HA_KMTC_W_BRF` | DHS-7 Q1008 c): "Can HIV be transmitted from a mother to her baby: [...] By breastfeeding?" | Yes | 3 | 85 |

The last three items exist for India 2019-21, Madagascar 2021 and Mauritania 2019-21 only (DHS-8 asks these
questions of ages 15-24 only, so the API has no all-women value for later surveys). Kenya 2025 has the
fertile-period item only. No composite indicator is used.

Result at a glance (not an analysis): the correct fertile-period answer is given by 5.8% (Mozambique 2022-23) to
47.5% (Madagascar 2021) of women, median 25.3%; no option has a majority in any survey. `dhs_hiv_mtct_medicines`
ranges from 7.3% to 95.1% over all 577 units.

## Files

| File | One row per | Rows | Built by |
|---|---|---|---|
| `pairs_categorical.csv` | unit x item (x survey) | 868 | `build.py` |
| `items.yaml` | item | 5 | `build.py` from its `ITEMS` table |
| `sources.csv` | raw file | 14 | hand-written; sha256 of every raw file |
| `unverified.csv` | thing not built or not verified, with reason | 8 | hand-written |
| `transcription/api_cells.csv` | API value used (survey x unit x indicator) | 1,026 | `build.py` |
| `transcription/surveys.csv` | survey: fieldwork, universe, ages, inferred questionnaire phase | 27 | `build.py` |
| `transcription/region_level_check.csv` | survey: region levels and whether the primary regions sum to the national n | 26 | `build.py` |
| `transcription/second_download_check.csv` | comparison with a second, independent download | 3 | `build.py` |
| `transcription/cells_not_built.csv` | API cell left out (breastfeeding item, DHS-8 surveys) | 38 | `build.py` |
| `data/raw/v3/dhs_knowledge_2020plus/` | downloads, gitignored | 14 files | `sources.csv` |

Run: `/usr/bin/python3 -I data/v3/dhs_knowledge_2020plus/build.py` (standard library only; checks the sha256 of
the four API dumps it builds from). Run twice on 2026-12-18: all seven output files byte-identical.

## Columns

The 24 shared columns (`source_id ... sample_note`, as `conspiracy_2020` without `pct_believe` and
`public_majority_collapsed`), then:

* `truth_answer_text`: the correct answer in words ("Yes", "Halfway between two periods"), as `oecd_infe_2023`.
* `n_unweighted`: the API's unweighted denominator (blank where the API gives none: 237 of the 806 regional rows and some national HIV rows).
* `questionnaire_phase`: `DHS-7` or `DHS-8`, **inferred** (see Caveats); selects the wording variant.
* `dhs_indicator_id`, `dhs_data_id`, `dhs_region_id`, `dhs_characteristic_label`: keys back to the API record
  (for the fertile-period row `dhs_data_id` is the record of the "halfway" share).
* `dhs_level_rank`, `region_set`: see Units.

Conventions:

* Fertile period: `pct_per_option` holds all seven categories including "Don't know" and sums to 99.9-100.1
  (rounding); `pct_dk` repeats the don't-know share; `pct_correct` = "Halfway between two periods" and is
  asserted equal to DHS's own indicator `FP_KFPC_W_CKF`. "No specific time" means the woman said there are no
  certain days (Q241 = no). Option labels follow the questionnaire and the Guide to DHS Statistics; the API's
  short labels differ ("middle of the cycle", "at any time"). Four surveys (DR Congo, Mali, Mozambique,
  Timor-Leste) have no "Other" share in the API; the option is left out of their JSON and `sample_note` says so.
* HIV items: `options` = `["correct", "not_correct"]` as in `oecd_infe_2023`; `not_correct` = 100 - correct and
  mixes "no", "don't know" and women who never heard of HIV (the API does not split them), so `pct_dk` is blank.
  The base is all women interviewed, not only those who heard of HIV.
* `public_majority_option`: the v1 rule (one option above 50 percent, else `no_majority`).
* `fieldwork_start` / `fieldwork_end`: as the API gives them, i.e. the first day of the start and end month.
* `truth_flag`: `medical_fact` (HIV items) or `survey_keyed_approximation` (fertile period).

## Units

* `country` / ISO3 / the API's country name (e.g. "Congo Democratic Republic"). ISO3 from the API's countries
  endpoint.
* `region` / `<ISO3>:<DHS CharacteristicId>` / the API's region label with the leading ".." removed (the raw
  label is in `dhs_characteristic_label`). `country_iso3` / `country_name` give the parent. Unit ids are unique
  within a survey; Kenya's regions exist for 2022 only.
* **Overlapping levels.** The API returns several region levels for many surveys (Nigeria: 6 zones and 37
  states; Kenya: 47 counties and 7 former provinces; India: states plus four "X including Y" groups; Jordan:
  12 governorates and 3 regions; Nepal: 7 provinces and 3 ecological zones). All are kept. `dhs_level_rank` is
  the API's `LevelRank` (1, 2 or blank; its meaning differs by survey). `region_set = primary` marks the level
  with the most units in that survey, `other_level` the rest. Seven units were moved to `other_level` by hand
  because they overlap a unit of the same rank (`OVERLAP_OVERRIDE` in `build.py`): Timor-Leste "Dili" and
  "Atauro" (inside "Dili including Atauro"), India "Jammu, Kashmir & Ladakh" (its two parts are kept), and the
  City parts of Lilongwe, Blantyre and Zomba in Malawi (the whole districts are kept). After this the weighted
  n of the primary regions sums to the national n in all 26 surveys (ratio 1.000; asserted within 0.5%;
  `transcription/region_level_check.csv`). **Use `region_set = primary` for one non-overlapping set per
  survey**: 463 units, from 5 (Rwanda, Tajikistan) to 47 (Kenya).
* 44 region rows have a weighted base under 100 (28 are small Indian states and union territories; the
  smallest is Lakshadweep, n = 6). They are kept and flagged "small base" in `sample_note`.

## Provenance and licence

* **Data.** `https://api.dhsprogram.com/rest/dhs/data` with 16 indicator ids, `surveyYearStart=2020`,
  `breakdown=national` and `subnational` (exact URLs in `sources.csv`). The two JSON dumps were fetched by the
  data-hunt run on 2026-12-18 (250 and 841 records; 12 of the 16 ids returned data). Every record has
  `Precision = 1` and `IsPreferred = 1`. Survey metadata (fieldwork, universe) and ISO3 codes come from the
  API's `surveys` and `countries` endpoints, fetched for this build.
* **Wording.** DHS-8 Model Woman's Questionnaire (English, 14 Feb 2023): Q241-Q242 on p. W-9, Q1009 on p. W-62.
  DHS-7 Model Woman's Questionnaire (English, 17 Dec 2018): Q240-Q241 on p. W-10, Q1004, Q1007, Q1008, Q1010 on
  p. W-66. Both PDFs were opened and the text read from the text layer (pdfplumber).
* **Licence.** The API serves aggregated indicators without a key; DHS asks for attribution to The DHS Program.
  The API terms page was not re-read in this build. No microdata are used.

## Truth

| item | truth | source (opened 2026-12-18, saved in raw) | definition match |
|---|---|---|---|
| fertile period | Halfway between two periods | Guide to DHS Statistics: "Correct knowledge of fertile period is defined as 'halfway between two menstrual periods'"; ACOG FAQ: "In an average menstrual cycle of 28 days, ovulation occurs about 14 days before the start of the next menstrual period", pregnancy possible "from 5 days before ovulation until 1 day after ovulation" | approximate: true for an average cycle; with short or irregular cycles "right after her period has ended" can also be right. Flag for a decision on `include_in_main` |
| special medicines (MTCT) | Yes | WHO, Mother-to-child transmission of HIV: "In 2019, 85% of women and girls globally had access to antiretroviral therapy (ART) to prevent mother-to-child transmission" | yes |
| healthy-looking person | Yes | WHO fact sheet HIV and AIDS: "In the first few weeks after being infected people may not experience symptoms"; "many are unaware of their status until the later stages" | yes |
| condom | Yes | WHO fact sheet: "The risk of HIV infection can be reduced by: using a male or female condom during sex" | yes |
| breastfeeding | Yes | WHO MTCT page: transmission "during pregnancy, labour, delivery or breastfeeding ranges from 15% to 45%" without intervention | yes |

The truth does not vary by country or year, so there is no reference year.

## Verification (no PDF transcription: the figures are machine-read from the API)

1. **Second independent download.** Both queries were fetched again in CSV format in separate API calls for
   this build. All 250 national and all 841 sub-national records are identical to the JSON dumps on value,
   survey, indicator, characteristic id and weighted denominator. A third copy (the lane-3 national CSV, another
   indicator list) shares 218 records, all identical. `build.py` asserts zero differences.
2. **Internal consistency.** The seven fertile-period shares sum to 99.9-100.1 in all 27 surveys; the "halfway"
   share equals DHS's separate `FP_KFPC_W_CKF` indicator in all 27; primary regions sum to the national n in
   all 26 surveys.
3. **Asserts in `build.py`.** Record counts (250, 841), rows per item and unit type, 868 rows, 26 countries, 551
   region units, no duplicate (survey, unit, item), one name per unit id, values 0-100, ISO3 format, fieldwork
   end in 2020 or later, truth option among the options.
4. **Spot-check, 14 random cells of `pairs_categorical.csv` against the raw JSON record with the same DataId**
   (seed 18, all agree):

| survey | unit | item | pct_correct | n | raw record |
|---|---|---|---|---|---|
| IA2020DHS | IND:413027 Gujarat | dhs_hiv_mtct_medicines | 51.4 | 5024 | India, Gujarat, HA_KMTC_W_DRG, 51.4, 5024 |
| ET2024DHS | ETH:406022 South West Ethiopia | dhs_hiv_mtct_medicines | 41.8 | 654 | Ethiopia, ..South West Ethiopia, HA_KMTC_W_DRG, 41.8, 654 |
| MR2020DHS | MRT Mauritania | dhs_hiv_healthy_looking_person | 44.4 | 15714 | Mauritania, Total 15-49, HA_CKNA_W_HLT, 44.4, 15714 |
| NG2024DHS | NGA:433052 Lagos | dhs_hiv_mtct_medicines | 62.1 | 1586 | Nigeria, ..Lagos, HA_KMTC_W_DRG, 62.1, 1586 |
| MD2021DHS | MDG:426026 Antsiranana | dhs_hiv_mtct_medicines | 29.1 | 1600 | Madagascar, Antsiranana, HA_KMTC_W_DRG, 29.1, 1600 |
| KE2022DHS | KEN:416044 Murang'a | dhs_hiv_mtct_medicines | 83.9 | 339 | Kenya, ..Murang'a, HA_KMTC_W_DRG, 83.9, 339 |
| JO2023DHS | JOR:415002 Amman | dhs_hiv_mtct_medicines | 14.6 | 5746 | Jordan, ..Amman, HA_KMTC_W_DRG, 14.6, 5746 |
| PH2022DHS | PHL:439020 Caraga | dhs_hiv_mtct_medicines | 45.7 | 636 | Philippines, ..Caraga, HA_KMTC_W_DRG, 45.7, 636 |
| IA2020DHS | IND:413050 Jammu & Kashmir | dhs_hiv_healthy_looking_person | 72.6 | 962 | India, ..Jammu & Kashmir, HA_CKNA_W_HLT, 72.6, 962 |
| RW2025DHS | RWA:442003 West | dhs_hiv_mtct_medicines | 92.6 | 2949 | Rwanda, West, HA_KMTC_W_DRG, 92.6, 2949 |
| IA2020DHS | IND:413029 Andhra Pradesh including Telangana | dhs_hiv_mtct_medicines | 64.1 | 7213 | India, Andhra Pradesh including Telangana, HA_KMTC_W_DRG, 64.1, 7213 |
| PH2022DHS | PHL:439010 Visayas | dhs_hiv_mtct_medicines | 56.9 | 4916 | Philippines, Visayas, HA_KMTC_W_DRG, 56.9, 4916 |
| KH2021DHS | KHM:417032 Pailin | dhs_hiv_mtct_medicines | 64.7 | 96 | Cambodia, ..Pailin, HA_KMTC_W_DRG, 64.7, 96 |
| NG2024DHS | NGA:433066 Rivers | dhs_hiv_mtct_medicines | 63.1 | 1333 | Nigeria, ..Rivers, HA_KMTC_W_DRG, 63.1, 1333 |

   Also read by eye from the raw JSON: Angola 2023-24 fertile period (4.1 / 2.3 / 35.7 / 18.6 / 0.1 / 10.6 /
   28.7, n 14,717) and the national fertile-period rows of India, Jordan, Kenya 2025 and Mali.

## Caveats

* **Population.** Women 15-49 in a household sample survey with interviewer-administered questions; Jordan
  interviews ever-married women only. Men's indicators exist in the API but are not in this folder.
* **Not checked against the survey reports.** No DHS final report was opened. The API is DHS's own database,
  so a report check would test the API, not this build.
* **Questionnaire phase is inferred.** India 2019-21, Mauritania 2019-21 and Madagascar 2021 are treated as
  DHS-7 (they report the HIV items for all women 15-49), the other 24 surveys as DHS-8. The wording is the
  English model text; the translated country questionnaires were not opened. India's NFHS-5 has its own
  questionnaire. The DHS-7 and DHS-8 wordings of the two shared items differ by one word ("drugs" /
  "medicines") or not at all.
* **Filter difference.** In DHS-7 the special-drugs question is asked only of women who said HIV can pass from
  mother to baby by at least one route; in DHS-8 of all women who heard of HIV. The indicator's base is all
  women in both, but the two phases are not strictly comparable.
* **Subsamples.** In India the HIV items have a base of 108,014 women against 724,115 for the fertile-period
  item (a subsample; `sample_note` records it). In Kenya 2022 both items have a base of 16,716 against 32,156
  women interviewed per the surveys endpoint. The reason was not looked up in the reports.
* **Fieldwork before 2020.** India and Mauritania started in 2019; both ended in April 2021 and are kept under
  the "fieldwork ended in 2020 or later" reading of the rule. Drop `IA2020DHS` and `MR2020DHS` for a strict
  "started in 2020" rule (that also removes two of the three surveys with the DHS-7-only items).
* **Not built** (`unverified.csv`): the breastfeeding item for Jordan, Nepal and Zambia (3 national + 35
  regional cells; question not in the DHS-8 model questionnaire), men's indicators, regional fertile-period
  values (not in the API).
