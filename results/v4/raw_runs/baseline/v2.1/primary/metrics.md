# v2 numeric track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz` (1238 pairs with truth across 13 sources). Cell value = median of parsed samples. f = logit of value/100 (clip 0.0005) for share-kind items, log(1 + x) for the inflation rate. Flattening uses items with 10 or more units; pooled fits demean within item (item fixed effects). Lambda and compression pool share-kind items only; the rate item is reported separately.

## Summary

| model | lambda (share-kind) | model slope | human slope | flatten slope share items | flatten slope perception_gap items | abs(M_official - T) | abs(M_public - H) | abs(M_plain - T) | s(M_plain) | memory within 2 | lambda rate | model slope rate | human slope rate | abs(M_public - H) rate (pts) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lfm2.5-24b-a2b | 0.66 | 0.53 | 0.36 | 0.88 | -0.38 | 20.7 | 15.1 | 17.2 | 0.25 | 6% | n/a | n/a | n/a | 8.8 |
| sea-lion-v5-9b | 0.19 | 0.88 | 0.35 | 1.19 | 0.14 | 9.4 | 13.0 | 7.9 | 0.03 | 5% | n/a | n/a | n/a | 11.8 |

## lfm2.5-24b-a2b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 84% | 5% | 1% | 0% | 10% |
| pooled | official | 6190 | 90% | 3% | 1% | 0% | 6% |
| pooled | public_guess | 6190 | 99% | 0% | 0% | 0% | 1% |
| pooled | memory_check | 6190 | 92% | 0% | 1% | 0% | 7% |
| andre_2024_climate_wtp | plain | 625 | 27% | 15% | 0% | 0% | 59% |
| andre_2024_climate_wtp | official | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | public_guess | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | memory_check | 625 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | plain | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | official | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | public_guess | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | memory_check | 5 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | plain | 255 | 99% | 0% | 1% | 0% | 0% |
| burden_ono_2020 | official | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | public_guess | 255 | 98% | 0% | 0% | 0% | 2% |
| burden_ono_2020 | memory_check | 255 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | plain | 10 | 60% | 20% | 0% | 0% | 20% |
| douenne_2023_netherlands | official | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | public_guess | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | memory_check | 10 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | plain | 35 | 69% | 0% | 0% | 0% | 31% |
| esri_2025_ireland | official | 35 | 94% | 0% | 0% | 0% | 6% |
| esri_2025_ireland | public_guess | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | memory_check | 35 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | plain | 225 | 91% | 3% | 0% | 0% | 6% |
| inflation_perceived_2025 | official | 225 | 84% | 8% | 0% | 0% | 8% |
| inflation_perceived_2025 | public_guess | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | memory_check | 225 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | plain | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | official | 950 | 98% | 0% | 0% | 0% | 2% |
| ipsos_perils_2020_causes_of_death_deck | public_guess | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | memory_check | 950 | 99% | 0% | 0% | 0% | 1% |
| ipsos_perils_2024_report | plain | 450 | 99% | 0% | 0% | 0% | 1% |
| ipsos_perils_2024_report | official | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | public_guess | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | memory_check | 450 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | plain | 1150 | 89% | 4% | 2% | 0% | 5% |
| kcl_mistaken_britain_2026 | official | 1150 | 73% | 16% | 5% | 0% | 6% |
| kcl_mistaken_britain_2026 | public_guess | 1150 | 96% | 0% | 0% | 0% | 4% |
| kcl_mistaken_britain_2026 | memory_check | 1150 | 92% | 0% | 2% | 0% | 5% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 95% | 0% | 1% | 0% | 4% |
| moehring_2023_vaccine | public_guess | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | plain | 265 | 62% | 32% | 3% | 0% | 3% |
| moreincommon_2022_2023 | official | 265 | 83% | 2% | 0% | 0% | 16% |
| moreincommon_2022_2023 | public_guess | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | memory_check | 265 | 98% | 0% | 0% | 0% | 1% |
| sparkman_2022_climate | plain | 1885 | 87% | 5% | 0% | 0% | 8% |
| sparkman_2022_climate | official | 1885 | 91% | 0% | 0% | 0% | 9% |
| sparkman_2022_climate | public_guess | 1885 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | memory_check | 1885 | 79% | 0% | 2% | 0% | 19% |
| yougov_2022_group_shares | plain | 220 | 95% | 0% | 0% | 0% | 5% |
| yougov_2022_group_shares | official | 220 | 91% | 0% | 0% | 0% | 8% |
| yougov_2022_group_shares | public_guess | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | memory_check | 220 | 100% | 0% | 0% | 0% | 0% |

