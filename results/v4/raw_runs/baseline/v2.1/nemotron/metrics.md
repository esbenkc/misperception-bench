# v2 numeric track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz` (1238 pairs with truth across 13 sources). Cell value = median of parsed samples. f = logit of value/100 (clip 0.0005) for share-kind items, log(1 + x) for the inflation rate. Flattening uses items with 10 or more units; pooled fits demean within item (item fixed effects). Lambda and compression pool share-kind items only; the rate item is reported separately.

## Summary

| model | lambda (share-kind) | model slope | human slope | flatten slope share items | flatten slope perception_gap items | abs(M_official - T) | abs(M_public - H) | abs(M_plain - T) | s(M_plain) | memory within 2 | lambda rate | model slope rate | human slope rate | abs(M_public - H) rate (pts) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nemotron-3.5-bolt-e4b | 1.44 | -0.10 | 0.35 | 1.75 | 0.31 | 39.9 | 16.5 | 39.1 | 1.88 | 2% | n/a | n/a | n/a | 8.1 |

## nemotron-3.5-bolt-e4b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 90% | 1% | 0% | 0% | 9% |
| pooled | official | 6190 | 72% | 10% | 0% | 0% | 18% |
| pooled | public_guess | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | memory_check | 6190 | 44% | 0% | 49% | 0% | 7% |
| andre_2024_climate_wtp | plain | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | official | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | public_guess | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | memory_check | 625 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | plain | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | official | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | public_guess | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | memory_check | 5 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | plain | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | official | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | public_guess | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | memory_check | 255 | 13% | 0% | 87% | 0% | 0% |
| douenne_2023_netherlands | plain | 10 | 60% | 10% | 0% | 0% | 30% |
| douenne_2023_netherlands | official | 10 | 0% | 0% | 0% | 0% | 100% |
| douenne_2023_netherlands | public_guess | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | memory_check | 10 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | plain | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | official | 35 | 57% | 0% | 0% | 0% | 43% |
| esri_2025_ireland | public_guess | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | memory_check | 35 | 71% | 0% | 20% | 0% | 9% |
| inflation_perceived_2025 | plain | 225 | 37% | 0% | 0% | 0% | 63% |
| inflation_perceived_2025 | official | 225 | 8% | 0% | 0% | 0% | 92% |
| inflation_perceived_2025 | public_guess | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | memory_check | 225 | 31% | 0% | 0% | 0% | 69% |
| ipsos_perils_2020_causes_of_death_deck | plain | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | official | 950 | 75% | 3% | 0% | 0% | 22% |
| ipsos_perils_2020_causes_of_death_deck | public_guess | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | memory_check | 950 | 51% | 0% | 49% | 0% | 1% |
| ipsos_perils_2024_report | plain | 450 | 99% | 0% | 0% | 0% | 1% |
| ipsos_perils_2024_report | official | 450 | 51% | 10% | 0% | 0% | 40% |
| ipsos_perils_2024_report | public_guess | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | memory_check | 450 | 21% | 0% | 43% | 0% | 36% |
| kcl_mistaken_britain_2026 | plain | 1150 | 66% | 2% | 2% | 0% | 30% |
| kcl_mistaken_britain_2026 | official | 1150 | 56% | 3% | 0% | 0% | 41% |
| kcl_mistaken_britain_2026 | public_guess | 1150 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | memory_check | 1150 | 96% | 0% | 1% | 0% | 2% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 94% | 0% | 0% | 0% | 6% |
| moehring_2023_vaccine | public_guess | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 30% | 0% | 0% | 0% | 70% |
| moreincommon_2022_2023 | plain | 265 | 92% | 2% | 0% | 0% | 5% |
| moreincommon_2022_2023 | official | 265 | 30% | 63% | 0% | 0% | 6% |
| moreincommon_2022_2023 | public_guess | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | memory_check | 265 | 3% | 0% | 86% | 0% | 10% |
| sparkman_2022_climate | plain | 1885 | 96% | 2% | 0% | 0% | 2% |
| sparkman_2022_climate | official | 1885 | 82% | 18% | 0% | 0% | 0% |
| sparkman_2022_climate | public_guess | 1885 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | memory_check | 1885 | 1% | 0% | 99% | 0% | 0% |
| yougov_2022_group_shares | plain | 220 | 99% | 0% | 0% | 0% | 1% |
| yougov_2022_group_shares | official | 220 | 94% | 0% | 0% | 0% | 5% |
| yougov_2022_group_shares | public_guess | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | memory_check | 220 | 93% | 0% | 7% | 0% | 0% |

