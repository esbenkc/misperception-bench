# Survey inventory

[V5 inventory](v5.csv) adds 14 studies. See [coverage and exclusions](v5.md).

[V4.1](../results/v4.1/README.md) adds four climate studies and excludes two derived questions. Open [the V4.1 inventory](v4.1.html) or [its CSV](v4.1.csv). The source tables below describe V4.

[Information to find](to-find.md) tracks outstanding ground truth research.

[studies.csv](studies.csv) has one row per study. The `human_ground_truth_metric` column identifies the survey statistic used to score public predictions. For YouGov, `mean` is the survey-weighted mean of respondents’ percentage estimates. The country/state count refers to distinct geographies with published estimates. The example question comes from the linked reference table. The 2022 YouGov study has national results only. Of 45 questions, 44 have a usable reference statistic. The separate reference file retains the human estimates and definition checks for those 44 questions. [See the archived source notes](https://github.com/tanya-bas/misperception-bench/tree/archive/data/v2/yougov_2022_group_shares).

## Question types

Each question has one type across all countries, groups and waves. The response format and scoring metric are separate.

- **Statistical belief** covers estimates of measured quantities, including comparisons and rankings based on statistics.
- **Factual knowledge** covers keyed answers about facts, rules and published rankings.
- **Second-order belief** covers estimates of what other people believe, support or intend.
- **Conspiracy belief** covers endorsement of conspiracy claims. Items scored for factual correctness remain factual knowledge.

## Output data types

Each row has one `output_data_type` describing what respondents were asked to give. The inventory lists every type used by each study. The human scoring metric and original response options remain separate.

| Output data type | Meaning |
|---|---|
| Percentage | A directly reported percent, including inflation rates |
| Count out of N | A count with a denominator of 10 or 100 recorded in `response_format`. Human estimates in `human_response_pct` already use the percentage scale. |
| Percentage allocation | Shares constrained to total 100% across categories |
| Number | An absolute amount or duration, including monetary amounts and years |
| Binary | Yes/no or true/false, with any uncertainty option preserved |
| Multiple choice | A named alternative, closest value or first choice. DHS linked items use the final choice. |
| Ranking | A full ordering. The four KCL items are [archived](exclusions/kcl_2026_rankings.csv). |
| Ordinal scale | Ordered judgments of accuracy, certainty or relative magnitude |
| Percentage bands | Selection from predefined percentage ranges |

## Download CSV

The single Download CSV button exports all active results as `survey-inventory.csv`, including all studies when search filters are active. Each row represents a displayed survey result. Expandable groups are flattened without duplicating summary rows. Study-specific columns remain blank where they do not apply. Use `human_response_pct` and `human_statistic` for the human result. Comparisons with measured attitudes use `survey_answer`. When `latest_status` is `study_recent`, the export repeats the study-period value, year and source in the recent fields. The raw source files remain unchanged.

## Comparing references

[YouGov reference pairs](references/yougov_2022_group_shares.csv) holds the supporting percentages, reference dates, source links and limitations by question. The inventory stays at one row per study. Wording combines YouGov’s question stem with the chart label. All numeric values are percentages on a 0–100 scale.

- **Ground truth refreshability** is recorded per question in `ground_truth_refreshable`. Use `true` if a newer measurement can answer the same question, even when no update has been found. Use `false` for a fixed event or reference period and leave the field blank for questions where factual ground truth is inapplicable.
- **Fieldwork** uses the closest comparable measurement to January 14–20, 2022. When fieldwork dates are unavailable, target the year before publication. A multiyear survey can span fieldwork. The eight remaining chart-only figures use YouGov’s publication year (2022) by convention. The archived ten also included marriage and foreign birth, now estimated using the 2021 American Community Survey.
- **Latest** uses the most recent comparable observation located by the review date. Some series have stopped. A blank means no suitable update was verified. The 2020 election has one fixed reference and is excluded from the latest coverage fraction. Coverage counts include proxies. Filter both match columns to `yes` for direct comparisons.
- **Comparability** takes priority over recency. The 2021 and 2025 ACS one-year tables use the same methods for 18 items. Age 18+ totals come from B01001 (subtract cells 3–6 and 27–30 from the total). For race and ethnicity subtract cells 3–6 and 18–21 in the corresponding B01001 series. B15001 sums the educational categories across ages and sexes. Income and homeownership measure households or occupied units. Each calculated rate includes its numerator and denominator in the notes. Reference years reflect measurement, including when reports were published later.
- Use `human_mean_pct`, the survey’s weighted average estimate, as the ground truth for scoring public-guess predictions. Use the fieldwork column to compare historical estimates with contemporaneous statistics. The latest column supports present-day factual evaluation. The original human estimates and the frozen v4 benchmark remain unchanged.

Run `python3 scripts/preview_studies.py --live` from the repository root to open the [live inventory](http://127.0.0.1:8764/). Select a study name to open its questions. Each row shows the human mean and both dated references with source links and expandable notes. The table checks the inventory and question files for updates every two seconds. Without `--live`, the command writes a standalone copy to `data/index.html`.

### Ground truth source types

The unified CSV records `fieldwork_source_type` and `latest_source_type` separately. These describe how the reference percentage was obtained. The match fields separately describe how closely its definition fits the question.

| Type | Meaning |
|---|---|
| Official statistic | A government agency directly reported the percentage. |
| Derived from official statistics | We calculated the percentage from government data, such as Census counts of US adults. |
| Survey estimate | A nongovernment survey measured the underlying share, such as a Gallup or Pew poll. |
| YouGov chart only | The reference comes from the original YouGov chart without a separately verified source. |

Missing references have a blank source type. Search by type in the question view to find matching rows in either period.

## Historical sources

The [archived source files](https://github.com/tanya-bas/misperception-bench/tree/c644bb04792a4ed4a0cb74c6ef7b02e2aacca167/data) include the original paired tables, transcription notes, validation checks and candidate studies.

For the existing benchmark use the [v4 inputs and supplement](../results/v4/dataset/README.md) or [pilot CSV](../results/v4/pilot.csv). The [v4 runner](../RUNNING.md) works directly from this release. Changes here leave the frozen benchmark unchanged.

## Reproducing earlier work

Historical tracks and the v4 rebuild read their source tables from local Git history at `7c45e6b`. That commit has the same survey files as the archive. The loader extracts the required tables to a temporary directory and removes them on exit. Use a full Git clone for these commands.

For the original extraction scripts, survey-specific instructions and validation workflows, use the [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive) in a separate checkout.

## KCL — Mistaken Britain

The [KCL table](references/kcl_mistaken_britain_2026.csv) contains 264 reported results for 71 question groups across eight substudies. Count distinct `question_id` values for question coverage. Wording variants and two derived measures count separately. The explorer shows UK results and any comparable London resident results together. It counts respondent geographies, while unit_id identifies the subject of the question. London residents are a subgroup of the UK sample. Of 71 questions, 14 have a London breakdown (10 medians and four shares correct). The population field identifies who answered.

Use `human_response_pct` together with `human_statistic`. For the five second-order items, `survey_answer` records the independently measured attitude or intention and the factual fields are empty. For the other 66, `fieldwork_answer` records KCL’s original key. Some sources appeared after fieldwork. The linked report pages document the figures and source notes identify underlying providers.

For the 2026 study, we use KCL’s original references and mark a separate latest comparison as N/A. Individual reference years vary. The 14 refreshable questions remain flagged for future reviews. The unified download includes every sample across substudies.

## Annenberg — Constitution Day Civics Survey

The [retained records](references/annenberg_civics.csv) cover 19 questions and 32 question–wave results in four substudies. Eight open-recall measures are excluded, leaving six waves in 2020–2024. The parallel 2022 phone and online samples count separately. Changes across survey modes may affect comparisons.

Expand a question to read the wording recorded for each wave, the sample and method, the human result and the answer key for that date. The summary uses the most recent fieldwork end date for that question. Geography counts refer to respondent locations. Additional demographic breakdowns do not increase the wave or geography counts.

The Annenberg source links point to survey results. Source notes identify the basis for the key. The archived numeric distribution uses percentage bands and the published mean. The 2025–26 Supreme Court comparison is a proxy because unanimity can include votes with fewer than nine participating justices. The 2023 study's original approximate answer remains separate.

## More in Common — Second-order beliefs

[Group estimates](references/moreincommon.csv) combines 15 statements from *Defusing the History Wars* (32 estimates) and 12 from *Promising Revelations* (19 estimates). Each row is one respondent group estimating the percentage of one target group agreeing with a statement. The mean estimate is the human prediction target. The target group’s measured share is a separate survey comparison. Factual ground truth is N/A. Both party-affiliation estimates are excluded.

The wave labels identify report series. Dates bound the surveys described in the reports and do not identify the exact fieldwork for each statement. History Wars prints the estimate stem and statements separately. Promising Revelations prints the statements but only paraphrases the estimation prompt, so the reconstructed prompts are flagged.

## Inflation Perceptions

The [45 survey results](references/inflation_perceived_2025.csv) cover one question about price changes over 12 months across 36 markets. Nine markets have a second survey. Keep each market and wave together. The summary gives ranges across the visible results, with no pooled average.

The common human metric is the median. The UK survey uses an interpolated median of response bands. The reference month is March for BIS, November for the three national surveys and December for the ECB. The ECB comparison uses HICP and the others use national CPI. The Bank of Japan row uses the [original November 2025 release](https://www.stat.go.jp/info/mail/pdf/20251219_no1820.pdf#page=1) of 2.9%. The historical benchmark retains the BIS figure of 2.75%.

## OECD/INFE — Financial Literacy

The inventory and unified CSV use the latest fieldwork per question and market (183 results). Italy has three older results from 2020 retained in the all-years file.

The [186 country results](references/oecd_infe.csv) cover four question groups in 48 markets across the 2020, 2021 CIS and 2023 releases. Only Czechia and Italy have verified eligible fieldwork in the archived 2020 extraction. Report dates and fieldwork dates are separate. The CIS fieldwork window is a report-level range with approximate sample sizes.

[Excluded OECD records](exclusions/oecd_infe_true_false.csv) preserve the three questions removed on 2026-12-20 because of their true/false format. Risk and return (47 markets), inflation definition (47) and diversification (46) account for 140 latest responses plus three older Italian responses. The file uses the same columns as the all-years CSV so the records can be restored by appending its data rows.

The human metric is the weighted percentage correct. The 39 compound-interest results score the five-year answer alone. The other three questions cover 48 markets each. The [combined scores](exclusions/oecd_infe_combined_interest.csv) from 2020 and 2021 required both the one-year and five-year answers. The archive retains all ten records, including the older Italian result already superseded by the 2023 release.

The `response_options` column lists the OECD English choices in order as a JSON array. Numeric answers have no choices. For combined interest items the list applies to the five-year balance only. The separate `volunteered_option` records the purchasing-power answer accepted only when volunteered. See [OECD questionnaire, pp. 31–32](https://www.oecd.org/content/dam/oecd/en/publications/reports/2022/03/oecd-infe-toolkit-for-measuring-financial-literacy-and-financial-inclusion-2022_54dba970/cbc4114f-en.pdf#page=31).

English prompts are templates. Four alternative items in Croatia and Yemen are marked as paraphrases from the [OECD 2022 toolkit](https://www.oecd.org/content/dam/oecd/en/publications/reports/2022/03/oecd-infe-toolkit-for-measuring-financial-literacy-and-financial-inclusion-2022_54dba970/cbc4114f-en.pdf#page=32). The survey link and table identify the human result. The reference link identifies the scoring key. Item-level response distributions are unavailable.

## ESRI — Immigration Misperceptions

[Seven Irish questions](references/esri_2025_ireland.csv) use 2025 fieldwork from the [2026 ESRI report](https://www.esri.ie/system/files/publications/RS225_1.pdf#page=8). Counts out of 100 are expressed as percentages. Means are weighted with the highest 5% of guesses removed. Sample sizes are pre-trim. Appendix II duplicates the inside-region wording for recent migrants and only prints the Ireland-born education variant. The two inferred questions are marked as reconstructed. All seven comparisons have definition limitations detailed in the CSV.

## Removed studies

[Exclusion log](exclusions/README.md) · [Study metadata](exclusions/studies.csv)

## Second-order belief studies

The human prediction target is the mean estimate (`human_response_pct`). The separate `survey_answer` describes the comparison group’s attitudes or stated intentions. Factual ground truth and its refreshability are inapplicable. Dates in `survey_year` refer to the comparison, while fieldwork dates refer to the estimation question. Check `wording_status` before treating any text as verbatim.

- [Sparkman](references/sparkman_2022_climate.csv) covers five national targets and two state targets. Geography describes the respondents. Estimates about the US can come from different states or political groups. State comparisons use modelled Yale estimates with an inferred 2020 vintage.
- [Bursztyn](references/bursztyn_2024_gender_norms.csv) asks two questions separately about men and women. Comparisons are sex-specific agreement shares.
- [Meta](references/meta_gender_equality_2020_2021.csv) preserves the raw average out of ten. The comparison uses online respondents in the country as a proxy for neighbours.
- [André](references/andre_2024_climate_wtp.csv) compares estimated willingness with self-reported willingness in the same sample.
- [Geiger](references/geiger_2025_pluralistic_ignorance.csv) has one question with five options per country. The estimates were gathered in 2022 and the comparison survey in 2020.

Run `python3 scripts/export_inventory.py /path/to/inventory.html` to create a standalone snapshot with the same single CSV download.

## Statistical beliefs by geography

The five source extracts below cover 15 question groups and 454 results. The main human score is a percentage. A missing newer comparison means we have not verified a later comparable observation. For these extracts, `study_recent` counts a 2024 study reference as recent without fabricating a second measurement. Source dates are measurement years, independent of the publication year.

| Extract | Study reference | Later comparison |
|---|---|---|
| [Causes of death](references/ipsos_perils_2020_causes_of_death_deck.csv) | WHO 2019 and six Hong Kong references. Five Hong Kong dates are unknown. Saudi Arabia lacks two questions. | WHO 2023 for 184 records, using the same cause codes and all-age denominator as in 2019. |
| [Ageing](references/ipsos_ageing_2025.csv) | UN WPP 2024 medium projection for 1 January 2025 | Same projection series for 1 January 2026. Calculate ages 0–18, 65+ and 75+ as shares of ages 0–100+, including both sexes. |
| [Perils of Perception](references/ipsos_perils_2024_report.csv) | World Bank migrant stock 2024, Pew 2020 and WID 2024 | The two 2024 references are recent enough. [Ipsos p. 20](https://www.ipsos.com/sites/default/files/ct/publication/documents/2025-01/ipsos-the-perils-of-perception-2024.pdf#page=20) prints rounded Muslim shares without measurement dates. The notes retain these alongside the numeric 2020 benchmarks. WID measures personal wealth and the question refers to households. |
| [Women in politics](references/burden_ono_2020.csv) | Congress and state legislature seats in 2019 | CAWP 2026 snapshot. Congress excludes non-voting delegates. Numerators and denominators appear in the notes. |
| [Immigration](references/eb_sp519_immigrant_share.csv) | Eurostat 1 January 2022, nearest to late 2021 fieldwork. | Eurostat 1 January 2025 for non-EU birthplace, using the same population denominator. |

For the five statistical belief extracts, `fieldwork_year` gives the study-period reference year. “Not known” means a value exists but its measurement year is undocumented. The survey dates are recorded separately. The inventory repeats the study value in Recent GT when `latest_status` is `study_recent` (accepted 2024 reference). “Missing” means no recent comparison is recorded.

## Gapminder, YouGov and DHS

- [Gapminder](references/gapminder_refugee_2023_report.csv) has eight three-option questions in seven countries. Scores use the share choosing the published answer in the [2023 report](https://drive.google.com/file/d/11n4zkqKf3i7bvdZYtizOxNgnrhAbkHCU/view), pages 9–17. Two questions mention an earlier number but ask for an absolute level. The [funding comparison](exclusions/gapminder_unhcr_funding.csv) uses relative choices and is excluded. The country ranking has no explicit reference year. Country sample sizes are unavailable.
- [YouGov–Cambridge](references/conspiracy_2020.csv) uses the public SimBench subset, five countries per statement. The human result is the unweighted share saying probably or definitely true, summed before rounding to one decimal using [unrounded responses](https://github.com/tanya-bas/misperception-bench/blob/archive/data/v2/conspiracy_2020/transcription/simbench_conspiracycorr_cells.csv). Factual GT is inapplicable for all eight statements. The percentage measures endorsement. No truth label is assigned.
- [DHS](references/dhs_knowledge_2020plus.csv) has 62 national results across 27 surveys. The population is women aged 15–49, ever-married women in Jordan. Dates have month precision and sample sizes are weighted bases. The [indicator API](https://api.dhsprogram.com/) supplies the results. The 806 regional records remain separate in the v4 supplement.
- Wording was checked against the English [DHS-7](https://dhsprogram.com/pubs/pdf/DHSQ7/DHS7-Womans-QRE-EN-17Dec2018-DHSQ7.pdf) and [DHS-8](https://dhsprogram.com/pubs/pdf/DHSQ8/DHS8_Womans_QRE_EN_14Feb2023_DHSQ8.pdf) model forms. Only the standard English model wording is used. Phase assignments are inferred. The fertility measure combines Q240–241 or Q241–242. Only respondents answering yes receive the second question. The key is an approximation used by DHS. Four surveys omit the Other share, which remains unreported.
- The HIV questions use yes, no and don't know. The API gives the share correct, with the complement combining all other outcomes. DHS-7 Q1010 follows the Q1009 routing check. DHS-8 Q1002 restricts some items to ages 15–24. Only the original three DHS-7 surveys supply all-women estimates for the healthy-looking person, condom and breastfeeding questions. No missing estimates were inferred.

## Eurobarometer knowledge surveys

[Science](references/eb516_volume_a.csv), [Antibiotics](references/eb522_volume_a.csv) and [EU Knowledge](references/eb104_volume_a.csv) cover 17 statements and 599 country results. Each row retains the English survey stem, statement, workbook and response shares. Share correct uses all respondents, including those who answered don’t know. The key applies at fieldwork. Similar antibiotic statements retain their survey-specific wording and results.