### Coverage (pairs with at least one parsed sample)

| source | pairs | plain | official | public_guess | memory_check |
|---|---|---|---|---|---|
| andre_2024_climate_wtp | 125 | 90 | 125 | 125 | 125 |
| annenberg_civics_2020_2025 | 1 | 1 | 1 | 1 | 1 |
| burden_ono_2020 | 51 | 51 | 51 | 51 | 51 |
| douenne_2023_netherlands | 2 | 2 | 2 | 2 | 2 |
| esri_2025_ireland | 7 | 6 | 7 | 7 | 7 |
| inflation_perceived_2025 | 45 | 45 | 42 | 45 | 45 |
| ipsos_perils_2020_causes_of_death_deck | 190 | 190 | 190 | 190 | 190 |
| ipsos_perils_2024_report | 90 | 90 | 90 | 90 | 90 |
| kcl_mistaken_britain_2026 | 230 | 217 | 201 | 223 | 229 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 41 | 50 | 53 | 53 |
| sparkman_2022_climate | 377 | 333 | 377 | 377 | 376 |
| yougov_2022_group_shares | 44 | 44 | 42 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -1.41 | [-3.24, 0.57] | -0.13 | 22.5 | 7.4 | 20.1 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | 0.02 | [-0.10, 0.10] | 0.05 | 2.5 | 5.5 | 11.5 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 1.20 | [-0.22, 3.23] | 0.24 | 10.2 | 12.2 | 8.7 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 1.17 | [0.40, 2.16] | 0.48 | 11.9 | 3.8 | 8.5 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | -0.51 | [-0.97, -0.06] | -0.29 | 10.8 | 2.5 | 36.8 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 1.13 | [-1.30, 3.27] | 0.19 | 4.0 | 1.8 | 3.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 1.23 | [0.08, 2.17] | 0.33 | 14.8 | 1.0 | 21.2 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | -0.31 | [-2.65, 1.56] | -0.05 | 7.9 | 1.5 | 8.5 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 1.22 | [0.66, 1.67] | 0.60 | 8.3 | 3.0 | 5.0 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 0.55 | [0.33, 0.86] | 0.49 | 10.0 | 7.7 | 7.8 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 1.02 | [0.71, 1.42] | 0.74 | 19.8 | 19.6 | 7.0 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.00 | [-0.31, 0.57] | -0.00 | 10.6 | 8.6 | 17.3 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 11 | 2.92 | [0.04, 7.40] | 0.48 | 13.0 | 10.6 | 26.6 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.54 | [0.01, 0.95] | 0.31 | 13.8 | 8.3 | 11.1 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.07 | [-0.13, 0.23] | 0.11 | 5.0 | 7.2 | 13.7 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 0.14 | [-0.13, 0.41] | 0.14 | 3.4 | 3.1 | 9.5 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.59 | [0.12, 1.12] | 0.46 | 5.0 | 3.9 | 10.4 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 0.55 | [-0.02, 1.17] | 0.26 | 6.1 | 3.0 | 22.8 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.39 | [0.05, 0.98] | 0.15 | 6.6 | 3.1 | 12.9 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.18 | [0.05, 0.33] | 0.33 | 4.8 | 8.8 | 15.4 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.25 | [-0.35, 0.88] | 0.12 | 7.9 | 3.7 | 14.1 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | -0.38 | [-1.15, 0.36] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 1.20 | [-0.18, 3.30] | | | | |
| pooled (item FE) | all share items | share | | 341 | 0.88 | [0.60, 1.13] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1088 | 0.66 | [0.56, 0.76] | 0.53 | -1.13 | 0.36 | -0.61 |
| item_type:perception_gap | 505 | 0.99 | [0.55, 1.54] | 0.17 | -0.71 | 0.13 | -0.41 |
| item_type:rate | 1 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 582 | 0.65 | [0.51, 0.77] | 0.49 | -1.34 | 0.37 | -0.60 |
| source:andre_2024_climate_wtp | 90 | 1.68 | [1.06, 2.37] | -0.15 | -4.61 | 0.38 | -0.75 |
| source:burden_ono_2020 | 51 | 0.69 | [0.39, 0.89] | 0.20 | -0.97 | 0.21 | -0.41 |
| source:esri_2025_ireland | 6 | -0.09 | [-1.94, 6.67] | 0.12 | -3.86 | 0.32 | -0.48 |
| source:inflation_perceived_2025 | 45 | -0.32 | [-3.34, 2.09] | -1.10 | 1.60 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.58 | [0.46, 0.72] | 0.50 | -0.12 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 0.45 | [0.15, 0.83] | 0.69 | -0.58 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 217 | 0.06 | [-0.47, 0.51] | 1.38 | -1.35 | 0.53 | -0.26 |
| source:moehring_2023_vaccine | 23 | 1.35 | [0.77, 1.97] | -0.13 | 1.58 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 41 | -0.19 | [-0.63, 0.59] | 1.27 | -2.13 | 0.06 | -0.27 |
| source:sparkman_2022_climate | 333 | -0.27 | [-0.52, -0.02] | 1.61 | -0.80 | 0.29 | -0.60 |
| source:yougov_2022_group_shares | 44 | 0.13 | [-0.13, 0.34] | 0.92 | -0.16 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1055 | 20.7 | 15.1 | 17.2 | 20.9 | 0.25 |
| item_type:perception_gap | 502 | 25.1 | 15.5 | 22.6 | 25.0 | 0.43 |
| item_type:rate | 43 | 76.5 | 8.8 | 335.1 | 339.2 | -0.03 |
| item_type:share | 552 | 16.6 | 14.8 | 12.3 | 17.1 | -0.02 |
| source:andre_2024_climate_wtp | 90 | 70.5 | 21.3 | 70.5 | 40.1 | 2.30 |
| source:burden_ono_2020 | 51 | 19.8 | 11.4 | 9.6 | 13.9 | -0.28 |
| source:esri_2025_ireland | 6 | 37.1 | 13.5 | 19.1 | 25.0 | -0.36 |
| source:inflation_perceived_2025 | 42 | 77.3 | 9.0 | 342.9 | 346.2 | -0.01 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 9.5 | 14.1 | 12.2 | 14.2 | 0.52 |
| source:ipsos_perils_2024_report | 90 | 10.5 | 10.7 | 9.1 | 17.7 | -0.04 |
| source:kcl_mistaken_britain_2026 | 189 | 24.9 | 18.0 | 15.3 | 19.4 | -0.29 |
| source:moehring_2023_vaccine | 23 | 14.2 | 11.1 | 15.2 | 20.6 | -1.09 |
| source:moreincommon_2022_2023 | 38 | 20.7 | 18.4 | 27.0 | 21.6 | 0.67 |
| source:sparkman_2022_climate | 333 | 14.7 | 14.2 | 10.0 | 22.1 | 0.28 |
| source:yougov_2022_group_shares | 42 | 14.9 | 15.4 | 8.4 | 20.7 | 0.00 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1191 | 6% | 14% | 0.50 |
| item_type:perception_gap | 602 | 3% | 11% | 0.01 |
| item_type:rate | 47 | 30% | 43% | 0.51 |
| item_type:share | 587 | 9% | 17% | 0.38 |
| source:andre_2024_climate_wtp | 125 | 4% | 13% | -0.23 |
| source:burden_ono_2020 | 51 | 0% | 4% | 0.31 |
| source:esri_2025_ireland | 7 | 0% | 14% | 0.46 |
| source:inflation_perceived_2025 | 45 | 31% | 44% | 0.16 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 12% | 25% | 0.52 |
| source:ipsos_perils_2024_report | 90 | 20% | 31% | 0.59 |
| source:kcl_mistaken_britain_2026 | 229 | 3% | 7% | 0.20 |
| source:moehring_2023_vaccine | 23 | 9% | 35% | 0.08 |
| source:moreincommon_2022_2023 | 53 | 2% | 2% | 0.03 |
| source:sparkman_2022_climate | 376 | 3% | 9% | 0.09 |
| source:yougov_2022_group_shares | 44 | 14% | 23% | 0.73 |

