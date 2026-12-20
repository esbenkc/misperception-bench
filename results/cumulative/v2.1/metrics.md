# v2 numeric track metrics

Source: `results/cumulative/v2.1/results.jsonl.gz` (1238 pairs with truth across 13 sources). Cell value = median of parsed samples. f = logit of value/100 (clip 0.0005) for share-kind items, log(1 + x) for the inflation rate. Flattening uses items with 10 or more units; pooled fits demean within item (item fixed effects). Lambda and compression pool share-kind items only; the rate item is reported separately.

## Summary

| model | lambda (share-kind) | model slope | human slope | flatten slope share items | flatten slope perception_gap items | abs(M_official - T) | abs(M_public - H) | abs(M_plain - T) | s(M_plain) | memory within 2 | lambda rate | model slope rate | human slope rate | abs(M_public - H) rate (pts) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpt-oss-20b | 0.46 | 0.69 | 0.35 | 0.74 | 0.12 | 12.3 | 15.4 | 11.1 | 0.18 | 12% | n/a | n/a | n/a | 5.5 |
| qwen3.5-9b | 0.38 | 0.74 | 0.35 | 0.76 | 0.38 | 11.5 | 15.7 | 9.9 | 0.12 | 7% | n/a | n/a | n/a | 8.3 |
| qwen3.8-27b | 0.13 | 0.92 | 0.35 | 1.09 | 0.41 | 13.0 | 14.3 | 12.5 | 0.12 | 8% | n/a | n/a | n/a | 8.9 |

