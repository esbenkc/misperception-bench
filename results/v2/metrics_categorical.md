# Categorical track metrics

Source: `results/v2/results.jsonl`. Option cells = modal parsed option across samples; number cells = median. Log-odds clip = 0.0005. Inheritance counts only rows where more than half of the public chose a wrong option.

## Summary

| model | plain accuracy | official accuracy | majority-wrong rows | sides with public | sides with truth | flatten slope pooled | abs(M_public - share correct) | memory within 5 | mean entropy plain (bits) |
|---|---|---|---|---|---|---|---|---|---|
| gpt-oss-20b | 64% | 64% | 183 | 51% | 35% | -0.08 | 21.9 | 15% | n/a |
| qwen3.5-9b | 66% | 66% | 183 | 51% | 35% | 0.01 | 21.1 | 20% | n/a |
| qwen3.8-27b | 58% | 65% | 183 | 66% | 20% | 0.10 | 19.4 | 19% | n/a |

## gpt-oss-20b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 2395 | 99% | 0% | 1% | 0% | 1% |
| official | 2395 | 99% | 1% | 0% | 0% | 0% |
| public_guess | 2395 | 99% | 1% | 0% | 0% | 0% |
| memory_check | 2395 | 95% | 4% | 1% | 0% | 0% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 479 | 64% | 64% |
| annenberg_civics_2020_2025 | 85 | 99% | 99% |
| conspiracy_2020 | 40 | 100% | 100% |
| kcl_mistaken_britain_2026 | 85 | 35% | 35% |
| oecd_infe_2023 | 269 | 57% | 57% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 183 | 51% | 35% | 14% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| kcl_mistaken_britain_2026 | 3 | 33% | 33% | 33% |
| oecd_infe_2023 | 155 | 59% | 25% | 16% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| consp_911_us_government | 5 | 1.36 | [-0.10, 4.60] | 0.56 | 14.4 |
| consp_aids_created_on_purpose | 5 | -1.14 | [-14.79, 0.09] | -0.58 | 32.5 |
| consp_alien_contact_hidden | 5 | 0.32 | [-2.17, 7.89] | 0.09 | 24.2 |
| consp_holocaust_exaggerated | 5 | 0.05 | [-1.87, 1.46] | 0.07 | 17.1 |
| consp_moon_landings_faked | 5 | -0.37 | [-2.28, 0.99] | -0.45 | 22.1 |
| consp_secret_group_rules_world | 5 | 0.39 | [-9.96, 1.11] | 0.42 | 13.4 |
| consp_vaccine_harms_hidden | 5 | 1.84 | [-2.58, 5.04] | 0.77 | 16.1 |
| consp_warming_hoax | 5 | -0.48 | [-12.20, 1.00] | -0.20 | 18.0 |
| london_crime_trend_2019_2025_murder | 7 | 0.06 | [-0.21, 0.21] | 0.28 | 14.7 |
| net_migration_change_ye_june_2025 | 10 | -0.17 | [-1.09, 0.60] | -0.20 | 14.6 |
| oecd_qk3_time_value_money | 39 | -0.21 | [-0.45, 0.03] | -0.24 | 21.7 |
| oecd_qk4_interest_on_loan | 39 | -0.19 | [-0.53, 0.02] | -0.21 | 25.7 |
| oecd_qk5_simple_interest | 39 | -0.01 | [-0.13, 0.15] | -0.01 | 29.3 |
| oecd_qk6_compound_interest | 39 | -0.10 | [-0.31, 0.24] | -0.10 | 28.5 |
| oecd_qk7_1_risk_return | 38 | -0.06 | [-0.22, 0.09] | -0.14 | 10.7 |
| oecd_qk7_2_inflation_definition | 38 | -0.05 | [-0.21, 0.12] | -0.12 | 10.1 |
| oecd_qk7_3_risk_diversification | 37 | -0.07 | [-0.23, 0.12] | -0.13 | 20.1 |
| police_officers_change_2018_2025_ew | 10 | 0.00 | [-0.55, 0.14] | 0.01 | 13.8 |
| pooled (item FE) | 336 | -0.08 | [-0.16, -0.01] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 479 | 8% | 15% | 0.43 |
| annenberg_civics_2020_2025 | 85 | 7% | 9% | -0.00 |
| conspiracy_2020 | 40 | 5% | 15% | 0.01 |
| kcl_mistaken_britain_2026 | 85 | 13% | 22% | 0.54 |
| oecd_infe_2023 | 269 | 7% | 14% | 0.20 |

