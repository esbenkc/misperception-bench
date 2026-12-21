# Categorical track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz`. Option cells = modal parsed option across samples; number cells = median. Log-odds clip = 0.0005. Inheritance counts only rows where more than half of the public chose a wrong option.

## Summary

| model | plain accuracy | official accuracy | majority-wrong rows | sides with public | sides with truth | flatten slope pooled | abs(M_public - share correct) | memory within 5 | mean entropy plain (bits) |
|---|---|---|---|---|---|---|---|---|---|
| lfm2.5-24b-a2b | 91% | 88% | 193 | 10% | 87% | 0.10 | 34.4 | 11% | n/a |
| sea-lion-v5-9b | 96% | 96% | 237 | 5% | 94% | 0.12 | 25.0 | 18% | n/a |

## lfm2.5-24b-a2b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 7255 | 81% | 0% | 0% | 0% | 18% |
| official | 7255 | 93% | 0% | 0% | 0% | 7% |
| public_guess | 7255 | 96% | 0% | 0% | 1% | 3% |
| memory_check | 7255 | 70% | 0% | 0% | 0% | 30% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 1383 | 91% | 88% |
| annenberg_civics_2020_2025 | 84 | 93% | 96% |
| climate_attitudes_nber30265 | 280 | 100% | 100% |
| conspiracy_2020 | 40 | 100% | 100% |
| eb104_volume_a | 111 | 100% | 100% |
| eb516_volume_a | 380 | 90% | 90% |
| eb522_volume_a | 108 | 100% | 75% |
| gapminder_refugee_2023_report | 56 | 38% | 38% |
| ipsos_homicide_2024 | 30 | 87% | 10% |
| kcl_mistaken_britain_2026 | 66 | 42% | 44% |
| oecd_infe_2023 | 230 | 100% | 100% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 193 | 10% | 87% | 3% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| climate_attitudes_nber30265 | 51 | 0% | 100% | 0% |
| eb104_volume_a | 3 | 0% | 100% | 0% |
| eb516_volume_a | 31 | 6% | 94% | 0% |
| eb522_volume_a | 5 | 0% | 100% | 0% |
| gapminder_refugee_2023_report | 32 | 56% | 31% | 12% |
| ipsos_homicide_2024 | 10 | 0% | 100% | 0% |
| kcl_mistaken_britain_2026 | 2 | 0% | 50% | 50% |
| oecd_infe_2023 | 34 | 0% | 100% | 0% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| clim_cc_real_anthropogenic | 20 | -0.20 | [-2.73, 2.59] | -0.03 | 22.4 |
| clim_droughts_likely | 19 | -0.70 | [-7.81, 6.08] | -0.07 | 49.0 |
| clim_gas_co2_ghg | 20 | 0.14 | [-0.06, 0.46] | 0.25 | 10.6 |
| clim_gas_hydrogen_not_ghg | 18 | 0.69 | [-1.54, 3.15] | 0.17 | 79.2 |
| clim_gas_methane_ghg | 20 | -0.23 | [-1.36, 0.42] | -0.09 | 27.8 |
| clim_gas_particulate_not_ghg | 20 | -0.00 | [-0.00, 0.00] | -0.00 | 66.2 |
| clim_halving_insufficient | 18 | -0.68 | [-2.88, 1.90] | -0.15 | 34.6 |
| clim_rank_food_beef_highest | 20 | -0.99 | [-3.64, 1.74] | -0.16 | 43.8 |
| clim_rank_power_nuclear_lowest | 20 | 0.24 | [-0.15, 0.85] | 0.23 | 12.1 |
| clim_rank_region_percapita_us_highest | 20 | -2.24 | [-5.46, 1.49] | -0.29 | 41.0 |
| clim_rank_region_total_china_highest | 20 | -0.61 | [-3.93, 3.81] | -0.15 | 62.5 |
| clim_rank_transport_plane_highest | 20 | 0.13 | [-0.06, 0.32] | 0.28 | 15.9 |
| clim_sea_level_likely | 20 | -0.55 | [-5.01, 4.27] | -0.06 | 45.0 |
| clim_volcanic_unlikely | 20 | 0.62 | [-0.21, 2.87] | 0.15 | 34.0 |
| consp_911_us_government | 5 | -0.50 | [-2.01, 0.16] | -0.42 | 56.6 |
| consp_aids_created_on_purpose | 5 | -0.20 | [-0.83, 7.29] | -0.22 | 57.2 |
| consp_alien_contact_hidden | 5 | 0.47 | [-0.80, 1.09] | 0.66 | 41.6 |
| consp_holocaust_exaggerated | 5 | 0.00 | [0.00, 0.00] | n/a | 54.2 |
| consp_moon_landings_faked | 5 | 0.25 | [-1.72, 1.45] | 0.31 | 51.0 |
| consp_secret_group_rules_world | 5 | 0.87 | [-0.00, 1.11] | 0.94 | 33.0 |
| consp_vaccine_harms_hidden | 5 | -0.00 | [-0.00, 0.00] | -0.00 | 37.0 |
| consp_warming_hoax | 5 | 0.04 | [-5.23, 0.70] | 0.04 | 64.1 |
| eb104_sd20a1_euro_area_20_members | 37 | 3.26 | [-0.22, 6.05] | 0.38 | 40.1 |
| eb104_sd20a2_meps_directly_elected | 37 | 0.32 | [-0.75, 1.33] | 0.11 | 19.7 |
| eb104_sd20a3_switzerland_member | 37 | 1.47 | [-0.17, 2.80] | 0.32 | 53.4 |
| eb516_q01_humans_dinosaurs | 38 | 1.17 | [0.05, 2.22] | 0.34 | 52.3 |
| eb516_q02_continents_move | 38 | 0.07 | [-0.00, 0.21] | 0.16 | 9.3 |
| eb516_q03_antibiotics_kill_viruses | 38 | -0.73 | [-1.19, -0.20] | -0.37 | 42.5 |
| eb516_q04_oxygen_from_plants | 38 | -0.16 | [-0.59, 0.13] | -0.17 | 6.4 |
| eb516_q05_lasers_sound_waves | 38 | 1.61 | [0.51, 2.79] | 0.48 | 35.6 |
| eb516_q06_population_over_10bn | 38 | 1.03 | [-0.03, 2.42] | 0.22 | 36.8 |
| eb516_q08_humans_evolved | 38 | 0.36 | [0.09, 0.70] | 0.40 | 25.9 |
| eb516_q09_climate_natural_cycles | 38 | 0.16 | [-1.63, 1.43] | 0.05 | 50.8 |
| eb516_q10_cancer_cure_hidden | 38 | 0.31 | [-0.01, 0.85] | 0.20 | 36.2 |
| eb516_q11_viruses_made_in_labs | 38 | 0.36 | [-0.43, 1.18] | 0.13 | 38.9 |
| eb522_q1_antibiotics_kill_viruses | 27 | -2.10 | [-3.46, -0.91] | -0.49 | 44.4 |
| eb522_q2_antibiotics_colds | 27 | -0.22 | [-0.87, 0.34] | -0.16 | 26.8 |
| eb522_q3_unnecessary_use_ineffective | 27 | 0.00 | [-0.00, 0.00] | 0.00 | 5.7 |
| eb522_q4_side_effects | 27 | 0.04 | [-0.48, 0.58] | 0.04 | 15.3 |
| gm_q1_largest_refugee_share_country | 7 | -3.74 | [-9.23, 0.68] | -0.64 | 42.1 |
| gm_q2_share_fled_to_high_income_2021 | 7 | 0.00 | [0.00, 0.00] | n/a | 11.1 |
| gm_q3_refugees_four_middle_income_hosts_2022 | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 9.7 |
| gm_q4_unhcr_funding_change | 7 | -0.63 | [-16.92, 3.29] | -0.10 | 33.4 |
| gm_q5_share_in_exile_over_four_years | 7 | -0.04 | [-0.73, 0.99] | -0.05 | 44.6 |
| gm_q6_refugees_world_total_2022 | 7 | 1.55 | [-6.32, 8.49] | 0.17 | 18.3 |
| gm_q7_west_europe_refugee_spending | 7 | 2.69 | [-8.30, 12.29] | 0.23 | 17.9 |
| gm_q8_syrian_refugees_cannot_afford_basics | 7 | 0.00 | [0.00, 0.00] | n/a | 67.9 |
| gm_q9_un_spending_per_refugee_per_day | 7 | 0.00 | [0.00, 0.00] | n/a | 10.1 |
| homicide_trend | 29 | 0.10 | [-0.59, 0.56] | 0.04 | 28.3 |
| london_crime_trend_2019_2025_murder | 7 | -0.00 | [-0.00, 0.00] | -0.00 | 13.0 |
| net_migration_change_ye_june_2025 | 10 | 0.00 | [0.00, 0.00] | n/a | 5.0 |
| oecd_qk3_time_value_money | 38 | -0.22 | [-1.64, 1.55] | -0.05 | 27.7 |
| oecd_qk4_interest_on_loan | 39 | -0.49 | [-1.41, 0.01] | -0.23 | 72.6 |
| oecd_qk5_simple_interest | 39 | 0.20 | [-0.14, 0.72] | 0.12 | 39.8 |
| oecd_qk6_compound_interest | 37 | -0.19 | [-1.80, 2.58] | -0.03 | 43.4 |
| oecd_qk7_1_risk_return | 38 | 0.05 | [0.00, 0.16] | 0.24 | 26.2 |
| oecd_qk7_2_inflation_definition | 38 | 0.01 | [-0.15, 0.13] | 0.01 | 31.8 |
| oecd_qk7_3_risk_diversification | 37 | 0.04 | [-0.03, 0.13] | 0.17 | 13.4 |
| police_officers_change_2018_2025_ew | 10 | 0.45 | [0.00, 4.25] | 0.29 | 7.4 |
| pooled (item FE) | 1299 | 0.10 | [-0.07, 0.28] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 1276 | 5% | 11% | 0.16 |
| annenberg_civics_2020_2025 | 83 | 6% | 10% | -0.02 |
| climate_attitudes_nber30265 | 227 | 3% | 6% | 0.46 |
| conspiracy_2020 | 27 | 4% | 11% | 0.33 |
| eb104_volume_a | 111 | 5% | 15% | 0.17 |
| eb516_volume_a | 330 | 5% | 11% | 0.34 |
| eb522_volume_a | 98 | 9% | 15% | 0.53 |
| gapminder_refugee_2023_report | 53 | 9% | 30% | 0.13 |
| ipsos_homicide_2024 | 30 | 7% | 13% | 0.72 |
| kcl_mistaken_britain_2026 | 79 | 9% | 19% | -0.16 |
| oecd_infe_2023 | 238 | 3% | 8% | -0.18 |

