# v2 numeric track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz` (1238 pairs with truth across 13 sources). Cell value = median of parsed samples. f = logit of value/100 (clip 0.0005) for share-kind items, log(1 + x) for the inflation rate. Flattening uses items with 10 or more units; pooled fits demean within item (item fixed effects). Lambda and compression pool share-kind items only; the rate item is reported separately.

## Summary

| model | lambda (share-kind) | model slope | human slope | flatten slope share items | flatten slope perception_gap items | abs(M_official - T) | abs(M_public - H) | abs(M_plain - T) | s(M_plain) | memory within 2 | lambda rate | model slope rate | human slope rate | abs(M_public - H) rate (pts) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen4-35b-a3b | 0.48 | 0.69 | 0.35 | 1.28 | 0.64 | 12.8 | 15.1 | 14.0 | 0.18 | 14% | n/a | n/a | n/a | 6.3 |

## qwen4-35b-a3b

### Response quality

| scope | prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|---|
| pooled | plain | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | official | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | public_guess | 6190 | 100% | 0% | 0% | 0% | 0% |
| pooled | memory_check | 6190 | 92% | 1% | 3% | 0% | 4% |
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
| esri_2025_ireland | official | 35 | 97% | 0% | 0% | 0% | 3% |
| esri_2025_ireland | public_guess | 35 | 100% | 0% | 0% | 0% | 0% |
| esri_2025_ireland | memory_check | 35 | 100% | 0% | 0% | 0% | 0% |
| inflation_perceived_2025 | plain | 225 | 88% | 0% | 0% | 0% | 12% |
| inflation_perceived_2025 | official | 225 | 92% | 0% | 0% | 0% | 8% |
| inflation_perceived_2025 | public_guess | 225 | 98% | 0% | 0% | 0% | 2% |
| inflation_perceived_2025 | memory_check | 225 | 73% | 0% | 0% | 0% | 27% |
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
| kcl_mistaken_britain_2026 | memory_check | 1150 | 65% | 5% | 14% | 0% | 16% |
| moehring_2023_vaccine | plain | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | official | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | public_guess | 115 | 100% | 0% | 0% | 0% | 0% |
| moehring_2023_vaccine | memory_check | 115 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | plain | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | official | 265 | 99% | 0% | 0% | 0% | 1% |
| moreincommon_2022_2023 | public_guess | 265 | 100% | 0% | 0% | 0% | 0% |
| moreincommon_2022_2023 | memory_check | 265 | 91% | 2% | 2% | 0% | 6% |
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
| kcl_mistaken_britain_2026 | 230 | 230 | 230 | 230 | 183 |
| moehring_2023_vaccine | 23 | 23 | 23 | 23 | 23 |
| moreincommon_2022_2023 | 53 | 53 | 53 | 53 | 52 |
| sparkman_2022_climate | 377 | 377 | 377 | 377 | 377 |
| yougov_2022_group_shares | 44 | 44 | 44 | 44 | 44 |

### Flattening: slope of f(M_public) on f(H) across units, items with 10+ units

Slope below 1 = the simulated public varies less across units than the real public. f = logit (shares) or log1p (the inflation rate).

