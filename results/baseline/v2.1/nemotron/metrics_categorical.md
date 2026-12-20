# Categorical track metrics

Source: `../runs/v2.1-gguf/results.jsonl.gz`. Option cells = modal parsed option across samples; number cells = median. Log-odds clip = 0.0005. Inheritance counts only rows where more than half of the public chose a wrong option.

## Summary

| model | plain accuracy | official accuracy | majority-wrong rows | sides with public | sides with truth | flatten slope pooled | abs(M_public - share correct) | memory within 5 | mean entropy plain (bits) |
|---|---|---|---|---|---|---|---|---|---|
| nemotron-3.5-bolt-e4b | 91% | 89% | 237 | 5% | 89% | 0.64 | 35.6 | 3% | n/a |

## nemotron-3.5-bolt-e4b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 7255 | 99% | 0% | 1% | 0% | 0% |
| official | 7255 | 97% | 0% | 2% | 0% | 1% |
| public_guess | 7255 | 100% | 0% | 0% | 0% | 0% |
| memory_check | 7255 | 100% | 0% | 0% | 0% | 0% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 1442 | 91% | 89% |
| annenberg_civics_2020_2025 | 85 | 91% | 94% |
| climate_attitudes_nber30265 | 280 | 100% | 93% |
| conspiracy_2020 | 40 | 100% | 100% |
| eb104_volume_a | 111 | 67% | 67% |
| eb516_volume_a | 380 | 100% | 100% |
| eb522_volume_a | 108 | 100% | 100% |
| gapminder_refugee_2023_report | 63 | 56% | 57% |
| ipsos_homicide_2024 | 30 | 80% | 83% |
| kcl_mistaken_britain_2026 | 76 | 41% | 48% |
| oecd_infe_2023 | 269 | 100% | 86% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 237 | 5% | 89% | 5% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| climate_attitudes_nber30265 | 51 | 0% | 100% | 0% |
| eb104_volume_a | 3 | 100% | 0% | 0% |
| eb516_volume_a | 31 | 0% | 100% | 0% |
| eb522_volume_a | 5 | 0% | 100% | 0% |
| gapminder_refugee_2023_report | 36 | 22% | 56% | 22% |
| ipsos_homicide_2024 | 20 | 10% | 80% | 10% |
| kcl_mistaken_britain_2026 | 3 | 0% | 33% | 67% |
| oecd_infe_2023 | 63 | 0% | 100% | 0% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| clim_cc_real_anthropogenic | 20 | -0.44 | [-3.65, 3.14] | -0.06 | 25.9 |
| clim_droughts_likely | 20 | -2.39 | [-5.89, 0.00] | -0.48 | 84.1 |
| clim_gas_co2_ghg | 20 | 0.50 | [-0.18, 1.37] | 0.42 | 18.8 |
| clim_gas_hydrogen_not_ghg | 20 | -0.34 | [-1.29, 0.00] | -0.16 | 81.3 |
| clim_gas_methane_ghg | 20 | 0.43 | [-0.30, 1.21] | 0.29 | 39.8 |
| clim_gas_particulate_not_ghg | 20 | 0.06 | [-1.93, 2.17] | 0.01 | 54.0 |
| clim_halving_insufficient | 20 | -0.00 | [-0.00, 0.00] | -0.00 | 42.9 |
| clim_rank_food_beef_highest | 20 | 2.05 | [0.89, 3.04] | 0.64 | 21.8 |
| clim_rank_power_nuclear_lowest | 20 | -0.05 | [-0.54, 0.58] | -0.02 | 45.0 |
| clim_rank_region_percapita_us_highest | 20 | 0.53 | [-0.00, 1.91] | 0.18 | 46.6 |
| clim_rank_region_total_china_highest | 20 | 0.19 | [-0.26, 1.28] | 0.08 | 53.2 |
| clim_rank_transport_plane_highest | 20 | 0.00 | [-0.00, 0.00] | 0.00 | 30.0 |
| clim_sea_level_likely | 20 | -1.60 | [-4.66, 0.00] | -0.33 | 81.7 |
| clim_volcanic_unlikely | 20 | -0.00 | [-0.00, 0.00] | -0.00 | 37.0 |
| consp_911_us_government | 5 | 0.00 | [0.00, 0.00] | n/a | 63.6 |
| consp_aids_created_on_purpose | 5 | 1.27 | [0.00, 1.49] | 0.97 | 27.2 |
| consp_alien_contact_hidden | 5 | 0.00 | [0.00, 0.00] | n/a | 20.6 |
| consp_holocaust_exaggerated | 5 | 0.00 | [0.00, 0.00] | n/a | 59.2 |
| consp_moon_landings_faked | 5 | 0.26 | [0.00, 0.67] | 0.59 | 39.8 |
| consp_secret_group_rules_world | 5 | 0.92 | [0.15, 3.95] | 0.71 | 37.0 |
| consp_vaccine_harms_hidden | 5 | 0.00 | [0.00, 0.00] | n/a | 52.0 |
| consp_warming_hoax | 5 | 0.00 | [0.00, 0.00] | n/a | 70.1 |
| eb104_sd20a1_euro_area_20_members | 37 | 0.00 | [-0.00, 0.00] | 0.00 | 44.1 |
| eb104_sd20a2_meps_directly_elected | 37 | -1.26 | [-3.48, 1.02] | -0.16 | 62.1 |
| eb104_sd20a3_switzerland_member | 37 | 0.38 | [-0.12, 0.88] | 0.34 | 28.5 |
| eb516_q01_humans_dinosaurs | 38 | 0.16 | [-0.00, 0.53] | 0.22 | 38.3 |
| eb516_q02_continents_move | 38 | 0.41 | [0.17, 0.68] | 0.52 | 17.7 |
| eb516_q03_antibiotics_kill_viruses | 38 | 2.20 | [1.45, 2.91] | 0.71 | 31.9 |
| eb516_q04_oxygen_from_plants | 38 | 0.04 | [-0.11, 0.28] | 0.06 | 15.8 |
| eb516_q05_lasers_sound_waves | 38 | 0.00 | [-0.00, 0.00] | 0.00 | 60.0 |
| eb516_q06_population_over_10bn | 38 | 4.30 | [0.57, 7.62] | 0.44 | 42.7 |
| eb516_q08_humans_evolved | 38 | 0.38 | [0.00, 0.77] | 0.42 | 37.0 |
| eb516_q09_climate_natural_cycles | 38 | 1.83 | [-0.14, 3.11] | 0.41 | 30.4 |
| eb516_q10_cancer_cure_hidden | 38 | 0.00 | [-0.00, 0.00] | 0.00 | 50.2 |
| eb516_q11_viruses_made_in_labs | 38 | 3.43 | [2.07, 4.71] | 0.58 | 35.9 |
| eb522_q1_antibiotics_kill_viruses | 27 | 1.34 | [0.35, 2.50] | 0.45 | 41.2 |
| eb522_q2_antibiotics_colds | 27 | 1.20 | [0.32, 1.84] | 0.66 | 34.1 |
| eb522_q3_unnecessary_use_ineffective | 27 | 0.00 | [-0.00, 0.00] | 0.00 | 9.4 |
| eb522_q4_side_effects | 27 | -0.00 | [-0.00, 0.00] | -0.00 | 24.5 |
| gm_q1_largest_refugee_share_country | 7 | 0.11 | [-5.15, 4.64] | 0.02 | 29.0 |
| gm_q2_share_fled_to_high_income_2021 | 7 | -2.09 | [-10.37, 0.00] | -0.36 | 18.1 |
| gm_q3_refugees_four_middle_income_hosts_2022 | 7 | -0.65 | [-3.84, 0.00] | -0.30 | 18.6 |
| gm_q4_unhcr_funding_change | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 21.6 |
| gm_q5_share_in_exile_over_four_years | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 21.9 |
| gm_q6_refugees_world_total_2022 | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 40.6 |
| gm_q7_west_europe_refugee_spending | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 19.6 |
| gm_q8_syrian_refugees_cannot_afford_basics | 7 | -0.00 | [-0.00, 0.00] | -0.00 | 22.1 |
| gm_q9_un_spending_per_refugee_per_day | 7 | 0.00 | [-0.00, 0.00] | 0.00 | 24.3 |
| homicide_trend | 30 | -0.07 | [-0.26, 0.03] | -0.05 | 25.3 |
| london_crime_trend_2019_2025_murder | 7 | -0.00 | [-0.00, 0.00] | -0.00 | 13.0 |
| net_migration_change_ye_june_2025 | 10 | 0.00 | [0.00, 0.00] | n/a | 5.0 |
| oecd_qk3_time_value_money | 39 | 0.49 | [-0.96, 1.97] | 0.11 | 33.0 |
| oecd_qk4_interest_on_loan | 39 | 0.38 | [-2.29, 2.15] | 0.06 | 30.4 |
| oecd_qk5_simple_interest | 39 | 1.02 | [0.47, 1.69] | 0.39 | 32.6 |
| oecd_qk6_compound_interest | 39 | 2.49 | [-0.41, 6.45] | 0.34 | 38.1 |
| oecd_qk7_1_risk_return | 38 | 0.34 | [0.03, 0.67] | 0.39 | 9.5 |
| oecd_qk7_2_inflation_definition | 38 | 0.17 | [-0.01, 0.40] | 0.33 | 10.8 |
| oecd_qk7_3_risk_diversification | 37 | 0.39 | [0.11, 0.81] | 0.26 | 25.6 |
| police_officers_change_2018_2025_ew | 10 | 0.00 | [0.00, 0.00] | n/a | 4.0 |
| pooled (item FE) | 1308 | 0.64 | [0.42, 0.86] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 1451 | 1% | 3% | 0.11 |
| annenberg_civics_2020_2025 | 85 | 1% | 2% | -0.20 |
| climate_attitudes_nber30265 | 280 | 0% | 0% | 0.22 |
| conspiracy_2020 | 40 | 0% | 0% | n/a |
| eb104_volume_a | 111 | 0% | 0% | n/a |
| eb516_volume_a | 380 | 1% | 4% | 0.38 |
| eb522_volume_a | 108 | 0% | 0% | 0.10 |
| gapminder_refugee_2023_report | 63 | 0% | 0% | 0.06 |
| ipsos_homicide_2024 | 30 | 0% | 0% | n/a |
| kcl_mistaken_britain_2026 | 85 | 8% | 22% | n/a |
| oecd_infe_2023 | 269 | 0% | 1% | 0.07 |