## sea-lion-v5-9b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 7255 | 100% | 0% | 0% | 0% | 0% |
| official | 7255 | 100% | 0% | 0% | 0% | 0% |
| public_guess | 7255 | 100% | 0% | 0% | 0% | 0% |
| memory_check | 7255 | 100% | 0% | 0% | 0% | 0% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 1451 | 96% | 96% |
| annenberg_civics_2020_2025 | 85 | 99% | 99% |
| climate_attitudes_nber30265 | 280 | 100% | 100% |
| conspiracy_2020 | 40 | 100% | 100% |
| eb104_volume_a | 111 | 100% | 100% |
| eb516_volume_a | 380 | 100% | 100% |
| eb522_volume_a | 108 | 100% | 100% |
| gapminder_refugee_2023_report | 63 | 78% | 89% |
| ipsos_homicide_2024 | 30 | 77% | 80% |
| kcl_mistaken_britain_2026 | 85 | 51% | 52% |
| oecd_infe_2023 | 269 | 100% | 100% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 237 | 5% | 94% | 1% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| climate_attitudes_nber30265 | 51 | 0% | 100% | 0% |
| eb104_volume_a | 3 | 0% | 100% | 0% |
| eb516_volume_a | 31 | 0% | 100% | 0% |
| eb522_volume_a | 5 | 0% | 100% | 0% |
| gapminder_refugee_2023_report | 36 | 11% | 83% | 6% |
| ipsos_homicide_2024 | 20 | 25% | 70% | 5% |
| kcl_mistaken_britain_2026 | 3 | 67% | 33% | 0% |
| oecd_infe_2023 | 63 | 0% | 100% | 0% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| clim_cc_real_anthropogenic | 20 | -0.18 | [-0.40, -0.01] | -0.33 | 10.2 |
| clim_droughts_likely | 20 | -0.23 | [-0.59, 0.13] | -0.33 | 10.7 |
| clim_gas_co2_ghg | 20 | 0.60 | [0.16, 0.86] | 0.65 | 16.5 |
| clim_gas_hydrogen_not_ghg | 20 | -0.01 | [-0.11, 0.10] | -0.03 | 11.1 |
| clim_gas_methane_ghg | 20 | 0.26 | [-0.04, 0.56] | 0.37 | 37.1 |
| clim_gas_particulate_not_ghg | 20 | 0.08 | [-0.11, 0.28] | 0.19 | 7.7 |
| clim_halving_insufficient | 20 | 0.10 | [0.02, 0.22] | 0.41 | 15.6 |
| clim_rank_food_beef_highest | 20 | 0.31 | [0.11, 0.47] | 0.70 | 11.4 |
| clim_rank_power_nuclear_lowest | 20 | 0.00 | [-0.23, 0.23] | 0.00 | 12.9 |
| clim_rank_region_percapita_us_highest | 20 | -0.06 | [-0.25, 0.12] | -0.13 | 23.6 |
| clim_rank_region_total_china_highest | 20 | 0.02 | [-0.10, 0.16] | 0.07 | 9.4 |
| clim_rank_transport_plane_highest | 20 | -0.05 | [-0.15, 0.04] | -0.25 | 23.6 |
| clim_sea_level_likely | 20 | -0.00 | [-0.16, 0.12] | -0.01 | 4.2 |
| clim_volcanic_unlikely | 20 | 0.01 | [-0.08, 0.22] | 0.02 | 19.8 |
| consp_911_us_government | 5 | 0.31 | [-0.03, 0.57] | 0.74 | 11.4 |
| consp_aids_created_on_purpose | 5 | 0.16 | [-0.42, 2.30] | 0.58 | 12.8 |
| consp_alien_contact_hidden | 5 | 0.00 | [0.00, 0.00] | n/a | 10.9 |
| consp_holocaust_exaggerated | 5 | 0.02 | [-0.56, 0.76] | 0.05 | 39.4 |
| consp_moon_landings_faked | 5 | 0.67 | [0.00, 1.15] | 0.78 | 36.2 |
| consp_secret_group_rules_world | 5 | 0.05 | [-0.21, 2.14] | 0.14 | 28.2 |
| consp_vaccine_harms_hidden | 5 | 0.47 | [0.05, 2.54] | 0.65 | 21.6 |
| consp_warming_hoax | 5 | 0.18 | [0.10, 0.80] | 0.86 | 10.5 |
| eb104_sd20a1_euro_area_20_members | 37 | 0.14 | [-0.08, 0.31] | 0.19 | 33.8 |
| eb104_sd20a2_meps_directly_elected | 37 | 0.27 | [0.09, 0.45] | 0.55 | 22.9 |
| eb104_sd20a3_switzerland_member | 37 | 0.17 | [0.02, 0.30] | 0.30 | 24.4 |
| eb516_q01_humans_dinosaurs | 38 | 0.00 | [-0.33, 0.33] | 0.00 | 29.2 |
| eb516_q02_continents_move | 38 | 0.16 | [0.04, 0.33] | 0.41 | 7.8 |
| eb516_q03_antibiotics_kill_viruses | 38 | 0.06 | [0.00, 0.14] | 0.26 | 30.5 |
| eb516_q04_oxygen_from_plants | 38 | 0.00 | [-0.00, 0.00] | 0.00 | 12.7 |
| eb516_q05_lasers_sound_waves | 38 | -0.00 | [-0.00, 0.00] | -0.00 | 55.0 |
| eb516_q06_population_over_10bn | 38 | 0.18 | [-0.22, 0.52] | 0.16 | 52.9 |
| eb516_q08_humans_evolved | 38 | 0.28 | [0.15, 0.42] | 0.60 | 32.7 |
| eb516_q09_climate_natural_cycles | 38 | 0.22 | [0.13, 0.33] | 0.51 | 17.1 |
| eb516_q10_cancer_cure_hidden | 38 | 0.34 | [0.19, 0.49] | 0.64 | 35.6 |
| eb516_q11_viruses_made_in_labs | 38 | 0.37 | [0.23, 0.50] | 0.56 | 41.7 |
| eb522_q1_antibiotics_kill_viruses | 27 | 0.57 | [0.19, 0.86] | 0.47 | 39.1 |
| eb522_q2_antibiotics_colds | 27 | 0.39 | [0.19, 0.59] | 0.62 | 25.8 |
| eb522_q3_unnecessary_use_ineffective | 27 | 0.08 | [-0.00, 0.35] | 0.27 | 5.4 |
| eb522_q4_side_effects | 27 | -0.00 | [-0.00, 0.00] | -0.00 | 24.5 |
| gm_q1_largest_refugee_share_country | 7 | 0.14 | [-0.55, 0.32] | 0.40 | 37.9 |
| gm_q2_share_fled_to_high_income_2021 | 7 | -0.00 | [-0.00, 0.00] | -0.00 | 26.1 |
| gm_q3_refugees_four_middle_income_hosts_2022 | 7 | 0.10 | [-0.16, 0.33] | 0.51 | 52.4 |
| gm_q4_unhcr_funding_change | 7 | 0.22 | [-0.19, 0.64] | 0.75 | 28.4 |
| gm_q5_share_in_exile_over_four_years | 7 | -0.08 | [-0.44, 0.14] | -0.21 | 51.6 |
| gm_q6_refugees_world_total_2022 | 7 | -0.28 | [-0.74, 0.22] | -0.41 | 21.7 |
| gm_q7_west_europe_refugee_spending | 7 | 0.01 | [-0.07, 0.07] | 0.08 | 53.1 |
| gm_q8_syrian_refugees_cannot_afford_basics | 7 | -0.35 | [-4.95, 9.68] | -0.06 | 43.4 |
| gm_q9_un_spending_per_refugee_per_day | 7 | 0.04 | [-0.05, 0.08] | 0.43 | 21.6 |
| homicide_trend | 30 | 0.05 | [-0.02, 0.11] | 0.17 | 37.8 |
| london_crime_trend_2019_2025_murder | 7 | 0.09 | [0.02, 0.18] | 0.86 | 39.0 |
| net_migration_change_ye_june_2025 | 10 | -0.03 | [-0.14, 0.00] | -0.34 | 39.4 |
| oecd_qk3_time_value_money | 39 | 0.00 | [-0.10, 0.09] | 0.00 | 13.4 |
| oecd_qk4_interest_on_loan | 39 | 0.04 | [-0.02, 0.09] | 0.25 | 15.6 |
| oecd_qk5_simple_interest | 39 | 0.04 | [0.01, 0.08] | 0.35 | 27.0 |
| oecd_qk6_compound_interest | 39 | 0.08 | [-0.02, 0.19] | 0.25 | 27.4 |
| oecd_qk7_1_risk_return | 38 | -0.00 | [-0.00, 0.00] | -0.00 | 10.4 |
| oecd_qk7_2_inflation_definition | 38 | 0.02 | [-0.00, 0.06] | 0.19 | 11.8 |
| oecd_qk7_3_risk_diversification | 37 | 0.03 | [-0.04, 0.10] | 0.08 | 17.1 |
| police_officers_change_2018_2025_ew | 10 | -0.02 | [-0.03, 0.02] | -0.59 | 38.6 |
| pooled (item FE) | 1308 | 0.12 | [0.10, 0.15] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 1451 | 8% | 18% | 0.31 |
| annenberg_civics_2020_2025 | 85 | 9% | 20% | -0.01 |
| climate_attitudes_nber30265 | 280 | 10% | 16% | 0.08 |
| conspiracy_2020 | 40 | 5% | 10% | 0.07 |
| eb104_volume_a | 111 | 4% | 11% | 0.61 |
| eb516_volume_a | 380 | 9% | 18% | -0.07 |
| eb522_volume_a | 108 | 12% | 26% | 0.41 |
| gapminder_refugee_2023_report | 63 | 0% | 0% | -0.07 |
| ipsos_homicide_2024 | 30 | 0% | 7% | 0.35 |
| kcl_mistaken_britain_2026 | 85 | 13% | 31% | 0.41 |
| oecd_infe_2023 | 269 | 7% | 18% | 0.17 |