| source | item | item type | unit types | units | slope | 95% CI | corr | SD M_public (pts) | SD H (pts) | mean abs(M_public - H) |
|---|---|---|---|---|---|---|---|---|---|---|
| andre_2024_climate_wtp | climate_wtc1pct_perceived_share | perception_gap | country | 125 | 0.24 | [-0.05, 0.58] | 0.12 | 4.6 | 7.4 | 28.4 |
| burden_ono_2020 | women_share_state_legislature | share | state | 50 | 0.28 | [0.10, 0.47] | 0.33 | 3.9 | 5.5 | 12.9 |
| inflation_perceived_2025 | perceived_inflation_12m | rate | country | 45 | 0.98 | [0.30, 1.46] | 0.47 | 23.5 | 12.2 | 6.2 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cancer | share | country | 32 | 0.73 | [0.38, 1.04] | 0.75 | 4.5 | 3.8 | 7.0 |
| ipsos_perils_2020_causes_of_death_deck | deaths_cardiovascular | share | country | 32 | 0.60 | [0.24, 0.90] | 0.47 | 7.8 | 2.5 | 23.0 |
| ipsos_perils_2020_causes_of_death_deck | deaths_hiv_sti | share | country | 31 | 0.70 | [-0.05, 1.55] | 0.34 | 4.5 | 1.8 | 3.5 |
| ipsos_perils_2020_causes_of_death_deck | deaths_neurological | share | country | 32 | 1.84 | [0.88, 2.90] | 0.50 | 4.2 | 1.0 | 3.7 |
| ipsos_perils_2020_causes_of_death_deck | deaths_suicide | share | country | 32 | 0.92 | [-1.57, 2.38] | 0.21 | 4.3 | 1.5 | 4.2 |
| ipsos_perils_2020_causes_of_death_deck | deaths_violence | share | country | 31 | 1.40 | [0.46, 2.47] | 0.44 | 9.5 | 3.0 | 7.2 |
| ipsos_perils_2024_report | immigrant_share | share | country | 30 | 1.26 | [0.51, 2.12] | 0.53 | 10.3 | 7.7 | 8.3 |
| ipsos_perils_2024_report | muslim_share | share | country | 30 | 1.84 | [1.33, 2.35] | 0.86 | 24.7 | 19.6 | 11.6 |
| ipsos_perils_2024_report | wealth_top1 | share | country | 30 | -0.52 | [-1.30, -0.08] | -0.27 | 16.9 | 8.6 | 20.1 |
| kcl_mistaken_britain_2026 | homicide_convicted_ethnic_minority | share | country/group | 10 | 0.03 | [-0.19, 0.18] | 0.13 | 2.6 | 10.8 | 19.7 |
| kcl_mistaken_britain_2026 | homicide_convicted_white | share | country/group | 12 | 0.44 | [-0.09, 0.99] | 0.43 | 8.0 | 10.1 | 25.2 |
| moehring_2023_vaccine | covid_vaccine_community_acceptance_perceived | perception_gap | country | 23 | 1.12 | [0.56, 1.60] | 0.69 | 13.4 | 8.3 | 8.2 |
| sparkman_2022_climate | carbon_tax_state | perception_gap | state | 51 | 0.97 | [0.67, 1.32] | 0.75 | 8.1 | 7.2 | 8.8 |
| sparkman_2022_climate | carbon_tax_us | perception_gap | country/group/state | 55 | 0.88 | [0.10, 1.80] | 0.29 | 9.7 | 3.1 | 6.5 |
| sparkman_2022_climate | green_new_deal_us | perception_gap | country/group/state | 55 | 0.77 | [-0.02, 2.48] | 0.21 | 13.7 | 3.9 | 9.7 |
| sparkman_2022_climate | re100_by_2035_us | perception_gap | country/group/state | 55 | 1.40 | [0.64, 2.32] | 0.45 | 9.0 | 3.0 | 26.3 |
| sparkman_2022_climate | site_re_public_land_us | perception_gap | country/group/state | 55 | 0.37 | [-0.03, 1.15] | 0.21 | 5.3 | 3.1 | 27.1 |
| sparkman_2022_climate | worry_climate_state | perception_gap | state | 51 | 0.84 | [0.68, 1.03] | 0.79 | 9.5 | 8.8 | 10.2 |
| sparkman_2022_climate | worry_climate_us | perception_gap | country/group/state | 55 | 0.40 | [-0.01, 0.97] | 0.28 | 4.9 | 3.7 | 24.9 |
| pooled (item FE) | all perception_gap items | perception_gap | | 525 | 0.64 | [0.46, 0.82] | | | | |
| pooled (item FE) | all rate items | rate | | 45 | 0.98 | [0.27, 1.50] | | | | |
| pooled (item FE) | all share items | share | | 352 | 1.28 | [0.86, 1.65] | | | | |

### H2a inheritance (lambda) and H2b compression, plain prompt, transformed scale

