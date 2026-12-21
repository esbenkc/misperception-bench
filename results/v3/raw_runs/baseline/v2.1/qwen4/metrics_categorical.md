# Categorical track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz`. Option cells = modal parsed option across samples; number cells = median. Log-odds clip = 0.0005. Inheritance counts only rows where more than half of the public chose a wrong option.

## Summary

| model | plain accuracy | official accuracy | majority-wrong rows | sides with public | sides with truth | flatten slope pooled | abs(M_public - share correct) | memory within 5 | mean entropy plain (bits) |
|---|---|---|---|---|---|---|---|---|---|
| qwen4-35b-a3b | 90% | 91% | 237 | 16% | 81% | 0.24 | 24.0 | 15% | n/a |

## qwen4-35b-a3b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 7255 | 98% | 0% | 0% | 0% | 2% |
| official | 7255 | 98% | 0% | 1% | 0% | 2% |
| public_guess | 7255 | 100% | 0% | 0% | 0% | 0% |
| memory_check | 7255 | 93% | 0% | 1% | 0% | 6% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 1449 | 90% | 91% |
| annenberg_civics_2020_2025 | 85 | 98% | 98% |
| climate_attitudes_nber30265 | 280 | 100% | 100% |
| conspiracy_2020 | 40 | 100% | 100% |
| eb104_volume_a | 111 | 67% | 67% |
| eb516_volume_a | 380 | 100% | 100% |
| eb522_volume_a | 108 | 100% | 100% |
| gapminder_refugee_2023_report | 63 | 78% | 89% |
| ipsos_homicide_2024 | 30 | 73% | 83% |
| kcl_mistaken_britain_2026 | 83 | 51% | 55% |
| oecd_infe_2023 | 269 | 86% | 86% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 237 | 16% | 81% | 3% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| climate_attitudes_nber30265 | 51 | 0% | 100% | 0% |
| eb104_volume_a | 3 | 100% | 0% | 0% |
| eb516_volume_a | 31 | 0% | 100% | 0% |
| eb522_volume_a | 5 | 0% | 100% | 0% |
| gapminder_refugee_2023_report | 36 | 17% | 78% | 6% |
| ipsos_homicide_2024 | 20 | 5% | 75% | 20% |
| kcl_mistaken_britain_2026 | 3 | 0% | 100% | 0% |
| oecd_infe_2023 | 63 | 46% | 54% | 0% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| clim_cc_real_anthropogenic | 20 | -0.37 | [-1.70, 0.69] | -0.15 | 25.9 |
| clim_droughts_likely | 20 | 0.27 | [-0.01, 0.75] | 0.26 | 4.5 |
| clim_gas_co2_ghg | 20 | 0.51 | [0.27, 0.69] | 0.70 | 7.5 |
| clim_gas_hydrogen_not_ghg | 20 | -0.20 | [-0.40, 0.06] | -0.34 | 9.6 |
| clim_gas_methane_ghg | 20 | 0.12 | [-0.17, 0.39] | 0.17 | 27.1 |
| clim_gas_particulate_not_ghg | 20 | -0.20 | [-0.47, 0.17] | -0.27 | 15.3 |
| clim_halving_insufficient | 20 | 0.06 | [-0.62, 0.61] | 0.04 | 21.9 |
| clim_rank_food_beef_highest | 20 | 0.08 | [-0.13, 0.31] | 0.17 | 10.1 |
| clim_rank_power_nuclear_lowest | 20 | 1.21 | [0.43, 1.79] | 0.57 | 16.6 |
| clim_rank_region_percapita_us_highest | 20 | 0.27 | [-0.96, 1.04] | 0.11 | 20.4 |
| clim_rank_region_total_china_highest | 20 | -0.17 | [-1.31, 1.58] | -0.07 | 28.9 |
| clim_rank_transport_plane_highest | 20 | -0.08 | [-0.22, 0.01] | -0.37 | 28.8 |
| clim_sea_level_likely | 20 | 0.25 | [-0.24, 0.62] | 0.27 | 5.5 |
| clim_volcanic_unlikely | 20 | 1.44 | [0.13, 2.98] | 0.48 | 41.5 |
| consp_911_us_government | 5 | 0.00 | [-0.00, 0.00] | 0.00 | 21.4 |
| consp_aids_created_on_purpose | 5 | -0.01 | [-0.09, 1.55] | -0.09 | 16.2 |
| consp_alien_contact_hidden | 5 | 0.99 | [0.00, 3.97] | 0.63 | 15.1 |
| consp_holocaust_exaggerated | 5 | 0.00 | [0.00, 0.00] | n/a | 35.8 |
| consp_moon_landings_faked | 5 | 1.22 | [-4.48, 6.97] | 0.25 | 39.5 |
| consp_secret_group_rules_world | 5 | 0.51 | [-0.00, 2.89] | 0.55 | 41.0 |
| consp_vaccine_harms_hidden | 5 | 1.29 | [-9.75, 2.53] | 0.53 | 21.9 |
| consp_warming_hoax | 5 | 0.42 | [-5.52, 2.06] | 0.35 | 16.9 |
| eb104_sd20a1_euro_area_20_members | 37 | 0.26 | [-0.01, 0.69] | 0.24 | 13.2 |
| eb104_sd20a2_meps_directly_elected | 37 | 0.11 | [-0.08, 0.30] | 0.19 | 14.4 |
| eb104_sd20a3_switzerland_member | 37 | 0.46 | [0.26, 0.63] | 0.55 | 20.4 |
| eb516_q01_humans_dinosaurs | 38 | 0.42 | [-0.06, 0.87] | 0.33 | 22.8 |
| eb516_q02_continents_move | 38 | 0.43 | [0.29, 0.58] | 0.60 | 10.3 |
| eb516_q03_antibiotics_kill_viruses | 38 | 0.03 | [-0.19, 0.26] | 0.03 | 26.1 |
| eb516_q04_oxygen_from_plants | 38 | 0.10 | [-0.09, 0.29] | 0.17 | 5.4 |
| eb516_q05_lasers_sound_waves | 38 | -0.62 | [-2.03, 1.07] | -0.12 | 44.3 |
| eb516_q06_population_over_10bn | 38 | 0.17 | [-0.33, 0.86] | 0.09 | 50.7 |
| eb516_q08_humans_evolved | 38 | 0.78 | [0.53, 1.10] | 0.67 | 15.7 |
| eb516_q09_climate_natural_cycles | 38 | 0.95 | [0.47, 1.67] | 0.53 | 16.2 |
| eb516_q10_cancer_cure_hidden | 38 | 0.12 | [-0.17, 0.45] | 0.19 | 17.7 |
| eb516_q11_viruses_made_in_labs | 38 | 0.86 | [0.60, 1.17] | 0.73 | 31.4 |
| eb522_q1_antibiotics_kill_viruses | 27 | 0.65 | [-0.14, 1.28] | 0.32 | 20.9 |
| eb522_q2_antibiotics_colds | 27 | 0.28 | [-0.55, 0.82] | 0.20 | 26.5 |
| eb522_q3_unnecessary_use_ineffective | 27 | 0.05 | [-0.09, 0.12] | 0.22 | 5.8 |
| eb522_q4_side_effects | 27 | 0.54 | [0.22, 0.85] | 0.43 | 16.4 |
| gm_q1_largest_refugee_share_country | 7 | 0.17 | [-1.74, 3.66] | 0.07 | 34.6 |
| gm_q2_share_fled_to_high_income_2021 | 7 | 0.00 | [0.00, 0.00] | n/a | 4.7 |
| gm_q3_refugees_four_middle_income_hosts_2022 | 7 | 0.60 | [-2.55, 1.45] | 0.39 | 7.4 |
| gm_q4_unhcr_funding_change | 7 | -0.00 | [-0.21, 1.31] | -0.01 | 9.3 |
| gm_q5_share_in_exile_over_four_years | 7 | -1.42 | [-4.25, -0.00] | -0.57 | 13.3 |
| gm_q6_refugees_world_total_2022 | 7 | -0.53 | [-1.36, 0.09] | -0.50 | 11.6 |
| gm_q7_west_europe_refugee_spending | 7 | 0.39 | [-1.41, 1.82] | 0.21 | 11.4 |
| gm_q8_syrian_refugees_cannot_afford_basics | 7 | -1.84 | [-3.40, 1.28] | -0.71 | 20.7 |
| gm_q9_un_spending_per_refugee_per_day | 7 | 0.65 | [-1.11, 2.48] | 0.32 | 15.3 |
| homicide_trend | 30 | 0.13 | [-0.28, 0.75] | 0.12 | 18.4 |
| london_crime_trend_2019_2025_murder | 7 | 0.10 | [-0.80, 0.70] | 0.20 | 13.3 |
| net_migration_change_ye_june_2025 | 10 | 0.18 | [-0.49, 2.11] | 0.14 | 20.6 |
| oecd_qk3_time_value_money | 39 | 0.09 | [-0.40, 0.58] | 0.06 | 38.2 |
| oecd_qk4_interest_on_loan | 39 | -0.29 | [-1.63, 0.60] | -0.10 | 76.6 |
| oecd_qk5_simple_interest | 39 | 0.51 | [0.23, 0.83] | 0.48 | 22.8 |
| oecd_qk6_compound_interest | 39 | -0.03 | [-0.45, 0.27] | -0.03 | 26.5 |
| oecd_qk7_1_risk_return | 38 | 0.50 | [0.09, 0.88] | 0.36 | 33.1 |
| oecd_qk7_2_inflation_definition | 38 | -0.06 | [-0.43, 0.35] | -0.05 | 32.7 |
| oecd_qk7_3_risk_diversification | 37 | 0.81 | [0.04, 1.65] | 0.35 | 20.1 |
| police_officers_change_2018_2025_ew | 10 | 0.00 | [0.00, 0.00] | n/a | 8.0 |
| pooled (item FE) | 1308 | 0.24 | [0.15, 0.34] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 1419 | 7% | 15% | 0.30 |
| annenberg_civics_2020_2025 | 85 | 1% | 11% | 0.22 |
| climate_attitudes_nber30265 | 264 | 7% | 14% | 0.09 |
| conspiracy_2020 | 40 | 2% | 15% | 0.21 |
| eb104_volume_a | 111 | 7% | 25% | 0.65 |
| eb516_volume_a | 380 | 8% | 16% | -0.03 |
| eb522_volume_a | 108 | 9% | 19% | 0.62 |
| gapminder_refugee_2023_report | 63 | 13% | 14% | 0.12 |
| ipsos_homicide_2024 | 30 | 3% | 3% | 0.08 |
| kcl_mistaken_britain_2026 | 69 | 7% | 13% | 0.43 |
| oecd_infe_2023 | 269 | 5% | 13% | -0.08 |