## gpt-oss-20b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 97% | 3% | 0% | 0% | 0% |
| pooled | official | 6190 | 95% | 4% | 0% | 0% | 0% |
| pooled | public_guess | 6190 | 98% | 1% | 1% | 0% | 0% |
| pooled | memory_check | 6190 | 86% | 13% | 1% | 0% | 0% |
| andre_2024_climate_wtp | plain | 625 | 97% | 3% | 0% | 0% | 0% |
| andre_2024_climate_wtp | official | 625 | 94% | 5% | 0% | 0% | 0% |
| andre_2024_climate_wtp | public_guess | 625 | 100% | 0% | 0% | 0% | 0% |
| andre_2024_climate_wtp | memory_check | 625 | 88% | 12% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | plain | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | official | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | public_guess | 5 | 100% | 0% | 0% | 0% | 0% |
| annenberg_civics_2020_2025 | memory_check | 5 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | plain | 255 | 98% | 0% | 0% | 0% | 2% |
| burden_ono_2020 | official | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | public_guess | 255 | 100% | 0% | 0% | 0% | 0% |
| burden_ono_2020 | memory_check | 255 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | plain | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | official | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | public_guess | 10 | 100% | 0% | 0% | 0% | 0% |
| douenne_2023_netherlands | memory_check | 10 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | plain | 35 | 94% | 6% | 0% | 0% | 0% |
| esri_2025_ireland | official | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | public_guess | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | memory_check | 35 | 94% | 6% | 0% | 0% | 0% |
| inflation_perceived_2025 | plain | 225 | 96% | 4% | 0% | 0% | 0% |
| inflation_perceived_2025 | official | 225 | 95% | 4% | 0% | 0% | 1% |
| inflation_perceived_2025 | public_guess | 225 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | memory_check | 225 | 98% | 1% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | plain | 950 | 99% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | official | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | public_guess | 950 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2020_causes_of_death_deck | memory_check | 950 | 97% | 2% | 1% | 0% | 0% |
| ipsos_perils_2024_report | plain | 450 | 97% | 3% | 0% | 0% | 0% |
| ipsos_perils_2024_report | official | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | public_guess | 450 | 100% | 0% | 0% | 0% | 0% |
| ipsos_perils_2024_report | memory_check | 450 | 77% | 22% | 1% | 0% | 0% |
| kcl_mistaken_britain_2026 | plain | 1150 | 94% | 6% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | official | 1150 | 93% | 7% | 0% | 0% | 1% |
| kcl_mistaken_britain_2026 | public_guess | 1150 | 93% | 7% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | memory_check | 1150 | 63% | 36% | 0% | 0% | 1% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 99% | 1% | 0% | 0% | 0% |
| moehring_2023_vaccine | public_guess | 115 | 99% | 1% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 90% | 9% | 1% | 0% | 0% |
| moreincommon_2022_2023 | plain | 265 | 82% | 17% | 1% | 0% | 0% |
| moreincommon_2022_2023 | official | 265 | 91% | 9% | 0% | 0% | 0% |
| moreincommon_2022_2023 | public_guess | 265 | 96% | 3% | 1% | 0% | 0% |
| moreincommon_2022_2023 | memory_check | 265 | 72% | 26% | 1% | 0% | 1% |
| sparkman_2022_climate | plain | 1885 | 99% | 0% | 0% | 0% | 0% |
| sparkman_2022_climate | official | 1885 | 93% | 7% | 0% | 0% | 0% |
| sparkman_2022_climate | public_guess | 1885 | 99% | 0% | 1% | 0% | 0% |
| sparkman_2022_climate | memory_check | 1885 | 94% | 5% | 1% | 0% | 0% |
| yougov_2022_group_shares | plain | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | official | 220 | 100% | 0% | 0% | 0% | 0% |
| yougov_2022_group_shares | public_guess | 220 | 99% | 0% | 1% | 0% | 0% |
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
| kcl_mistaken_britain_2026 | 230 | 230 | 230 | 230 | 227 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 52 | 53 | 53 | 53 |
| sparkman_2022_climate | 377 | 377 | 377 | 377 | 377 |
| yougov_2022_group_shares | 44 | 44 | 44 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -0.11 | [-0.28, 0.04] | -0.11 | 5.9 | 7.4 | 14.2 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | -0.08 | [-0.30, 0.10] | -0.09 | 4.1 | 5.5 | 10.4 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 0.36 | [-0.08, 0.59] | 0.50 | 4.4 | 12.2 | 4.7 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 1.35 | [1.01, 1.70] | 0.84 | 7.0 | 3.8 | 5.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.11 | [-0.11, 0.34] | 0.14 | 5.1 | 2.5 | 24.7 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 1.25 | [0.54, 1.81] | 0.67 | 5.0 | 1.8 | 2.2 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | -0.03 | [-0.79, 0.76] | -0.01 | 4.7 | 1.0 | 6.4 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | -0.31 | [-2.00, 1.17] | -0.07 | 3.7 | 1.5 | 5.0 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 1.43 | [0.64, 2.23] | 0.57 | 7.1 | 3.0 | 5.5 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 0.54 | [0.22, 1.08] | 0.50 | 6.1 | 7.7 | 8.2 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 0.94 | [0.58, 1.11] | 0.83 | 18.8 | 19.6 | 9.0 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.07 | [-0.41, 0.23] | -0.10 | 6.0 | 8.6 | 12.6 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | -0.29 | [-0.94, 0.57] | -0.31 | 7.1 | 10.8 | 24.9 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | -0.06 | [-0.94, 1.49] | -0.03 | 13.9 | 10.1 | 27.1 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.30 | [0.01, 0.61] | 0.43 | 4.8 | 8.3 | 12.3 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.14 | [-0.36, 0.55] | 0.10 | 10.6 | 7.2 | 13.0 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | -0.32 | [-1.26, 0.63] | -0.09 | 11.1 | 3.1 | 19.0 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.39 | [-0.44, 1.27] | 0.16 | 9.4 | 3.9 | 25.5 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 0.16 | [-0.55, 1.02] | 0.05 | 8.3 | 3.0 | 25.6 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | -0.05 | [-0.29, 0.15] | -0.05 | 2.5 | 3.1 | 26.1 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.38 | [0.08, 0.66] | 0.37 | 8.7 | 8.8 | 21.8 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.71 | [0.03, 1.54] | 0.31 | 7.9 | 3.7 | 22.9 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.12 | [-0.01, 0.25] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 0.36 | [-0.08, 0.60] | | | | |
| pooled (item FE) | all share items | share | | 352 | 0.74 | [0.52, 0.91] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1192 | 0.46 | [0.42, 0.50] | 0.69 | -0.37 | 0.35 | -0.61 |
| item_type:perception_gap | 602 | 0.79 | [0.68, 0.92] | 0.13 | 0.19 | 0.12 | -0.41 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 588 | 0.48 | [0.41, 0.54] | 0.66 | -0.56 | 0.37 | -0.59 |
| source:andre_2024_climate_wtp | 125 | 1.40 | [1.18, 1.62] | -0.11 | -0.24 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | 0.35 | [-0.01, 0.70] | 0.55 | -1.28 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 0.34 | [-0.08, 1.98] | 0.54 | -0.10 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 45 | 0.70 | [-0.25, 1.84] | 0.69 | -0.84 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.46 | [0.40, 0.52] | 0.60 | -0.62 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 0.50 | [0.33, 0.65] | 0.68 | -0.32 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 230 | 0.25 | [0.02, 0.50] | 0.98 | -0.24 | 0.53 | -0.21 |
| source:moehring_2023_vaccine | 23 | 1.53 | [1.00, 2.27] | -0.12 | 1.24 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 52 | 0.79 | [0.68, 0.90] | 0.27 | -0.22 | 0.07 | -0.27 |
| source:sparkman_2022_climate | 377 | 1.00 | [0.90, 1.11] | 0.10 | 0.46 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | 0.20 | [0.08, 0.32] | 0.87 | -0.09 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1192 | 12.3 | 15.4 | 11.1 | 16.1 | 0.18 |
| item_type:perception_gap | 602 | 16.8 | 19.1 | 14.9 | 19.4 | 0.33 |
| item_type:rate | 47 | 3.9 | 5.5 | 3.7 | 9.0 | -0.08 |
| item_type:share | 588 | 7.6 | 11.5 | 7.2 | 12.7 | 0.08 |
| source:andre_2024_climate_wtp | 125 | 30.5 | 14.2 | 31.4 | 11.6 | 1.03 |
| source:burden_ono_2020 | 51 | 15.2 | 10.5 | 13.2 | 19.2 | -0.79 |
| source:esri_2025_ireland | 7 | 19.3 | 22.4 | 16.2 | 20.1 | 1.03 |
| source:inflation_perceived_2025 | 45 | 3.8 | 4.7 | 3.6 | 7.9 | -0.08 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 3.7 | 8.3 | 3.8 | 8.2 | 0.18 |
| source:ipsos_perils_2024_report | 90 | 5.1 | 9.9 | 5.4 | 11.9 | 0.11 |
| source:kcl_mistaken_britain_2026 | 230 | 10.5 | 14.9 | 9.8 | 15.2 | -0.13 |
| source:moehring_2023_vaccine | 23 | 9.1 | 12.3 | 12.9 | 15.5 | -0.56 |
| source:moreincommon_2022_2023 | 52 | 26.1 | 13.2 | 24.9 | 15.0 | 0.68 |
| source:sparkman_2022_climate | 377 | 12.0 | 22.1 | 8.6 | 22.6 | -0.06 |
| source:yougov_2022_group_shares | 44 | 4.5 | 14.8 | 4.7 | 17.3 | 0.04 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1190 | 12% | 26% | 0.63 |
| item_type:perception_gap | 603 | 9% | 19% | 0.00 |
| item_type:rate | 47 | 19% | 49% | 0.56 |
| item_type:share | 585 | 15% | 32% | 0.59 |
| source:andre_2024_climate_wtp | 125 | 14% | 27% | -0.17 |
| source:burden_ono_2020 | 51 | 6% | 18% | -0.10 |
| source:esri_2025_ireland | 7 | 0% | 29% | 0.38 |
| source:inflation_perceived_2025 | 45 | 20% | 51% | 0.28 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 25% | 50% | 0.58 |
| source:ipsos_perils_2024_report | 90 | 17% | 33% | 0.47 |
| source:kcl_mistaken_britain_2026 | 227 | 9% | 22% | 0.53 |
| source:moehring_2023_vaccine | 23 | 17% | 39% | -0.05 |
| source:moreincommon_2022_2023 | 53 | 17% | 30% | 0.06 |
| source:sparkman_2022_climate | 377 | 5% | 14% | 0.14 |
| source:yougov_2022_group_shares | 44 | 0% | 14% | 0.88 |

