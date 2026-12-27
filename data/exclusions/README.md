# Removed studies

V4.1 restores the four climate studies below with the [documented selection](../../results/v4.1/README.md). The older Meta/Yale wave and five full rankings remain excluded. [Two derived KCL questions](kcl_derived_v41.csv) were removed from V4.1 because their 11 estimates were calculated from other responses.

| Date | Study | Questions | Reason |
|---|---|---:|---|
| 2026-12-20 | [Douenne et al. — Inequality](douenne_2023_netherlands.csv) | 2 | Too few questions for this study to remain in the active inventory. |
| 2026-12-20 | Fetzer et al. — COVID-19 Beliefs | 4 | Excluded during review before inclusion in the rebuilt inventory. |
| 2026-12-20 | Moehring et al. — COVID-19 Vaccine Acceptance | 1 | Excluded alongside Fetzer during review of COVID-19 studies. |
| 2026-12-20 | [Ipsos — Homicide Trends](ipsos_homicide_2024.csv) | 1 | Change questions are hard to measure consistently across countries. |
| 2026-12-20 | Meta/Yale — Climate Change | 2 | Climate knowledge excluded during inventory review. |
| 2026-12-20 | UNICEF — Changing Childhood | 1 | Climate knowledge excluded during inventory review. |
| 2026-12-20 | Dechezleprêtre et al. — Climate Knowledge | 14 | Climate knowledge excluded during inventory review. |
| 2026-12-20 | EIB — Climate Knowledge | 10 | Climate knowledge excluded during inventory review. |

[Study metadata](studies.csv) retains the inventory entry for restoration.

## Douenne et al. — Inequality

[Two Dutch questions](douenne_2023_netherlands.csv) use the [paper’s English translations](https://wid.world/wp-content/uploads/2024/05/WorldInequalityLab_WP2024_15_Do-People-Distinguish-Income-from-Wealth-Inequality_Evidence-from-the-Netherlands_Final.pdf#page=37) and Table A.4 means for the separate income and wealth arms. The sample sizes describe treatment arms. The 2023 survey used earlier benchmarks. The wealth measure covers households and excludes pensions, while the question refers to individuals. A 2023 CBS household comparison is stored separately.

If reinstated, revisit the following research task.

- Douenne — Look for a newer individual top-decile income share after taxes and transfers. Check for individual wealth shares excluding pensions and updates to the 2023 CBS household comparison.

## Fetzer et al. — COVID-19 Beliefs

The [v4 dataset](../../results/v4/dataset/pairs.jsonl.gz) retains all 232 records. Filter by `source_id = fetzer_2020_covid_beliefs` to recover the four questions across 58 countries. The exclusion applies only to this source.

## Moehring et al. — COVID-19 Vaccine Acceptance

The [v4 dataset](../../results/v4/dataset/pairs.jsonl.gz) retains all 23 country results for one question. Filter by `source_id = moehring_2023_vaccine` to recover the estimates and same-survey comparisons.

## Ipsos — Homicide Trends

The [30 country records](ipsos_homicide_2024.csv) retain the survey responses, comparison rates, years and sources. Ten countries needed substitute dates for the 2000–2024 comparison. The scoring rule used a 10% threshold for higher or lower. If restored, check the dates, especially Thailand’s 2011 endpoint and the six other series ending before 2024.

## Climate knowledge

These four studies were excluded before conversion to the live inventory. The [v4 records](../../results/v4/dataset/pairs.jsonl.gz) retain the original fields, including question wording, response shares, scoring keys and sources. To recover a study, filter by its exact `source_id` below. Filter the [supplement](../../results/v4/dataset/supplement.jsonl.gz) separately to keep regional and previously excluded results distinct.

| Source ID | Countries | Runnable records | Supplementary records |
|---|---:|---:|---:|
| `meta_yale_climate_2022_2023` | 107 | 428 | 0 |
| `unicef_changing_childhood_2022_2023` | 55 | 55 | 21 |
| `climate_attitudes_nber30265` | 20 | 280 | 0 |
| `eib_climate_2023_knowledge` | 35 | 490 | 5,432 |

The 27 questions count the runnable records only. The supplement also retains EIB questions 9 and 13. Climate policy and belief studies that measure perceptions of other people remain in scope.

## Removed questions

| Date | Study | Question | Reason |
|---|---|---|---|
| 2026-12-20 | Eurobarometer 519 | [Legal versus irregular residence, 27 countries](eb_sp519_legal_status.csv) | Permit counts and detections cannot establish which population is larger. The non-EU-born share remains in the inventory. |
| 2026-12-20 | KCL — Mistaken Britain | [Historical trends, 15 questions and 45 results](kcl_2026_historical_trends.csv) | Change questions are hard to measure consistently across time periods and response scales. |
| 2026-12-20 | Gapminder — Refugees | [UNHCR funding in 1990 and 2022](gapminder_unhcr_funding.csv) | Choices measure relative change over time. All seven countries are retained here. |
| 2026-12-20 | OECD/INFE — Financial Literacy | [Jointly scored interest results](oecd_infe_combined_interest.csv) | The score required two correct answers. Nine active results and Italy’s superseded 2020 result are archived. The 39 independently scored compound-interest results remain active. |
| 2026-12-20 | KCL — Mistaken Britain | [Full rankings, 4 questions and 6 results](kcl_2026_rankings.csv) | The survey asked for a full ranking but only reported first-place shares. Seven separate first-choice questions remain active. |

The Gapminder file can be appended to the remaining eight questions. It retains the original options, response shares, keys and source references. The original v4 records remain unchanged.

The KCL archive covers five crime trends in England and Wales, six London crime trends, police staffing, London air quality, net migration and small boat crossings. All response variants, sources and answer keys are preserved.

## Reinstated studies

Eurobarometer 516, 522 and 104 returned to the [active inventory](../studies.csv) on 2026-12-20. All 17 statements retain separate true, false and don’t know shares. The human result is the share selecting the keyed answer among all respondents.