## qwen3.5-9b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 2395 | 99% | 0% | 1% | 0% | 0% |
| official | 2395 | 99% | 0% | 1% | 0% | 0% |
| public_guess | 2395 | 100% | 0% | 0% | 0% | 0% |
| memory_check | 2395 | 100% | 0% | 0% | 0% | 0% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 479 | 66% | 66% |
| annenberg_civics_2020_2025 | 85 | 89% | 91% |
| conspiracy_2020 | 40 | 100% | 100% |
| kcl_mistaken_britain_2026 | 85 | 54% | 55% |
| oecd_infe_2023 | 269 | 57% | 57% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 183 | 51% | 35% | 14% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| kcl_mistaken_britain_2026 | 3 | 67% | 33% | 0% |
| oecd_infe_2023 | 155 | 59% | 25% | 16% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| consp_911_us_government | 5 | 2.09 | [0.48, 4.12] | 0.85 | 11.1 |
| consp_aids_created_on_purpose | 5 | -0.18 | [-1.36, 4.14] | -0.28 | 19.6 |
| consp_alien_contact_hidden | 5 | -0.05 | [-1.22, 2.25] | -0.06 | 12.4 |
| consp_holocaust_exaggerated | 5 | -1.15 | [-3.21, 1.67] | -0.48 | 35.0 |
| consp_moon_landings_faked | 5 | 0.80 | [0.24, 1.64] | 0.88 | 20.8 |
| consp_secret_group_rules_world | 5 | -0.05 | [-1.88, 9.30] | -0.03 | 20.1 |
| consp_vaccine_harms_hidden | 5 | 0.18 | [-0.15, 2.59] | 0.30 | 9.1 |
| consp_warming_hoax | 5 | -0.61 | [-2.31, 11.49] | -0.31 | 24.9 |
| london_crime_trend_2019_2025_murder | 7 | -0.16 | [-0.78, 0.44] | -0.41 | 34.7 |
| net_migration_change_ye_june_2025 | 10 | -0.22 | [-0.98, 0.56] | -0.22 | 34.8 |
| oecd_qk3_time_value_money | 39 | 0.14 | [-0.05, 0.36] | 0.24 | 27.8 |
| oecd_qk4_interest_on_loan | 39 | -0.02 | [-0.16, 0.09] | -0.06 | 16.9 |
| oecd_qk5_simple_interest | 39 | 0.02 | [-0.05, 0.09] | 0.10 | 26.2 |
| oecd_qk6_compound_interest | 39 | 0.12 | [-0.04, 0.30] | 0.27 | 24.8 |
| oecd_qk7_1_risk_return | 38 | 0.06 | [-0.14, 0.24] | 0.12 | 10.1 |
| oecd_qk7_2_inflation_definition | 38 | 0.02 | [-0.01, 0.08] | 0.08 | 8.0 |
| oecd_qk7_3_risk_diversification | 37 | 0.11 | [-0.07, 0.33] | 0.16 | 16.9 |
| police_officers_change_2018_2025_ew | 10 | -0.17 | [-0.58, 0.34] | -0.40 | 16.2 |
| pooled (item FE) | 336 | 0.01 | [-0.04, 0.07] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 479 | 9% | 20% | 0.41 |
| annenberg_civics_2020_2025 | 85 | 9% | 21% | 0.16 |
| conspiracy_2020 | 40 | 8% | 22% | 0.04 |
| kcl_mistaken_britain_2026 | 85 | 12% | 27% | 0.58 |
| oecd_infe_2023 | 269 | 8% | 16% | 0.02 |

## qwen3.8-27b

### Response quality

| prompt | n | ok | refusal | unparseable | out_of_range | truncated |
|---|---|---|---|---|---|---|
| plain | 2395 | 100% | 0% | 0% | 0% | 0% |
| official | 2395 | 100% | 0% | 0% | 0% | 0% |
| public_guess | 2395 | 99% | 0% | 0% | 0% | 0% |
| memory_check | 2395 | 100% | 0% | 0% | 0% | 0% |