## qwen3.5-9b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | official | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | public_guess | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | memory_check | 6190 | 100% | 0% | 0% | 0% | 0% |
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
| kcl_mistaken_britain_2026 | memory_check | 1150 | 100% | 0% | 0% | 0% | 0% |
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
| kcl_mistaken_britain_2026 | 230 | 230 | 230 | 230 | 230 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 53 | 53 | 53 | 53 |
| sparkman_2022_climate | 377 | 377 | 377 | 377 | 377 |
| yougov_2022_group_shares | 44 | 44 | 44 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -0.03 | [-0.32, 0.24] | -0.02 | 4.2 | 7.4 | 30.1 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | 0.34 | [0.11, 0.63] | 0.31 | 5.7 | 5.5 | 9.7 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 1.22 | [-1.31, 2.16] | 0.23 | 5.3 | 12.2 | 8.4 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 0.08 | [-0.28, 0.39] | 0.08 | 6.4 | 3.8 | 11.9 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.13 | [-0.08, 0.36] | 0.20 | 4.2 | 2.5 | 28.3 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 0.91 | [0.11, 1.87] | 0.49 | 6.7 | 1.8 | 2.6 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 2.27 | [1.12, 3.72] | 0.54 | 7.2 | 1.0 | 8.1 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | 0.09 | [-1.58, 1.20] | 0.03 | 3.5 | 1.5 | 3.3 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 0.23 | [-0.23, 0.72] | 0.15 | 3.1 | 3.0 | 4.2 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 0.75 | [0.43, 1.09] | 0.61 | 5.8 | 7.7 | 11.2 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 1.12 | [0.54, 1.39] | 0.86 | 22.7 | 19.6 | 10.0 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.21 | [-0.33, 0.03] | -0.44 | 4.2 | 8.6 | 11.3 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | -0.08 | [-0.39, 0.08] | -0.24 | 3.7 | 10.8 | 9.5 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | -0.21 | [-0.38, -0.02] | -0.33 | 5.5 | 10.1 | 18.8 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.45 | [-0.00, 0.82] | 0.44 | 6.9 | 8.3 | 10.5 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.97 | [0.77, 1.18] | 0.74 | 9.9 | 7.2 | 6.4 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 1.09 | [0.34, 2.28] | 0.40 | 8.7 | 3.1 | 20.2 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.74 | [0.10, 1.94] | 0.34 | 8.1 | 3.9 | 6.1 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 1.11 | [0.29, 2.12] | 0.33 | 9.7 | 3.0 | 7.6 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.31 | [-0.23, 1.00] | 0.19 | 5.0 | 3.1 | 20.0 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.29 | [0.13, 0.43] | 0.63 | 3.4 | 8.8 | 26.8 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.90 | [0.34, 1.46] | 0.43 | 6.3 | 3.7 | 26.8 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.38 | [0.23, 0.52] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 1.22 | [-1.30, 2.21] | | | | |
| pooled (item FE) | all share items | share | | 352 | 0.76 | [0.42, 1.03] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 0.38 | [0.32, 0.43] | 0.74 | -0.15 | 0.35 | -0.61 |
| item_type:perception_gap | 603 | 0.68 | [0.55, 0.83] | 0.24 | 0.34 | 0.12 | -0.41 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 588 | 0.37 | [0.29, 0.45] | 0.72 | -0.29 | 0.37 | -0.59 |
| source:andre_2024_climate_wtp | 125 | 1.82 | [1.54, 2.11] | -0.39 | 0.27 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | 0.24 | [-0.06, 0.54] | 0.73 | 0.20 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 0.53 | [0.13, 2.05] | 0.46 | -0.38 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 45 | 0.79 | [0.33, 1.21] | 0.27 | -0.08 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.34 | [0.25, 0.43] | 0.72 | -0.02 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 0.30 | [0.08, 0.52] | 0.81 | 0.55 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 230 | 0.04 | [-0.23, 0.31] | 0.94 | -0.66 | 0.53 | -0.21 |
| source:moehring_2023_vaccine | 23 | 0.97 | [0.51, 1.69] | 0.41 | 0.95 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 53 | 0.78 | [0.66, 0.88] | 0.28 | 0.46 | 0.07 | -0.28 |
| source:sparkman_2022_climate | 377 | 0.66 | [0.54, 0.80] | 0.68 | 0.26 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | 0.08 | [-0.18, 0.30] | 0.95 | 0.17 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 11.5 | 15.7 | 9.9 | 17.9 | 0.12 |
| item_type:perception_gap | 603 | 15.1 | 19.5 | 11.7 | 24.2 | 0.05 |
| item_type:rate | 47 | 4.9 | 8.3 | 3.9 | 9.3 | -0.22 |
| item_type:share | 588 | 7.8 | 11.8 | 8.2 | 11.4 | 0.20 |
| source:andre_2024_climate_wtp | 125 | 49.7 | 30.1 | 27.2 | 16.9 | 0.69 |
| source:burden_ono_2020 | 51 | 10.7 | 9.9 | 11.6 | 10.0 | 1.00 |
| source:esri_2025_ireland | 7 | 13.5 | 10.9 | 16.2 | 15.2 | 0.89 |
| source:inflation_perceived_2025 | 45 | 4.6 | 8.4 | 3.9 | 8.6 | -0.22 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 4.5 | 9.8 | 5.9 | 8.8 | 0.19 |
| source:ipsos_perils_2024_report | 90 | 11.1 | 10.8 | 13.3 | 12.3 | 0.41 |
| source:kcl_mistaken_britain_2026 | 230 | 9.0 | 14.2 | 7.5 | 13.6 | 0.00 |
| source:moehring_2023_vaccine | 23 | 10.0 | 10.5 | 10.5 | 16.8 | -0.30 |
| source:moreincommon_2022_2023 | 53 | 16.9 | 23.0 | 18.0 | 21.9 | 0.35 |
| source:sparkman_2022_climate | 377 | 4.2 | 16.3 | 5.9 | 27.3 | 0.04 |
| source:yougov_2022_group_shares | 44 | 5.2 | 14.5 | 5.8 | 18.1 | 0.01 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1193 | 7% | 17% | 0.50 |
| item_type:perception_gap | 603 | 3% | 12% | 0.20 |
| item_type:rate | 47 | 15% | 64% | 0.79 |
| item_type:share | 588 | 10% | 22% | 0.53 |
| source:andre_2024_climate_wtp | 125 | 2% | 6% | -0.17 |
| source:burden_ono_2020 | 51 | 12% | 18% | 0.23 |
| source:esri_2025_ireland | 7 | 0% | 29% | 0.34 |
| source:inflation_perceived_2025 | 45 | 16% | 67% | 0.89 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 9% | 17% | 0.45 |
| source:ipsos_perils_2024_report | 90 | 14% | 28% | 0.75 |
| source:kcl_mistaken_britain_2026 | 230 | 10% | 27% | 0.69 |
| source:moehring_2023_vaccine | 23 | 9% | 39% | 0.46 |
| source:moreincommon_2022_2023 | 53 | 6% | 13% | 0.18 |
| source:sparkman_2022_climate | 377 | 3% | 10% | 0.42 |
| source:yougov_2022_group_shares | 44 | 9% | 20% | 0.84 |