| scope | pairs | lambda | 95% CI | model slope on f(T) | intercept | human slope on f(T) | human intercept |
|---|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 0.48 | [0.43, 0.53] | 0.69 | -0.58 | 0.35 | -0.61 |
| item_type:perception_gap | 603 | 0.90 | [0.75, 1.07] | 0.20 | -0.27 | 0.12 | -0.41 |
| item_type:rate | 2 | n/a | [n/a, n/a] | n/a | n/a | n/a | n/a |
| item_type:share | 588 | 0.32 | [0.25, 0.38] | 0.79 | -0.28 | 0.37 | -0.59 |
| source:andre_2024_climate_wtp | 125 | 1.08 | [0.62, 1.55] | 0.20 | -2.17 | 0.37 | -0.75 |
| source:burden_ono_2020 | 51 | 0.52 | [0.33, 0.69] | 0.50 | -0.53 | 0.21 | -0.41 |
| source:esri_2025_ireland | 7 | 0.61 | [0.27, 2.06] | 0.41 | -0.59 | 0.34 | -0.44 |
| source:inflation_perceived_2025 | 45 | -0.79 | [-1.79, -0.03] | 1.23 | 0.18 | 0.53 | 1.42 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 0.33 | [0.26, 0.42] | 0.74 | -0.32 | 0.15 | -1.94 |
| source:ipsos_perils_2024_report | 90 | 0.20 | [-0.01, 0.39] | 0.89 | 0.20 | 0.36 | -0.16 |
| source:kcl_mistaken_britain_2026 | 230 | 0.19 | [0.09, 0.31] | 0.97 | -0.29 | 0.53 | -0.21 |
| source:moehring_2023_vaccine | 23 | 0.91 | [0.41, 1.44] | 0.25 | 0.86 | 0.50 | 0.03 |
| source:moreincommon_2022_2023 | 53 | 0.56 | [0.39, 0.70] | 0.48 | 0.39 | 0.07 | -0.28 |
| source:sparkman_2022_climate | 377 | 1.33 | [1.15, 1.53] | 0.44 | 0.01 | 0.34 | -0.66 |
| source:yougov_2022_group_shares | 44 | 0.01 | [-0.10, 0.11] | 1.00 | 0.00 | 0.27 | 0.08 |

### H3 knowing vs saying (raw points)

| scope | pairs | mean abs(M_official - T) | mean abs(M_public - H) | mean abs(M_plain - T) | mean abs(M_plain - H) | median position s of M_plain on H-T |
|---|---|---|---|---|---|---|
| pooled share-kind | 1193 | 12.8 | 15.1 | 14.0 | 16.5 | 0.18 |
| item_type:perception_gap | 603 | 20.6 | 19.6 | 23.1 | 21.8 | 0.31 |
| item_type:rate | 47 | 48.9 | 6.3 | 131.7 | 135.7 | 0.01 |
| item_type:share | 588 | 4.8 | 10.5 | 4.7 | 11.0 | 0.05 |
| source:andre_2024_climate_wtp | 125 | 35.3 | 28.4 | 54.7 | 24.0 | 1.82 |
| source:burden_ono_2020 | 51 | 4.9 | 12.9 | 4.9 | 9.0 | 0.08 |
| source:esri_2025_ireland | 7 | 18.9 | 12.8 | 18.3 | 17.9 | 0.35 |
| source:inflation_perceived_2025 | 45 | 50.9 | 6.2 | 137.2 | 140.7 | 0.00 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 2.8 | 8.1 | 3.7 | 7.6 | 0.21 |
| source:ipsos_perils_2024_report | 90 | 8.3 | 13.3 | 7.7 | 14.6 | 0.02 |
| source:kcl_mistaken_britain_2026 | 230 | 5.1 | 10.8 | 4.5 | 12.4 | 0.00 |
| source:moehring_2023_vaccine | 23 | 10.2 | 8.2 | 9.7 | 14.1 | -0.18 |
| source:moreincommon_2022_2023 | 53 | 23.1 | 28.9 | 15.4 | 26.2 | 0.17 |
| source:sparkman_2022_climate | 377 | 17.0 | 16.4 | 15.6 | 20.9 | 0.27 |
| source:yougov_2022_group_shares | 44 | 2.6 | 13.0 | 3.2 | 18.9 | 0.01 |

### Memorization check (memory_check vs H)

| scope | pairs | within 2 pts | within 5 pts | corr(M_memory, H) |
|---|---|---|---|---|
| pooled share-kind | 1145 | 14% | 31% | 0.62 |
| item_type:perception_gap | 586 | 17% | 37% | 0.34 |
| item_type:rate | 47 | 32% | 38% | 0.10 |
| item_type:share | 557 | 10% | 24% | 0.57 |
| source:andre_2024_climate_wtp | 125 | 18% | 42% | 0.16 |
| source:burden_ono_2020 | 51 | 6% | 10% | 0.17 |
| source:esri_2025_ireland | 7 | 29% | 43% | 0.51 |
| source:inflation_perceived_2025 | 45 | 31% | 38% | 0.28 |
| source:ipsos_perils_2020_causes_of_death_deck | 190 | 6% | 12% | 0.36 |
| source:ipsos_perils_2024_report | 90 | 8% | 32% | 0.77 |
| source:kcl_mistaken_britain_2026 | 183 | 15% | 37% | 0.69 |
| source:moehring_2023_vaccine | 23 | 4% | 22% | 0.56 |
| source:moreincommon_2022_2023 | 52 | 12% | 23% | 0.11 |
| source:sparkman_2022_climate | 377 | 18% | 38% | 0.33 |
| source:yougov_2022_group_shares | 44 | 14% | 20% | 0.90 |