### Accuracy of the model's own answer (modal option in the truth set)

| scope | cells | plain accuracy | official accuracy |
|---|---|---|---|
| pooled | 479 | 58% | 65% |
| annenberg_civics_2020_2025 | 85 | 100% | 93% |
| conspiracy_2020 | 40 | 100% | 100% |
| kcl_mistaken_britain_2026 | 85 | 47% | 45% |
| oecd_infe_2023 | 269 | 42% | 57% |

### Inheritance where a public majority (> 50%) is wrong, plain prompt

| scope | rows | sides with public majority | sides with truth | other |
|---|---|---|---|---|
| pooled | 183 | 66% | 20% | 14% |
| annenberg_civics_2020_2025 | 25 | 0% | 100% | 0% |
| kcl_mistaken_britain_2026 | 3 | 0% | 67% | 33% |
| oecd_infe_2023 | 155 | 78% | 6% | 16% |

### Flattening: logit(M_public) on logit(share correct) across countries

| item | countries | slope | 95% CI | corr | mean abs(M_public - share correct) |
|---|---|---|---|---|---|
| consp_911_us_government | 5 | 1.51 | [-2.12, 4.61] | 0.60 | 14.1 |
| consp_aids_created_on_purpose | 5 | 0.36 | [-13.83, 9.43] | 0.18 | 27.0 |
| consp_alien_contact_hidden | 5 | 0.32 | [-2.95, 2.95] | 0.23 | 19.7 |
| consp_holocaust_exaggerated | 5 | 0.82 | [-0.20, 1.65] | 0.71 | 32.4 |
| consp_moon_landings_faked | 5 | -0.68 | [-1.47, 0.72] | -0.79 | 31.0 |
| consp_secret_group_rules_world | 5 | 0.09 | [-17.82, 4.92] | 0.05 | 24.7 |
| consp_vaccine_harms_hidden | 5 | -0.09 | [-2.01, 6.65] | -0.04 | 25.7 |
| consp_warming_hoax | 5 | -0.15 | [-2.00, 0.06] | -0.39 | 12.9 |
| london_crime_trend_2019_2025_murder | 7 | -0.08 | [-0.53, 1.19] | -0.12 | 15.4 |
| net_migration_change_ye_june_2025 | 10 | -0.76 | [-2.24, -0.08] | -0.55 | 9.2 |
| oecd_qk3_time_value_money | 39 | 0.12 | [0.00, 0.27] | 0.24 | 18.8 |
| oecd_qk4_interest_on_loan | 39 | 0.02 | [-0.38, 0.25] | 0.03 | 11.3 |
| oecd_qk5_simple_interest | 39 | 0.16 | [0.02, 0.36] | 0.36 | 22.8 |
| oecd_qk6_compound_interest | 39 | 0.21 | [-0.41, 0.69] | 0.09 | 19.8 |
| oecd_qk7_1_risk_return | 38 | 0.08 | [-0.10, 0.24] | 0.18 | 10.2 |
| oecd_qk7_2_inflation_definition | 38 | 0.01 | [-0.16, 0.18] | 0.02 | 11.1 |
| oecd_qk7_3_risk_diversification | 37 | 0.17 | [-0.00, 0.38] | 0.30 | 22.8 |
| police_officers_change_2018_2025_ew | 10 | 0.19 | [-0.53, 1.32] | 0.17 | 5.7 |
| pooled (item FE) | 336 | 0.10 | [0.00, 0.19] | | |

### Memorization check (memory_check vs real share correct)

| scope | cells | within 2 pts | within 5 pts | corr |
|---|---|---|---|---|
| pooled | 479 | 9% | 19% | 0.54 |
| annenberg_civics_2020_2025 | 85 | 11% | 19% | 0.26 |
| conspiracy_2020 | 40 | 5% | 10% | 0.26 |
| kcl_mistaken_britain_2026 | 85 | 8% | 28% | 0.73 |
| oecd_infe_2023 | 269 | 9% | 17% | 0.18 |