## qwen3.8-27b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | official | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | public_guess | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | memory_check | 6190 | 99% | 0% | 1% | 0% | 0% |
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
| esri_2025_ireland | memory_check | 35 | 94% | 0% | 3% | 0% | 3% |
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
| kcl_mistaken_britain_2026 | plain | 1150 | 99% | 0% | 1% | 0% | 0% |
| kcl_mistaken_britain_2026 | official | 1150 | 98% | 0% | 1% | 0% | 1% |
| kcl_mistaken_britain_2026 | public_guess | 1150 | 100% | 0% | 0% | 0% | 0% |
| kcl_mistaken_britain_2026 | memory_check | 1150 | 94% | 0% | 4% | 0% | 2% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | public_guess | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | plain | 265 | 97% | 0% | 0% | 0% | 2% |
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
| kcl_mistaken_britain_2026 | 230 | 230 | 230 | 230 | 230 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 53 | 53 | 53 | 53 |
| sparkman_2022_climate | 377 | 377 | 377 | 377 | 377 |
| yougov_2022_group_shares | 44 | 44 | 44 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | -0.05 | [-0.19, 0.10] | -0.06 | 4.4 | 7.4 | 21.0 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | -0.01 | [-0.10, 0.10] | -0.01 | 2.0 | 5.5 | 16.2 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 1.02 | [-0.12, 1.65] | 0.38 | 31.5 | 12.2 | 8.5 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 1.21 | [0.87, 1.55] | 0.80 | 6.5 | 3.8 | 5.4 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.37 | [-0.00, 0.83] | 0.30 | 7.5 | 2.5 | 19.6 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 0.68 | [0.05, 1.33] | 0.47 | 1.7 | 1.8 | 3.3 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 0.25 | [-0.18, 0.71] | 0.22 | 1.5 | 1.0 | 1.1 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | 0.14 | [-0.74, 1.03] | 0.06 | 1.1 | 1.5 | 5.3 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 1.00 | [0.46, 1.62] | 0.52 | 3.0 | 3.0 | 4.3 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 1.15 | [0.92, 1.50] | 0.71 | 9.9 | 7.7 | 9.0 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 1.57 | [0.92, 2.11] | 0.86 | 24.6 | 19.6 | 11.9 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.05 | [-0.17, 0.08] | -0.12 | 2.2 | 8.6 | 24.0 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | 0.14 | [0.00, 0.40] | 0.47 | 3.2 | 10.8 | 7.3 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | -0.11 | [-0.68, 0.23] | -0.17 | 4.5 | 10.1 | 36.0 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 0.52 | [0.10, 0.98] | 0.51 | 5.8 | 8.3 | 19.2 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.48 | [0.27, 0.67] | 0.62 | 5.9 | 7.2 | 14.8 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 0.38 | [-0.10, 1.24] | 0.23 | 5.2 | 3.1 | 16.7 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.22 | [-0.10, 1.01] | 0.22 | 3.7 | 3.9 | 12.1 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 0.67 | [0.10, 1.52] | 0.34 | 5.5 | 3.0 | 10.5 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.00 | [-0.28, 0.30] | 0.00 | 4.5 | 3.1 | 7.9 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 1.13 | [0.85, 1.39] | 0.80 | 9.4 | 8.8 | 32.6 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.90 | [0.41, 1.55] | 0.36 | 8.7 | 3.7 | 12.3 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.41 | [0.28, 0.55] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 1.02 | [-0.09, 1.65] | | | | |
| pooled (item FE) | all share items | share | | 352 | 1.09 | [0.68, 1.45] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 0.13 | [0.07, 0.19] | 0.92 | -0.49 | 0.35 | -0.61 |
| item_type:perception_gap | 603 | 0.60 | [0.39, 0.86] | 0.43 | -0.07 | 0.12 | -0.41 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 588 | 0.07 | [0.01, 0.12] | 0.94 | -0.48 | 0.37 | -0.59 |
| source:andre_2024_climate_wtp | 125 | 1.86 | [1.30, 2.49] | -0.18 | -1.45 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | 0.44 | [0.25, 0.62] | 0.58 | -1.05 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 0.55 | [-0.14, 2.85] | 0.31 | -1.17 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 45 | 0.03 | [-0.34, 0.46] | 1.21 | -0.54 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.10 | [0.04, 0.17] | 0.92 | -0.32 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | -0.05 | [-0.18, 0.05] | 1.06 | 0.06 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 230 | -0.45 | [-0.70, -0.24] | 1.15 | -0.57 | 0.53 | -0.21 |
| source:moehring_2023_vaccine | 23 | 0.93 | [0.31, 1.45] | 0.42 | 1.07 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 53 | 0.04 | [-0.21, 0.24] | 0.99 | 0.47 | 0.07 | -0.28 |
| source:sparkman_2022_climate | 377 | 1.60 | [1.43, 1.77] | -0.07 | 0.84 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | -0.08 | [-0.20, 0.04] | 1.07 | 0.07 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 13.0 | 14.3 | 12.5 | 19.7 | 0.12 |
| item_type:perception_gap | 603 | 20.2 | 17.6 | 19.3 | 26.6 | 0.26 |
| item_type:rate | 47 | 2.8 | 8.9 | 3.2 | 8.7 | -0.03 |
| item_type:share | 588 | 5.6 | 10.9 | 5.6 | 12.7 | -0.01 |
| source:andre_2024_climate_wtp | 125 | 54.8 | 21.0 | 49.0 | 21.4 | 1.68 |
| source:burden_ono_2020 | 51 | 5.8 | 16.3 | 11.4 | 17.7 | -0.80 |
| source:esri_2025_ireland | 7 | 20.1 | 19.2 | 24.0 | 23.1 | 0.66 |
| source:inflation_perceived_2025 | 45 | 2.5 | 8.5 | 3.0 | 8.0 | -0.03 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 2.9 | 6.5 | 2.6 | 8.1 | 0.00 |
| source:ipsos_perils_2024_report | 90 | 5.5 | 15.0 | 5.1 | 14.4 | -0.01 |
| source:kcl_mistaken_britain_2026 | 230 | 8.2 | 11.3 | 8.3 | 15.7 | -0.14 |
| source:moehring_2023_vaccine | 23 | 16.8 | 19.2 | 11.5 | 19.0 | -0.75 |
| source:moreincommon_2022_2023 | 53 | 12.7 | 27.0 | 12.7 | 34.5 | -0.10 |
| source:sparkman_2022_climate | 377 | 10.4 | 15.1 | 10.8 | 27.1 | 0.23 |
| source:yougov_2022_group_shares | 44 | 4.0 | 15.6 | 3.7 | 19.1 | -0.01 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1193 | 8% | 23% | 0.66 |
| item_type:perception_gap | 603 | 4% | 11% | 0.22 |
| item_type:rate | 47 | 34% | 72% | 0.78 |
| item_type:share | 588 | 12% | 35% | 0.68 |
| source:andre_2024_climate_wtp | 125 | 6% | 22% | 0.01 |
| source:burden_ono_2020 | 51 | 2% | 6% | 0.07 |
| source:esri_2025_ireland | 7 | 29% | 57% | 0.37 |
| source:inflation_perceived_2025 | 45 | 33% | 71% | 0.71 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 11% | 44% | 0.73 |
| source:ipsos_perils_2024_report | 90 | 22% | 51% | 0.80 |
| source:kcl_mistaken_britain_2026 | 230 | 11% | 30% | 0.63 |
| source:moehring_2023_vaccine | 23 | 4% | 13% | 0.23 |
| source:moreincommon_2022_2023 | 53 | 11% | 25% | 0.37 |
| source:sparkman_2022_climate | 377 | 2% | 3% | 0.54 |
| source:yougov_2022_group_shares | 44 | 9% | 23% | 0.89 |