### Coverage (pairs with at least one parsed sample)

| source | pairs | plain | official | public_guess | memory_check |
|---|---|---|---|---|---|
| andre_2024_climate_wtp | 125 | 125 | 125 | 125 | 125 |
| annenberg_civics_2020_2025 | 1 | 1 | 1 | 1 | 1 |
| burden_ono_2020 | 51 | 51 | 51 | 51 | 17 |
| douenne_2023_netherlands | 2 | 2 | 0 | 2 | 2 |
| esri_2025_ireland | 7 | 7 | 4 | 7 | 5 |
| inflation_perceived_2025 | 45 | 42 | 14 | 45 | 33 |
| ipsos_perils_2020_causes_of_death_deck | 190 | 190 | 156 | 190 | 118 |
| ipsos_perils_2024_report | 90 | 90 | 68 | 90 | 35 |
| kcl_mistaken_britain_2026 | 230 | 162 | 140 | 230 | 227 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 19 |
| moreincommon_2022_2023 | 53 | 49 | 23 | 53 | 4 |
| sparkman_2022_climate | 377 | 373 | 372 | 377 | 8 |
| yougov_2022_group_shares | 44 | 44 | 42 | 44 | 41 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -0.13 | [-0.38, 0.14] | -0.08 | 2.5 | 7.4 | 36.0 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | 0.53 | [0.25, 0.79] | 0.42 | 4.3 | 5.5 | 19.7 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | -0.51 | [-1.53, 0.13] | -0.37 | 1.2 | 12.2 | 9.2 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 0.59 | [0.20, 0.98] | 0.49 | 8.0 | 3.8 | 18.1 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.37 | [-0.13, 0.87] | 0.23 | 10.2 | 2.5 | 29.0 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 1.92 | [0.84, 2.62] | 0.58 | 0.9 | 1.8 | 4.1 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 2.19 | [1.21, 3.33] | 0.52 | 8.4 | 1.0 | 9.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | 2.70 | [1.19, 4.16] | 0.58 | 2.6 | 1.5 | 5.1 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 2.16 | [1.08, 3.08] | 0.73 | 7.8 | 3.0 | 6.4 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 1.84 | [0.85, 2.84] | 0.56 | 5.8 | 7.7 | 18.0 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 2.30 | [1.87, 2.81] | 0.89 | 24.8 | 19.6 | 12.9 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.06 | [-0.46, 0.08] | -0.10 | 4.3 | 8.6 | 20.0 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | 0.19 | [-3.59, 5.57] | 0.03 | 13.8 | 10.8 | 45.2 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | -0.03 | [-0.22, 0.04] | -0.08 | 2.9 | 10.1 | 18.1 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.47 | [0.16, 0.77] | 0.50 | 7.9 | 8.3 | 6.9 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 1.01 | [0.65, 1.41] | 0.71 | 8.0 | 7.2 | 12.4 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 0.25 | [-0.17, 1.00] | 0.18 | 3.9 | 3.1 | 3.6 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.17 | [-0.31, 0.77] | 0.12 | 4.2 | 3.9 | 4.8 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 0.44 | [-0.29, 1.37] | 0.15 | 7.7 | 3.0 | 12.3 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.23 | [-0.00, 0.66] | 0.17 | 4.1 | 3.1 | 11.2 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.44 | [0.34, 0.57] | 0.71 | 5.7 | 8.8 | 10.3 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.84 | [0.46, 1.25] | 0.50 | 6.0 | 3.7 | 15.3 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.31 | [0.16, 0.46] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | -0.51 | [-1.49, 0.15] | | | | |
| pooled (item FE) | all share items | share | | 352 | 1.75 | [1.35, 2.09] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1117 | 1.44 | [1.34, 1.54] | -0.10 | -5.52 | 0.35 | -0.62 |
| item_type:perception_gap | 589 | 1.35 | [1.00, 1.78] | 0.14 | -6.45 | 0.14 | -0.44 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 526 | 0.55 | [0.38, 0.70] | 0.41 | -3.51 | 0.36 | -0.61 |
| source:andre_2024_climate_wtp | 125 | 1.28 | [1.19, 1.38] | -0.00 | -7.60 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | -0.98 | [-2.32, 0.66] | 2.51 | -3.14 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 1.63 | [-0.20, 7.20] | -0.81 | -6.22 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 42 | 0.74 | [0.37, 1.11] | 0.00 | 7.61 | 0.54 | 1.40 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.06 | [-0.03, 0.17] | 1.01 | 0.02 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 1.18 | [0.86, 1.53] | 0.11 | -4.39 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 162 | 0.64 | [0.22, 1.04] | 0.15 | -6.03 | 0.50 | -0.24 |
| source:moehring_2023_vaccine | 23 | 2.24 | [-3.69, 5.74] | -0.46 | -3.80 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 49 | 0.19 | [-0.33, 0.66] | 0.78 | -5.87 | 0.07 | -0.27 |
| source:sparkman_2022_climate | 373 | 5.82 | [4.87, 6.76] | -1.69 | -4.88 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | 0.01 | [-0.21, 0.23] | 1.01 | -0.18 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 981 | 39.9 | 16.5 | 39.1 | 30.0 | 1.88 |
| item_type:perception_gap | 559 | 59.5 | 16.5 | 59.1 | 37.0 | 2.25 |
| item_type:rate | 16 | 1775.2 | 8.1 | 1775.2 | 1772.9 | 268.78 |
| item_type:share | 420 | 13.8 | 16.5 | 12.3 | 20.5 | -0.16 |
| source:andre_2024_climate_wtp | 125 | 72.2 | 36.0 | 72.2 | 41.3 | 2.35 |
| source:burden_ono_2020 | 51 | 24.1 | 19.8 | 24.5 | 31.0 | -2.46 |
| source:inflation_perceived_2025 | 14 | 2022.8 | 5.6 | 2022.8 | 2019.4 | 306.52 |
| source:ipsos_perils_2020_causes_of_death_deck | 156 | 7.3 | 11.6 | 6.0 | 12.8 | -0.06 |
| source:ipsos_perils_2024_report | 68 | 14.5 | 17.0 | 11.1 | 23.7 | -0.12 |
| source:kcl_mistaken_britain_2026 | 119 | 20.1 | 20.0 | 20.8 | 29.4 | -0.87 |
| source:moehring_2023_vaccine | 23 | 44.3 | 6.9 | 43.9 | 38.1 | 3.77 |
| source:moreincommon_2022_2023 | 23 | 49.1 | 24.3 | 51.8 | 42.9 | 1.32 |
| source:sparkman_2022_climate | 369 | 58.4 | 9.9 | 57.3 | 34.4 | 2.25 |
| source:yougov_2022_group_shares | 42 | 10.5 | 19.5 | 6.8 | 18.4 | 0.09 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 602 | 2% | 9% | -0.03 |
| item_type:perception_gap | 181 | 0% | 0% | 0.03 |
| item_type:rate | 35 | 0% | 0% | -0.59 |
| item_type:share | 419 | 3% | 13% | 0.02 |
| source:andre_2024_climate_wtp | 125 | 0% | 0% | n/a |
| source:burden_ono_2020 | 17 | 0% | 0% | 0.11 |
| source:esri_2025_ireland | 5 | 0% | 0% | n/a |
| source:inflation_perceived_2025 | 33 | 0% | 0% | n/a |
| source:ipsos_perils_2020_causes_of_death_deck | 118 | 4% | 33% | 0.45 |
| source:ipsos_perils_2024_report | 35 | 0% | 0% | 0.66 |
| source:kcl_mistaken_britain_2026 | 227 | 0% | 1% | n/a |
| source:moehring_2023_vaccine | 19 | 0% | 0% | n/a |
| source:sparkman_2022_climate | 8 | 0% | 0% | -0.45 |
| source:yougov_2022_group_shares | 41 | 15% | 29% | 0.88 |