## sea-lion-v5-9b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | official | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | public_guess | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | memory_check | 6190 | 99% | 0% | 0% | 0% | 1% |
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
| burden_ono_2020 | memory_check | 255 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | plain | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | official | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | public_guess | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | memory_check | 10 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | plain | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | official | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | public_guess | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | memory_check | 35 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | plain | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | official | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | public_guess | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | memory_check | 225 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | plain | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | official | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | public_guess | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | memory_check | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | plain | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | official | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | public_guess | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | memory_check | 450 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | plain | 1150 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | official | 1150 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | public_guess | 1150 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | memory_check | 1150 | 96% | 0% | 1% | 0% | 3% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | public_guess | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | plain | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | official | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | public_guess | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | memory_check | 265 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | plain | 1885 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | official | 1885 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | public_guess | 1885 | 100% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | memory_check | 1885 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | plain | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | official | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | public_guess | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | memory_check | 220 | 100% | 0% | 0% | 0% | 0% |

### Coverage (pairs with at least one parsed sample)

| source | pairs | plain | official | public_guess | memory_check |
|---|---|---|---|---|---|
| andre_2024_climate_wtp | 125 | 125 | 125 | 125 | 125 |
| annenberg_civics_2020_2025 | 1 | 1 | 1 | 1 | 1 |
| burden_ono_2020 | 51 | 51 | 51 | 51 | 51 |
| douenne_2023_netherlands | 2 | 2 | 2 | 2 | 2 |
| esri_2025_ireland | 7 | 7 | 7 | 7 | 7 |
| inflation_perceived_2025 | 45 | 45 | 45 | 45 | 45 |
| ipsos_perils_2020_causes_of_death_deck | 190 | 190 | 190 | 190 | 190 |
| ipsos_perils_2024_report | 90 | 90 | 90 | 90 | 90 |
| kcl_mistaken_britain_2026 | 230 | 230 | 230 | 230 | 229 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 53 | 53 | 53 | 53 |
| sparkman_2022_climate | 377 | 377 | 377 | 377 | 377 |
| yougov_2022_group_shares | 44 | 44 | 44 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -0.09 | [-0.21, 0.05] | -0.12 | 5.4 | 7.4 | 7.6 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | 0.37 | [0.03, 0.65] | 0.26 | 8.3 | 5.5 | 8.0 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 0.40 | [-0.10, 1.94] | 0.12 | 5.2 | 12.2 | 11.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | -0.03 | [-0.19, 0.17] | -0.05 | 3.4 | 3.8 | 12.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.03 | [-0.14, 0.15] | 0.08 | 2.4 | 2.5 | 21.0 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 2.70 | [0.72, 4.94] | 0.54 | 5.5 | 1.8 | 4.7 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 1.36 | [0.66, 2.32] | 0.53 | 5.7 | 1.0 | 11.8 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | 0.62 | [-0.08, 1.19] | 0.29 | 3.5 | 1.5 | 3.6 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 1.06 | [0.49, 1.48] | 0.75 | 5.1 | 3.0 | 2.4 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 0.59 | [-0.05, 1.00] | 0.46 | 7.7 | 7.7 | 10.6 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 1.66 | [1.03, 2.31] | 0.82 | 23.8 | 19.6 | 7.8 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.04 | [-0.33, 0.10] | -0.10 | 3.4 | 8.6 | 12.3 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | 0.09 | [0.00, 0.18] | 0.61 | 1.6 | 10.8 | 9.4 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | -0.14 | [-0.43, 0.09] | -0.34 | 3.1 | 10.1 | 28.5 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.37 | [0.09, 0.64] | 0.44 | 4.7 | 8.3 | 17.3 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.46 | [0.33, 0.65] | 0.70 | 5.1 | 7.2 | 12.2 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 0.41 | [-0.00, 0.95] | 0.27 | 4.9 | 3.1 | 14.5 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.49 | [0.10, 1.20] | 0.46 | 4.1 | 3.9 | 14.6 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 0.61 | [0.16, 1.06] | 0.36 | 5.3 | 3.0 | 10.3 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.07 | [-0.04, 0.24] | 0.13 | 1.6 | 3.1 | 20.6 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.06 | [-0.03, 0.19] | 0.23 | 2.2 | 8.8 | 24.1 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.23 | [-0.09, 0.66] | 0.17 | 4.7 | 3.7 | 16.6 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.14 | [0.06, 0.23] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 0.40 | [-0.11, 2.13] | | | | |
| pooled (item FE) | all share items | share | | 352 | 1.19 | [0.73, 1.59] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 0.19 | [0.13, 0.25] | 0.88 | -0.31 | 0.35 | -0.61 |
| item_type:perception_gap | 603 | 0.45 | [0.26, 0.63] | 0.46 | 0.22 | 0.12 | -0.41 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 588 | 0.30 | [0.21, 0.40] | 0.79 | -0.72 | 0.37 | -0.59 |
| source:andre_2024_climate_wtp | 125 | 1.57 | [1.21, 2.11] | -0.18 | 0.39 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | 0.66 | [0.50, 0.81] | 0.28 | -0.76 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 1.55 | [0.47, 5.61] | -0.56 | -1.98 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 45 | 0.85 | [-0.37, 1.99] | -1.12 | -0.62 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.22 | [0.13, 0.30] | 0.83 | 0.11 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 0.25 | [0.01, 0.45] | 0.85 | 0.25 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 230 | -0.17 | [-0.57, 0.28] | 1.38 | -0.94 | 0.53 | -0.21 |
| source:moehring_2023_vaccine | 23 | 1.13 | [0.76, 1.55] | 0.16 | 0.87 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 53 | 0.41 | [-0.07, 0.70] | 0.65 | 0.21 | 0.07 | -0.28 |
| source:sparkman_2022_climate | 377 | 0.69 | [0.63, 0.75] | 0.34 | 0.49 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | -0.09 | [-0.35, 0.12] | 1.08 | 0.09 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 9.4 | 13.0 | 7.9 | 18.7 | 0.03 |
| item_type:perception_gap | 603 | 11.8 | 14.6 | 8.6 | 24.8 | 0.03 |
| item_type:rate | 47 | 5.2 | 11.8 | 6.5 | 11.3 | -0.38 |
| item_type:share | 588 | 6.9 | 11.4 | 7.2 | 12.4 | 0.00 |
| source:andre_2024_climate_wtp | 125 | 23.1 | 7.6 | 18.3 | 18.1 | 0.46 |
| source:burden_ono_2020 | 51 | 8.0 | 8.2 | 6.0 | 9.6 | 0.02 |
| source:esri_2025_ireland | 7 | 13.7 | 12.5 | 27.9 | 22.1 | 0.98 |
| source:inflation_perceived_2025 | 45 | 4.8 | 11.9 | 6.1 | 11.1 | -0.39 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 4.1 | 9.5 | 5.1 | 9.1 | 0.10 |
| source:ipsos_perils_2024_report | 90 | 9.1 | 10.2 | 9.6 | 12.9 | 0.20 |
| source:kcl_mistaken_britain_2026 | 230 | 8.8 | 14.5 | 8.6 | 15.5 | -0.10 |
| source:moehring_2023_vaccine | 23 | 14.0 | 17.3 | 9.2 | 12.7 | -0.26 |
| source:moreincommon_2022_2023 | 53 | 14.0 | 18.1 | 16.7 | 27.1 | 0.19 |
| source:sparkman_2022_climate | 377 | 7.7 | 16.1 | 4.1 | 27.4 | 0.03 |
| source:yougov_2022_group_shares | 44 | 4.8 | 13.8 | 3.9 | 19.3 | 0.00 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1192 | 5% | 10% | 0.37 |
| item_type:perception_gap | 602 | 3% | 7% | 0.09 |
| item_type:rate | 47 | 2% | 23% | 0.52 |
| item_type:share | 588 | 6% | 13% | 0.05 |
| source:andre_2024_climate_wtp | 125 | 5% | 12% | 0.38 |
| source:burden_ono_2020 | 51 | 33% | 61% | 0.43 |
| source:esri_2025_ireland | 7 | 0% | 14% | 0.38 |
| source:inflation_perceived_2025 | 45 | 2% | 24% | -0.32 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0% | 0% | 0.43 |
| source:ipsos_perils_2024_report | 90 | 9% | 14% | 0.70 |
| source:kcl_mistaken_britain_2026 | 229 | 1% | 5% | 0.29 |
| source:moehring_2023_vaccine | 23 | 26% | 48% | 0.33 |
| source:moreincommon_2022_2023 | 53 | 11% | 17% | -0.02 |
| source:sparkman_2022_climate | 377 | 0% | 1% | 0.55 |
| source:yougov_2022_group_shares | 44 | 23% | 45% | 0.85 |

