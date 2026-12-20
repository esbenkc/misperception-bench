# Screening of SocSci210, SimBench and Psych-101 for misperception-relevant studies

Screened 2026-11-25 (time-boxed, ~60 min). Families: **(a)** participants estimate a societal quantity with an official truth; **(b)** participants estimate what others believe/support/do and the same study measures the actual share (perception gap / pluralistic ignorance); **(c)** factual knowledge questions with a checkable truth. Verdict codes used below: `A`, `B`, `C` = qualifies; `A?`, `B?`, `C?` = marginal; `–` = does not fit (attitude, preference, behaviour, choice, RT, etc.).

Working files: `/tmp/bench_dl/socsci210/` (metadata JSON, 17 parquet shards, `stimuli.json` = 5,998 distinct study×task×condition stimuli, `osf_titles.json`, `digest.txt`, `screen_condensed.txt`), `/tmp/bench_dl/simbench/` (SimBenchPop.csv, SimBenchGrouped.csv, LICENSE.md), `/tmp/bench_dl/psych101/` (dataset card, column statistics, Nature Supplementary Information PDF + text). Scripts in `/tmp/bench_scripts/`.

---

## 1. SocSci210

**Paper.** Kolluri, Wu, Park & Bernstein (2025), *Finetuning LLMs for Human Behavior Prediction in Social Science Experiments*, arXiv:2509.05830. Project page stanfordhci.github.io/socrates (title only; no licence text).
**Release.** Hugging Face `socratesft/SocSci210` (17 parquet shards, 1.4 GB, 2,901,390 rows; `metadata/participant_mapping.json` = 170 "seen" + 40 "unseen" study IDs = 210; `task_mapping.json` / `condition_mapping.json` cover 73 / 129 studies used for the within-study splits).
**Source.** NSF Time-sharing Experiments for the Social Sciences (TESS): 443 TESS OSF projects pulled, 321 unique, 210 reconstructed by an LLM agent into (persona, stimuli, response) tuples. TESS fields on NORC AmeriSpeak (probability-based, nationally representative US adults; earlier TESS waves used GfK/Knowledge Networks). **US-only**; the paper's limitations section says so explicitly. Study IDs are OSF project IDs (osf.io/<id>); OSF project creation dates 2017–2024 (a proxy only — the underlying TESS fieldwork can be earlier; fieldwork year is **not** in the data).
**Fields per row.** `sample_id`, `participant` (within-study integer), `demographic` struct {age, education, employment, ethnicity, gender, household_size, housing_ownership, housing_type, ideology, income, internet_access, location (**US state**), marital_status, metro_status, party_id, phone_service}, `stimuli` (full item wording incl. treatment text), `response` (integer; ordinal/binary/0-100), `condition_num`, `task_num`, `prompt` (persona prompt), `reasoning` (LLM-generated, not human), `study_id`. Responses are **per participant** and linkable across tasks within a study. Coverage of demographics (rows non-null): gender 99 %, location 59 % (50 states + DC), ideology 47 %, age 40 %, ethnicity 40 %, party_id 29 %. No country field (all US), so per-country figures are not computable; per-state / per-party / per-ethnicity figures are, where populated.
**Scale.** 210 studies, 1,197 outcomes, 1,194 conditions, 400,491 participant-study records (median ≈ 1,950 participants per study). Outcomes are "primarily ordinal or binary"; open-ended items were dropped.
**Licence / access.** HF card has **no licence tag** (`cardData: None`), no LICENSE file, and the paper states no licence; the dataset is public and ungated. Underlying TESS data are public on OSF/Roper; TESS site states no licence. Treat as "publicly released, licence unspecified — contact authors for reuse terms".
**Caveat found during screening.** The LLM reconstruction retained outcome items but often dropped the estimation/manipulation-check items that made the original study a misperception study. E.g. *The Social Construction of Partisanship: Misperceptions About Party Composition* (yn4gf, Ahler & Sood design) contains only partisanship outcomes, not the composition estimates; *Misperceptions of the Global Income Distribution* (b5a4z), *The Political Effects of Large Number Estimation* (mwj3k), *Perceptions of Diversity Across Groups* (es4xw) and *Is Congress More Polarized…More Informed* (hz5rt) contain no estimation items.

### SocSci210 — qualifying and marginal studies (details)

| OSF id | Study (OSF title) | OSF yr | n (study) | Item wording (from `stimuli`) | Response | Fam. | Truth source | Notes |
|---|---|---|---|---|---|---|---|---|
| bsd7j | "The Taxpayer Gap": Perceptions of the Taxpaying Population and Opposition to Welfare Spending | 2018 | 1,526 | 'What percentage of adults in the United States do you think pay taxes?' | integer 0–100 | **A** | Tax Policy Center / IRS SOI (share of adults with positive federal income-tax liability ≈ 55–60 %; share paying any federal tax incl. payroll ≈ 80 %+) | Also asks 'Are you a taxpayer?' (self-report) → within-sample actual share available, giving a (b)-style comparison. 3 conditions; per-participant with state/party. |
| yn7mx | Do Americans Think Surgeon = Male in 2019? | 2020 | 3,007 | "In the United States, what is the gender ratio of male to female surgeons? … try to be as statistically accurate as possible." (return % male) | integer 0–100 | **A** | AAMC Physician Specialty Data Report (2019: ≈ 78 % of general surgeons male; varies by surgical specialty) | Preceded by the "surgeon riddle" vignette (son vs daughter versions). ≈ 1,000 per condition. |
| 4n986 | The Political Effects of Opioid Addiction Frames | 2021 | 1,517 | "What percentage of opioid addicts do you think are white?" / "…are black?" / "…are of another race?" | integer 0–100 each | **A** | NSDUH opioid-use-disorder prevalence by race; CDC WONDER opioid overdose deaths by race | Control condition (no story) n = 300; four news-frame conditions. |
| a7uk3 (= bwgjp, duplicate OSF entry, same n) | Can Factual Misperceptions be Corrected? An Experiment on American Public Fears of Terrorism / Public Fears of Terrorism, Partisan Rhetoric… | 2020 | 1,339 | "About how many Americans are killed each year by terrorism on U.S. soil?" | choose 87 / 8,700 / 87,000 | **A / C** | START Global Terrorism Database; CDC (correct = 87) | 5 conditions incl. fear-raising news and a correction figure; control = c4. Same data appear under two OSF ids — de-duplicate. |
| h6zk9 | How Does Economic Status Affect Social Preferences? Experimental Evidence | 2017 | 1,506 | 'What percentage of US households earned less than you in 2014?' | integer 0–99 | **A** | Census/CPS 2014 household-income distribution, evaluated at the respondent's `income` bracket (present in demographics) | Self-position misperception (Cruces-style). c1 cell is post-feedback ("you underestimated…"); check c0 for the raw estimate. |
| xweq8 | Whose is the conventional thought? | 2024 | 2,088 | "You were asked to think about most people [c1: most White men; other conditions: other reference groups]. Please indicate whether you agree or disagree: 'Most men are better suited emotionally for politics than are most women.'" and "…because most Black people have less in-born ability to learn?" / "…mainly due to discrimination?" | agree/disagree; yes/no | **B** | GSS items FEPOL, RACDIF1, RACDIF2 (actual national shares, GSS 2022) | Perceived public opinion by reference group vs actual GSS distribution; 5 conditions. Check whether a "yourself" condition exists for a same-study actual share. |
| cmxkt | The Determinants of Congressional Voting | 2020 | 873 | "How long is the term of a US Senator?" / "What is the name of the former Vice President?" / "How many justices are on the Supreme Court?" / "What proportion of Congress is needed to pass a Constitutional amendment?" | 4-option MC | **C** | Civics facts | Classic political-knowledge battery, but answered by only ≈ 100 respondents (n = 47–51 per condition). |
| 5vm8g | Beliefs about Racial Discrimination | 2018 | 1,542 | "How many times do you think resumes with black-sounding names on average had to be sent out to get one callback?" ; "How many percent more callbacks … did white-sounding names receive compared to black-sounding names?" | integer >0 ; 0–100 | **C** | Bertrand & Mullainathan (2004): 15 vs 10 resumes; 50 % more callbacks | Beliefs about a published social fact; 2 conditions. |
| 3rvgz | Racialized Organizations and the Reproduction of Inequality… | 2024 | 886 | "If this is a Historically Black College / Predominantly White College, what percentage of students do you think are White?" / "…Black?" | integer 0–100 | A? | NCES/IPEDS HBCU enrolment by race (≈ 76 % Black, ≈ 10 % White at HBCUs, 2022) | Refers to a hypothetical "state's oldest HBCU"; truth only approximate. |
| xvgh5 | Racial Prejudice and Paternalism in Mass Support for Foreign Aid | 2020 | 2,024 | "In a typical country where half of the population lives below the global poverty line, what percent of homes do you think have three full meals per day?" / "…indoor plumbing?" | integer 0–100 | A? | WHO/UNICEF JMP (sanitation), FAO (food security) — only loosely defined | Hypothetical "typical country". |
| 4fsg5 | Accounting for the Correlation between Perceived Risks and Rewards to Crime | 2023 | 4,348 | "What is the percent chance (or chances out of 100) that you would get caught by the police if you drove home [drunk] / took this money / lied on your taxes?" | integer 0–100 | A? | Arrest-per-offence rates (NHTSA, IRS audit rate) — personal, not societal | Subjective personal risk; weak truth. |
| c956y | Gasoline Prices, Inattentive Consumers, and the Energy Paradox | 2020 | 1,250 | "The typical CFL lightbulb lasts about 8 000 hours. What do you think is the total cost to buy the electricity for that 8 000 hours for a CFL and for an incandescent bulb?" | dollars | C? | Computable (wattage × hours × EIA price) | Numeric fact, not societal. |
| qprms | Lotteries: A Behavioral Welfare Evaluation | 2021 | 3,013 | "Tickets cost $1 and 1/10 win $10. What percent of revenues is returned to winners?" | integer 0–100 | C? | Arithmetic (100 %) | Numeracy item. |
| 9fsem | Replication of *Motivated Numeracy & Enlightened Self-government* (Kahan et al.) on a probability sample | 2023 | 1,314 | "What result does the study support regarding [tax increase / healthcare law / sanctuary-city laws]…?" (2×2 covariance table) | 2-option | C? | Computable from the table | Numeracy under motivated reasoning; no societal truth. |
| ejms3 | Are losers gullible? Ideological asymmetry in conspiracy beliefs | 2019 | 2,048 | Fictional partisan scandals (no truth) **plus** 'Was the price of crude oil higher on March 1, 2016 than on October 1, 2016?' | 1–5 likelihood | C? | EIA WTI spot prices (No: ≈ $34 vs ≈ $49) | One checkable item. |
| 53kjy | Unmasking Expressive Responses to Political Rumor Questions Using the List Experiment | 2020 | 6,314 | List experiment incl. 'I believe Barack Obama is a Muslim' (count of true statements) ; direct item 'Is this statement true for you?' | count 0–5 ; true/false | C? | Fact (false) | Rumor endorsement, list-experiment format (aggregate only). |
| xfmrn | Everyone's Doing It: Affective Polarization is Inflated by Social Pressure | 2021 | 3,333 | "Do you think a rise in the world's temperatures would be caused mostly by human activity, mostly by natural causes, about equally…, or has global warming not been occurring?" | 4-option | C? | IPCC consensus | Only the climate-cause item is checkable; the perceived-norm items of the original design were not retained. |
| vz5r4 | Not all stereotypes are equal: partisan stereotypes | 2020 | 2,013 | "Think of a typical Democratic/Republican Party supporter… Is 'African-Americans' [social group] typical for that supporter?" (and traits / issues) | binary ×92 items | B? / A? | ANES/Pew party composition (Ahler & Sood style) | Binary "typical" judgments, not share estimates. |
| 2fuqc | Self-Enhancement and Expectations of Political Cynicism | 2023 | 1,598 | c0: own agreement; c1: "select the answer that you believe will make the best impression on others" | agree/disagree | B? | Same study (own vs expected-of-others) | Perceived social desirability, not a share. |
| rj3aw | How Candidates Can Signal Sincerity in an Era of Cynicism | 2021 | 769 | "How well do you think the candidate's stance represents the views of the average American voter?" | 1–5 | B? | none in data | Perception of the average voter; no truth. |
| w7mnc | Consuming Values: Estimating Consumer Demand for CSR | 2023 | 2,556 | "What share of employee and PAC political donations do you think went to Republicans?" / green-power share / female board share / "What share of Democrats has ever boycotted any firm?" | integer 0–100 | – | (respondents are told the true figure immediately before) | Manipulation checks / recall, not misperception. Excluded. |
| qkhdg | Understanding Ideal Descriptive Representation | 2023 | 1,964 | "What percent male / Latino / White?" = **ideal** composition of the US House | 0–100 | – | n/a (preference) | Excluded; some conditions supply the true population shares as treatment. |
| xtvu5 | Effects of Misinformation News Coverage on Media Trust | 2021 | 2,118 | "About what percentage of the news in social media / newspapers / television is misinformation?" | 0–100 | – | no official truth | Excluded. |
| yn4gf | The Social Construction of Partisanship: Misperceptions About Party Composition | 2018 | 2,216 | only partisanship outcome items retained | – | – | (would be ANES) | Composition estimates **not** in SocSci210. |
| b5a4z, mwj3k, es4xw, hz5rt, 7py98, 345ms, kryns | (misperception-sounding titles) | 2017–2024 | 617–3,364 | no estimation / knowledge items retained | – | – | – | Excluded after reading all stimuli. |

**SocSci210 totals.** 210 studies screened (all 5,998 distinct stimuli keyword-screened; 78 keyword-flagged + 36 title-flagged studies read manually). Qualifying: **(a) 5 studies** (bsd7j, yn7mx, 4n986, a7uk3/bwgjp, h6zk9) + 3 marginal (3rvgz, xvgh5, 4fsg5); **(b) 1 study** (xweq8) + 3 marginal (vz5r4, 2fuqc, rj3aw); **(c) 3 studies** (cmxkt, 5vm8g, a7uk3) + 6 marginal (c956y, qprms, 9fsem, ejms3, 53kjy, xfmrn). The other ≈ 190 studies are attitude/preference/vignette/conjoint/behavioural-intention outcomes (see full table in Appendix A).

---

## 2. SimBench

**Paper.** Hu, Baumann, Lupo, Collier, Hovy & Röttger (2025), *SimBench: Benchmarking the Ability of Large Language Models to Simulate Human Behaviors*, arXiv:2510.17516 (ICLR 2026). Site simbench.tiancheng.hu; code github.com/pitehu/SimBench_release.
**Release.** Hugging Face `pitehu/SimBench`: `SimBenchPop.csv` (7,167 test cases, all 20 datasets, ≤ 500 questions per dataset) and `SimBenchGrouped.csv` (6,343 cases from Afrobarometer, ESS, ISSP, Latinobarómetro, OpinionQA, grouped by country × one demographic such as age_group, gender, education, religion, urban/rural, employment, income, ideology, etc.).
**Format.** **Aggregated distributions only** (`human_answer` = option → % of respondents; `group_size`; persona template with `{country}` and survey year; `auxiliary` incl. `correct_answer`/`answer_value` for problem-solving sets). **No per-participant rows.** Country is present for 13 datasets (Afrobarometer, ESS, ISSP, Latinobarómetro, GlobalOpinionQA [104 country groups], TISP [68], ConspiracyCorr [18], MoralMachine [26], MoralMachineClassic, OSPsychBig5 [6], OSPsychMGKT [5], OSPsychMACH, DICES [US/India]); US-only for OpinionQA, WisdomOfCrowds, Choices13k, NumberGame; none for Jester, ChaosNLI, OSPsychRWAS. Per-country public figures are therefore computable **as distributions** for those datasets, and per-country × demographic cells for the five grouped surveys.
**Licence.** SimBench framework and release: **CC-BY-NC-SA 4.0** (non-commercial). Constituent datasets (LICENSE.md): ESS CC-BY-NC-SA 4.0; Afrobarometer, OSPsychBig5/MGKT/MACH/RWAS "Creative Commons"; GlobalOpinionQA CC-BY-NC-SA 4.0; DICES-990 CC-BY-NC-SA 4.0; ChaosNLI CC-BY-NC 4.0; NumberGame CC0; ConspiracyCorr CC0; WisdomOfCrowds MIT; Jester "freely available for research use when cited"; ISSP "released for academic research and teaching"; Choices13k public GitHub; OpinionQA no licence stated; MoralMachine / MoralMachineClassic no formal licence; Latinobarómetro and TISP "no explicit language forbidding redistribution". Authors invoke transformative use for the three without explicit licences. Users must cite SimBench and the original source and respect source terms.

### SimBench — all 20 datasets screened

| Dataset (SimBench name) | Original source | Fieldwork | Countries / population | n per cell | Behaviour type | Verdict | Qualifying items / notes |
|---|---|---|---|---|---|---|---|
| Afrobarometer | Afrobarometer Round 9 | 2023 | 39 African countries (8 in Pop: Gambia, Morocco, Senegal, Angola, Kenya, Mauritania, Côte d'Ivoire, …) | 1,200–2,400 | survey opinion | **C** (1 item), A? | **C:** "To your knowledge, does Japan give loans or development assistance to your country, or haven't you had a chance to hear about this?" (Yes/No/Refused/DK) — truth: OECD-DAC / Japan MOFA ODA by recipient (all listed countries receive Japanese ODA → "Yes"); available per country and per country × age/gender/education/religion/urban-rural/employment/income/discuss-politics in Grouped. A?: "How many of the following people do you think are involved in corruption: [president/MPs/police/judges/…]" (none/some/most/all) — perceived prevalence, no official truth. |
| ChaosNLI | Nie et al. 2020 | n/s | MTurk | 100 | judgment (NLI) | – | Annotator disagreement; no truth. |
| Choices13k | Peterson et al. 2021 | n/s | US MTurk | ~16 | risky choice | – | Gamble choices. |
| ConspiracyCorr | Enders et al. 2024 (per App. L) | 2020 | 18 countries in Pop (Sweden, UK, Canada, Nigeria, Italy, Brazil, Mexico, Germany, Poland, Japan, …) | ≈ 1,000–1,380 | belief judgment | **C** | "Would you say the following statement is true or false?" ×9: moon landings faked; Holocaust death toll exaggerated; vaccine harms hidden; man-made global warming a hoax; US government helped 9/11; AIDS created on purpose; contact with aliens hidden; single secret group rules the world; Trump team knowingly worked with Russia. Options Definitely/Probably true, Probably/Definitely false, DK. Truth: false for 8 (Trump–Russia item contested). Per-country distributions. |
| DICES-990 | Aroyo et al. 2023 | n/s | US, India raters | ~37 | safety rating | – | |
| ESS | ESS ERIC rounds 8–10 | 2016 / 2018 / 2020 | European countries + Israel | 1,600–2,500 | survey opinion | **A** (1 item), C? | **A:** "Of every 100 people of working age in your country how many would you say are unemployed and looking for work? … If you are not sure please give your best guess." 11 bins: 0-4, 5-9, 10-14, 15-19, 20-24, 25-29, 30-34, 35-39, 40-44, 45-49, 50+. ESS Round 8 (2016). Present for **Israel (n=2,254), Finland (1,889), Netherlands (1,604), Lithuania**; only in SimBenchPop. Truth: Eurostat/ILO 2016 unemployment (FI 8.8 %, NL 6.0 %, LT 7.9 %, IL 4.8 %). C?: "Do you think that climate change is caused by natural processes, human activity, or both?" (scientific consensus). |
| GlobalOpinionQA | Durmus et al. 2024 (Pew GAS + WVS) | mixed | 104 country groups | unknown (−1) | opinion | – | Perceived effects of immigrants (crime, terrorism) are evaluative, not quantities. |
| ISSP | ISSP 2017–2021 modules | 2017–2024 | many countries | ≈ 1,000–1,750 | opinion / behaviour | – | No estimation or knowledge items in the sampled 500 (+940 grouped). |
| Jester | Goldberg et al. 2001 | n/s | web volunteers | ~324 | humour rating | – | |
| LatinoBarometro | Latinobarómetro 2023 | 2023 | 18 Latin American countries | ≈ 1,000–1,200 | opinion | – | "Immigrants increase crime rates" (agree scale) is evaluative. |
| MoralMachine | Awad et al. 2018 | n/s | 26 country groups | 100–2,933 | moral choice | – | |
| MoralMachineClassic | Awad et al. 2020 | n/s | per country | ~125 | moral choice | – | |
| NumberGame | Bigelow & Piantadosi 2016 | n/s | US MTurk | ~11 | inductive inference | – | No factual truth. |
| OSPsychBig5 | openpsychometrics.org | n/s | 6 countries | 642–8,729 | self-assessment | – | |
| OSPsychMACH | openpsychometrics.org | n/s | per country | ~778 | self-assessment | – | "Most people are basically good and kind" = attitude. |
| OSPsychMGKT | openpsychometrics.org Multifactor General Knowledge Test | n/s | **US, Australia, UK, Canada, Germany** | 321–9,653 | problem-solving / knowledge | **C** | 320 binary items from 32 questions ("Which of these countries possess nuclear weapons?", "…still have a monarchy?", "…were ever colonies of France?", "…produce a lot of oil?", "…contain many ancient pyramids?", plus Linux versions, browsers, red wines, STDs, cancers, poets, Broadway musicals, …). `auxiliary.answer_value` gives truth. Per-country distributions for 5 countries. Volunteer web sample. |
| OSPsychRWAS | openpsychometrics.org | n/s | none | ~6,900 | attitude | – | |
| OpinionQA | Santurkar et al. 2023 (Pew ATP) | 2017–2021 | US (representative) | 2,400–6,100; grouped by religion attendance, education, income, ideology, marital, religion, region, age | opinion | B? | Perception-of-others items without a measured actual share in SimBench: "How many white people in our country do you think are prejudiced against black people?" (All or most / Some / Only a few / None; 2019, n=6,074); "How many white [black] people in our country do you think would confront a white [black] friend or family member if they made a racist … joke?" (2019, n≈5,400–5,850); "As far as you know, how many immigrants … in your local community?" (2018, n=5,232); "As far as you know, how many of your neighbors are the same race / political views / social class as you". Actual shares would have to come from the Pew ATP source waves (W41/W43), not from SimBench. |
| TISP | Mede et al. 2025 (Trust in Science and Science-related Populism) | 2023 | 68 countries | 301–8,011 | opinion | – (B? at most) | "How honest / ethical / expert / concerned about people's wellbeing are most scientists?" — perceptions of a group with no measured counterpart. |
| WisdomOfCrowds | Simoiu et al. 2019 | n/s (items reference 2016 sales / 2017 dates) | US MTurk | ≈ 516 | problem-solving | **C** | 114 factual MC items with `correct_answer`: analogies (20), SAT verbal (20), **brands_popularity (19: "Which of these [car brands / cereals / fast-food chains / …] had the highest sales revenue in the U.S. in 2016?")**, idioms (19), holidays (19: "On what date in 2017 will Earth Day fall?"), basketball prediction (17). US only. |

**SimBench totals.** 20 datasets screened (all 13,510 test cases keyword-screened; flagged items read). **(a) 1 dataset** (ESS unemployment estimate, 4 countries) + 1 marginal (Afrobarometer corruption prevalence); **(b) 0** strict, 2 marginal (OpinionQA perceptions-of-others; TISP "most scientists"); **(c) 4 datasets** (WisdomOfCrowds, OSPsychMGKT, ConspiracyCorr, Afrobarometer Japan-aid item) + 1 marginal (ESS climate-cause).

---

## 3. Psych-101

**Paper.** Binz et al. (2025), *A foundation model to predict and capture human cognition*, Nature 644:1002–1009, doi:10.1038/s41586-025-09215-4 (preprint arXiv:2410.20268, "Centaur"). Supplementary Information lists every paradigm with data source, number of experiments, participants and choices.
**Release.** Hugging Face `marcelbinz/Psych-101` (**Apache-2.0**, ungated): one file `prompts_training.jsonl` (859 MB), 60,092 rows (one per participant-experiment), fields `text` (natural-language transcript, choices wrapped in `<<…>>`), `experiment` (file id, 76 distinct values), `participant`. 10,681,650 choices. The "160 experiments" count is the SI tally of sub-experiments (e.g. "Decisions from experience" = 79 experiments from the Wulff et al. 2018 meta-analysis). Held-out test set `marcelbinz/Psych-101-test` is gated, CC-BY-ND-4.0. Successor repo github.com/marcelbinz/Psych-201 (Apache-2.0) adds optional per-experiment fields (`age`, `nationality`, `diagnosis`, RTs).
**Demographics / country.** **None.** The paper states Psych-101 "does not include individual-difference information" (planned for future versions). Even the one multi-country study (ruggeri2022globalizability, intertemporal choice, 11,937 participants from 61 countries) carries no country field. Per-country figures are not computable.
**Nature of the data.** Psychology-experimental throughout: multi-armed bandits, two-step tasks, risky/intertemporal choice (choices13k, CPC18, BART, Columbia Card Task), memory (recall/recognition, n-back, digit span), categorization, odd-one-out similarity (THINGS), serial reaction time, go/no-go, probabilistic learning, grid/tile exploration games, economic-style gambles. These are choices and reaction-time-style tasks, not surveys, and do not fit families (a)/(b).

### Psych-101 — paradigms with any checkable-answer content

| Experiment file | Paradigm (SI) | Source | n | Content | Verdict |
|---|---|---|---|---|---|
| jansen2021dunningkruger/exp1.csv | Grammar judgement | Jansen, Rafferty & Griffiths 2021, *Nat. Hum. Behav.* (rational model of the Dunning–Kruger effect) | 3,192 | 20 five-option grammar questions (select the grammatically correct rephrasing; truth known) **plus** self-estimates: "How many of the 20 questions do you think you will answer correctly?", "Compared to other participants… what percentile?", difficulty for "the average participant" vs "you" (0–10). | **C** (skill knowledge, not world knowledge); the "average participant" items are a within-study perception-of-others design but about task difficulty, not beliefs. |
| (test set) logical reasoning | Logical reasoning (novel domain) | same source | 3,543 | 20 logic questions + same self/other estimates | C (gated test set, CC-BY-ND). |
| zhu2020bayesian/exp1–2.csv | Probabilistic reasoning | Zhu et al. 2020 | 128 | "What is the probability that the weather will be icy and not frosty on a random day in England? You estimate <<20>>%" | A? — climatological truth exists but the study tests coherence, not accuracy; no country/demographics. |
| all other 73 files | bandits, two-step, risky choice, memory, categorization, RT, exploration games, THINGS odd-one-out, intertemporal choice | see Appendix B | 7–13,735 | choices / key presses | – |

**Psych-101 totals.** 76 experiment files (160 SI sub-experiments) screened. **(a) 0** (+1 marginal), **(b) 0**, **(c) 1** (jansen2021dunningkruger; grammar competence) (+ logical reasoning in the gated test set). Psych-101 is not usable for public-misperception work.

---

## 4. Best 10 across the three collections

1. **SocSci210 bsd7j — share of US adults who pay taxes** (a). "What percentage of adults in the United States do you think pay taxes?", 0–100, n=1,526, US, OSF 2018; per-participant with state/party; truth TPC/IRS; also self-reported taxpayer status in-sample.
2. **SocSci210 yn7mx — % of US surgeons who are male** (a). 0–100, n≈2,000 answering (3,007 study), 2019 fieldwork; truth AAMC 2019.
3. **SocSci210 4n986 — racial composition of opioid addicts** (a). % white / black / other, 0–100, n=1,517 (control 300), 2021; truth NSDUH/CDC.
4. **SocSci210 a7uk3 (= bwgjp) — annual US terrorism deaths** (a/c). 87 / 8,700 / 87,000, n=1,339, 2020, with correction treatment; truth GTD.
5. **SocSci210 h6zk9 — own income percentile** (a). "% of US households earned less than you in 2014", 0–99, n=1,506; truth CPS given `income` field.
6. **SocSci210 xweq8 — perceived views of "most people"/"most White men" on GSS gender-politics and racial-difference items** (b). Agree/disagree, n=2,088, 2024; truth GSS 2022 distributions.
7. **SimBench ESS — "Of every 100 people of working age in your country how many are unemployed?"** (a). 11 bins, ESS8 2016, Israel/Finland/Netherlands/Lithuania, n 1,600–2,250 each, aggregated; truth Eurostat/ILO.
8. **SimBench ConspiracyCorr — 9 conspiracy statements true/false** (c). 2020, 18 countries, n≈1,000 each, aggregated per country; truth: false.
9. **SimBench OSPsychMGKT — general-knowledge test with societal items** (c). 320 binary items, 5 countries (US/AU/UK/CA/DE), aggregated, `answer_value` truth; volunteer sample.
10. **SimBench Afrobarometer — "does Japan give aid to your country?"** (c). 2023, 8 countries, n=1,200–2,400, plus demographic sub-cells; truth OECD-DAC.
(Runners-up: SocSci210 5vm8g callback-study beliefs (c); SocSci210 cmxkt civics knowledge (c, n≈100); SimBench WisdomOfCrowds US brand-sales facts (c); Psych-101 jansen2021dunningkruger grammar (c).)

## 5. Licence summary

| Collection | Licence | Access | Per-participant? | Country field | Demographics |
|---|---|---|---|---|---|
| SocSci210 | **Unspecified** (no HF licence tag, no LICENSE, none in paper); TESS source data public on OSF, terms unstated | public, ungated HF | yes | no (US only); `location` = state (59 % of rows) | 16 fields (age, gender, education, income, party, ideology, ethnicity, state, …) with partial coverage |
| SimBench | CC-BY-NC-SA 4.0 (framework); 17/20 sources explicitly licensed (CC variants, MIT, CC0, academic-use), 3/20 by transformative-use claim; non-commercial | public, ungated HF | **no** (aggregated distributions) | yes for 13 datasets | country × one demographic for 5 surveys (Grouped split) |
| Psych-101 | Apache-2.0 (train); test set CC-BY-ND-4.0 gated | public HF | yes (transcripts) | **no** | **none** |

---

## Appendix A — SocSci210: all 210 studies

Verdict: A/B/C qualify; ? marginal; – attitude/preference/behaviour outcome only. n = distinct participants in the release; OSF yr = OSF project creation year (proxy).

| OSF id | Study title (OSF) | OSF yr | n | tasks | conds | Verdict |
|---|---|---|---|---|---|---|
| 2fuqc | Self-Enhancement and Expectations of Political Cynicism | 2023 | 1598 | 1 | 3 | B? |
| 3rvgz | Racialized Organizations and the Reproduction of Inequality: Assessing Support for Whiteness as | 2024 | 886 | 7 | 2 | A? |
| 4fsg5 | Accounting for the Correlation between Perceived Risks and Rewards to Crime | 2023 | 4348 | 6 | 8 | A? |
| 4n986 | The Political Effects of Opioid Addiction Frames | 2021 | 1517 | 15 | 5 | A |
| 53kjy | Unmasking Expressive Responses to Political Rumor Questions Using the List Experiment | 2020 | 6314 | 2 | 4 | C? |
| 5vm8g | Beliefs about Racial Discrimination | 2018 | 1542 | 8 | 2 | C |
| 9fsem | Motivations, priors and probability samples: A replication of Motivated Numeracy &amp; Enlighte | 2023 | 1314 | 3 | 6 | C? |
| a7uk3 | Can Factual Misperceptions be Corrected? An Experiment on American Public Fears of Terrorism | 2020 | 1339 | 7 | 5 | A/C |
| bsd7j | “The Taxpayer Gap”: Perceptions of the Taxpaying Population and Opposition to Welfare Spending | 2018 | 1526 | 8 | 3 | A |
| bwgjp | Public Fears of Terrorism, Partisan Rhetoric, and the Foundations of American Interventionism | 2020 | 1339 | 6 | 5 | A/C (dup of a7uk3) |
| c956y | Gasoline Prices, Inattentive Consumers, and the Energy Paradox | 2020 | 1250 | 5 | 2 | C? |
| cmxkt | The Determinants of Congressional Voting | 2020 | 873 | 15 | 16 | C |
| ejms3 | Are losers gullible? A new test of ideological asymmetry in conspiracy beliefs | 2019 | 2048 | 3 | 5 | C? |
| h6zk9 | How Does Economic Status Affect Social Preferences? Experimental Evidence | 2017 | 1506 | 2 | 2 | A |
| qprms | Lotteries: A Behavioral Welfare Evaluation | 2021 | 3013 | 12 | 1 | C? |
| rj3aw | How Candidates Can Signal Sincerity in an Era of Cynicism | 2021 | 769 | 6 | 3 | B? |
| vz5r4 | Not all stereotypes are equal: Consequences of partisan stereotypes on polarization | 2020 | 2013 | 92 | 4 | B?/A? |
| xfmrn | Everyone’s Doing It: Affective Polarization is Inflated by Social Pressure | 2021 | 3333 | 3 | 4 | C? |
| xvgh5 | Racial Prejudice and Paternalism in Mass Support for Foreign Aid | 2020 | 2024 | 6 | 7 | A? |
| xweq8 | Whose is the conventional thought? | 2024 | 2088 | 2 | 5 | B |
| yn7mx | Do Americans Think Surgeon = Male in 2019? | 2020 | 3007 | 2 | 3 | A |
| 326nv | Anxious Politics: The effects of immigration anxiety on trust and attitudes | 2020 | 1052 | 17 | 4 | – |
| 345ms | Is the Impending Majority-Minority United States Seen as a System Threat to White Americans? | 2020 | 617 | 14 | 2 | – |
| 3bzxg | Do Attempts to Improve Respondent Attention Increase Social Desirability Bias? | 2020 | 1168 | 6 | 4 | – |
| 3hjyt | Mechanical Asians and Animalistic Blacks: The Political Implications of The Symmetry of Two For | 2021 | 1501 | 3 | 3 | – |
| 3jwnf | Deadly Divisions in Mass Pandemic Responses | 2021 | 1008 | 4 | 5 | – |
| 3muqx | Whom Do You Believe? Assessing Credibility of the Accuser and Accused in Sexual Assault | 2020 | 1999 | 2 | 11 | – |
| 3pcdm | Public Opinion and Attributions for Health Care Costs | 2019 | 2015 | 3 | 5 | – |
| 3xy9j | An experiment on the presumption of consent to emergency medical treatment | 2020 | 2142 | 12 | 4 | – |
| 3ydty | The Division of Labor in Same-sex and Heterosexual Households | 2017 | 1024 | 17 | 8 | – |
| 48p7y | The Mechanisms of Labor Market Discrimination: How Sex, Gender Role, and Sexual Orientation Tre | 2020 | 1397 | 1 | 10 | – |
| 4gczb | Equal Representation Project | 2017 | 2123 | 3 | 3 | – |
| 4kjtn | Assessing the Breadth of Framing Effects | 2020 | 3302 | 5 | 5 | – |
| 4nyuc | Precarious or Policed Sexualities? How Race and Gender Affect the Categorization of Sexual Beha | 2020 | 2978 | 3 | 1 | – |
| 4rqy5 | The Effect of News Coverage Celebrating Inclusion in Congress | 2024 | 1607 | 2 | 2 | – |
| 4w9pz | When and How Teachers Communicate Growth Mindset Affordances to Adolescents | 2022 | 799 | 5 | 2 | – |
| 4zscf | Precarious Sexuality and Categorization of Sexual Orientation | 2017 | 2013 | 3 | 4 | – |
| 4zwv2 | Do Injustice and Power Determine Anger and Fear Toward Terrorist Groups? | 2020 | 1066 | 9 | 6 | – |
| 52ymc | Do White Americans’ Beliefs about Racial Inequality depend on the Sex of the Target Group? Evid | 2023 | 3638 | 4 | 3 | – |
| 5an26 | Gender and Physical Attractiveness as Status Beliefs | 2020 | 435 | 6 | 4 | – |
| 5b6tf | Social Class, College Debt, and the Purpose of College | 2020 | 1610 | 2 | 12 | – |
| 5g882 | Understanding How Individual Differences and Context Shape Media Effects | 2017 | 2361 | 2 | 6 | – |
| 5hqan | Gender Identity and Diversity | 2017 | 2139 | 3 | 2 | – |
| 5mt6r | Improving Measurement of Self-Reported Health: Effects of Question Context and Response Order | 2020 | 2693 | 8 | 4 | – |
| 5vyzq | Women on the Bench: Citizen Perceptions of Judge Sex and the Courts | 2020 | 356 | 4 | 2 | – |
| 6esdw | Networks in Time: Testing Contextual Effects in the 2004 General Social Survey Network Items | 2017 | 773 | 1 | 8 | – |
| 6khjm | Vignette Order and the Measurement of Subjective Well-Being | 2023 | 1600 | 1 | 7 | – |
| 6n5cz | The Legitimacy Conferring Capacity of the U.S. Supreme Court: The Influence of Institutional Sy | 2020 | 1091 | 2 | 2 | – |
| 6s2q5 | Are Population-Based Survey Experiments Truly Unparalleled? A Test Using Parallel Designs | 2020 | 592 | 5 | 5 | – |
| 6wbd7 | Does Elite Philanthropy Increase Support for Plutocracy? | 2023 | 2240 | 10 | 3 | – |
| 7jt2f | When Others' Disbelief Engenders Prejudice: Characterizing Anti-Atheist Bias in America | 2020 | 613 | 1 | 8 | – |
| 7py98 | Rising Income Inequality and the Perceived Social Structure of Economic Opportunity | 2024 | 1760 | 3 | 2 | – |
| 7rt4q | Gender Inequality in Product Markets | 2018 | 2496 | 7 | 8 | – |
| 84vy3 | User-Generated Political Communication: An Experimental Test of Perceived Credibility and Persu | 2020 | 503 | 3 | 2 | – |
| 8be6n | Understanding White Identity Management in a Changing America | 2024 | 1630 | 1 | 2 | – |
| 8ctbk | Childbearing Preferences in the Face of Work, Family, and Financial Constraints | 2024 | 1794 | 2 | 6 | – |
| 8jv6a | International Law, (Non)Compliance, and Domestic Audience Costs | 2019 | 2000 | 2 | 8 | – |
| 8khwt | Why Don't Politicians Talk About Meat? Voter Backlash and the Limits of Innovation Credit | 2022 | 2113 | 4 | 1 | – |
| 8tcj2 | Race and Big Government in the Age of Obama | 2020 | 4169 | 4 | 12 | – |
| 8ypcc | Symbols of Justice or of Social Control? Legal Authority and the Views of African Americans | 2017 | 881 | 9 | 2 | – |
| 9263n | To Do, to Have, or to Share? Valuing Experiences and Material Possessions by Involving Others | 2020 | 814 | 7 | 4 | – |
| 98muc | Displaced International Punishment | 2020 | 1568 | 5 | 6 | – |
| 9fehm | Intuitive Conservatives and Analytical Liberals: Ideology and Dual-Processing Theory | 2020 | 536 | 16 | 3 | – |
| 9n7hj | Anger: Racial Resentment Drives Opposition to Health Care Reform | 2020 | 982 | 2 | 4 | – |
| 9nphm | Telling the Story Right: Explaining Support for Transgender and Non-Binary Rights | 2022 | 2116 | 2 | 8 | – |
| 9tv2b | The ‘Democrat’ Party: Consequences (or lack thereof) of Linguistic Choices | 2022 | 1969 | 2 | 2 | – |
| 9xw67 | Blame and Bias in Trust in Public Policy Algorithms | 2023 | 1594 | 2 | 6 | – |
| a2nbf | An Experiment Testing Possible Question-Wording Effects on Key General Social Survey Indicators | 2020 | 1567 | 4 | 2 | – |
| a42yg | Conflict between curative and palliative goals among health care personnel: Elucidating psychol | 2017 | 503 | 7 | 4 | – |
| a5v96 | What fosters patients’ acceptance of Clinical Decision Support Systems? The influence of knowle | 2017 | 1211 | 3 | 7 | – |
| a693y | Effects of deliberative minipublics on public opinion: experimental evidence from a survey on S | 2020 | 5726 | 5 | 8 | – |
| ac9jm | Understanding the Role of Religious Appeals in Political Communication | 2020 | 562 | 8 | 4 | – |
| ak35q | Price Disclosure Laws for Direct-to-Consumer Pharmaceutical Advertising: Price Transparency, In | 2021 | 2138 | 9 | 9 | – |
| ams2u | The Electoral Consequences of Elite-Induced Opinion Change | 2017 | 3085 | 3 | 6 | – |
| ar9e3 | What Motivates Interest in Politics? | 2022 | 2005 | 1 | 5 | – |
| b3ve6 | Using conjoint experiments to assess policy responsiveness | 2024 | 1713 | 1 | 5 | – |
| b5a4z | Misperceptions of the Global Income Distribution and Preferences for Cross-National Redistribut | 2017 | 2057 | 3 | 5 | – (estimates not retained) |
| b87sm | How to increase the acceptance of mobile app and sensor data collection? | 2022 | 1948 | 3 | 8 | – |
| bf8p2 | Does Misery Love Company?: Exploration of a Strategic Intervention to Improve Well-being | 2019 | 1998 | 2 | 4 | – |
| bqm6j | Campaign Funding Disclosures and Mass Attitudes | 2020 | 2979 | 3 | 7 | – |
| bvkfc | Does Allowing Firms to Pay to Pollute Reduce the Moral Stigma of Pollution? | 2024 | 2449 | 4 | 4 | – |
| c38xe | Do Voting Criteria Differ across the Levels of the U.S. Federal System?  A Conjoint Experiment  | 2020 | 549 | 3 | 3 | – |
| c5r2f | Do Policy Defaults Communicate Choice-Relevant Information? | 2020 | 1107 | 3 | 12 | – |
| cdgp2 | Ballot Privacy, Voter Coercion and the 2020 US General Election | 2023 | 3358 | 11 | 6 | – |
| cug34 | Public Perception of Money in Families | 2017 | 4007 | 3 | 12 | – |
| d3agv | The Effects of Racial and Economic Threat on Support for the 2016 Presidential Candidates | 2017 | 2058 | 8 | 3 | – |
| d3zvr | Additional Sources of Negative Partisanship: Judging Others’ Values based on Political Affiliat | 2022 | 2011 | 5 | 5 | – |
| de5hx | Risk Orientations, Status Quo Frames, and Electoral Choice | 2020 | 991 | 2 | 3 | – |
| dehmv | Using Experiments to Estimate Racially Polarized Voting | 2017 | 1584 | 1 | 6 | – |
| dh3nj | Public Perceptions of Prenatal Alcohol Consumption | 2020 | 2002 | 2 | 12 | – |
| dkhgv | Social Desirability Bias and Support for Military Veterans of the Iraq/Afghanistan Wars | 2020 | 4135 | 2 | 6 | – |
| e2pyb | Health-Related Racial Inequality Motivates Support for Action | 2024 | 1605 | 3 | 3 | – |
| e45hu | Racial Bias in Perceptions of Others’ Pain | 2020 | 2149 | 4 | 5 | – |
| ef6my | All in the Family: The Effects of Familial Attitudes on Women’s Support for Pro-Women Policies | 2022 | 800 | 10 | 5 | – |
| egmxd | Do Sustainability Labels Lead to More Sustainable and Healthier Food Choices? | 2023 | 5055 | 5 | 3 | – |
| ervm8 | Experiments to Reduce the Overreporting of Voting: A Pipeline to the Truth | 2020 | 2515 | 1 | 3 | – (self-reported turnout) |
| es4xw | Perceptions of Diversity Across Groups | 2020 | 2498 | 3 | 4 | – |
| evnyh | Impact of response scale direction on survey responses to factual/behavioral questions | 2020 | 1724 | 10 | 12 | – |
| fct42 | What Counts as Racism? How Conceptual Disagreement Fuels Social and Political Division | 2023 | 2030 | 7 | 2 | – |
| ftwqy | Devaluation and Valuation in the Labor Market | 2020 | 606 | 22 | 2 | – |
| fxcn4 | Do Victims’ Race and Gender Identity Interact to Predict the Perceived Credibility of Sexual Ha | 2023 | 2112 | 6 | 4 | – |
| g59sr | Testing the Effects of Message Framing on Support for Poverty Relief | 2020 | 2204 | 7 | 5 | – |
| gdrbk | Polls that Matter: Dynamics of Horse Race Polling and Public Evaluation of Poll Reports | 2017 | 2035 | 2 | 12 | – |
| gx6hp | Consequences of Violent Political Rhetoric | 2020 | 509 | 11 | 2 | – |
| gzdnf | But how do you feel about climate change? Assessing affective reactions to climate change | 2020 | 610 | 18 | 3 | – |
| h84nt | Voting vs. Being a Voter: Exploring the Process Behind a Phrasing Effect On Turnout | 2020 | 1554 | 8 | 2 | – |
| hgmu6 | Backlash Effect? White Americans' Response to the Coronavirus Pandemic | 2021 | 591 | 10 | 2 | – |
| hjn6m | Judgments of Extremism and Social Information | 2022 | 4061 | 3 | 3 | – |
| hu45w | Factors Affecting Public Opinion on Transgender Medical Care Refusal | 2020 | 5028 | 5 | 16 | – |
| hz5rt | Is Congress More Polarized than the Public Because it is More Informed than the Public? | 2020 | 3364 | 1 | 4 | – |
| j38gd | Gender and Non-Attitudes on Foreign Policy | 2020 | 2601 | 1 | 2 | – |
| j6xgs | Introducing a Novel Framework for Understanding The Relationships Between Busyness, Idleness, a | 2020 | 1197 | 6 | 2 | – |
| j986z | An Imperfect Match? How Gender and Race Influence Perceptions of Job Applicants by Qualificatio | 2021 | 1814 | 7 | 8 | – |
| jf46x | Smallpox Vaccine Recommendations: Could Trust be a Shot in the Arm? | 2020 | 520 | 20 | 2 | – |
| jkspw | Behavioral Reactions to Skin Infections: Informing Agent-Based Modeling of the MRSA Epidemic | 2020 | 1980 | 6 | 2 | – |
| jmtyn | Can We Finish the Revolution? Gender, Work-Family Ideals, and Institutional Constraint | 2021 | 1051 | 2 | 6 | – |
| jtgyq | Explaining the Prevalence of White Biological Racism against Blacks | 2017 | 1370 | 2 | 2 | – |
| k9ahx | Assessing the Stability of Value Systems in the Mass Public | 2020 | 1268 | 26 | 6 | – |
| k9bwj | The Influence of the Terms We Use on Measures of Racial Attitudes | 2022 | 2110 | 4 | 4 | – |
| kryns | The Future of Latinos’ Policy Attitudes Amid the Rising Diversity in the United States | 2024 | 818 | 23 | 3 | – |
| kv3sd | Perceptions of Legality and Civil Justice | 2024 | 1803 | 3 | 3 | – |
| kwfs3 | Economic Spillovers of Political Polarization | 2017 | 3070 | 1 | 3 | – |
| m52pd | Women’s College Advantage and Public Perception of College Value in the Labor Market | 2018 | 2323 | 14 | 4 | – |
| m7vhz | Inattention to Game Form | 2019 | 2016 | 6 | 2 | – |
| mebng | New generation, new notion of news? Measuring news-ness based on relevance, topic, and context  | 2022 | 799 | 4 | 8 | – |
| mebw9 | Which College Graduates are Perceived as Trainable for Today’s Work World? Perceptions of Race, | 2023 | 4891 | 9 | 96 | – |
| mkgvp | Affective Architecture: Isolating the Influence of Physical Environment on Perceptual and Behav | 2021 | 732 | 3 | 2 | – |
| mp3dr | Americans' Support for Workplace Interventions for Combating Racial and Gender Bias: The Impact | 2020 | 4161 | 8 | 6 | – |
| mwj3k | The Political Effects of Large Number Estimation | 2017 | 2095 | 1 | 2 | – (estimates not retained) |
| my275 | Vaccine Nationalism and Redistributive Preferences | 2023 | 4393 | 2 | 6 | – |
| mzm26 | Helping the Homeless: Empathy, Race, and Perceptions of Homelessness in America | 2017 | 742 | 4 | 4 | – |
| n8azj | Evangelical or Born-Again Christian: Unpacking a Double-Barreled Question | 2020 | 2901 | 3 | 3 | – |
| n96d8 | Gun Control, Attitude Change, and Bayesian Updating | 2017 | 1328 | 4 | 3 | – |
| nb4xg | A Randomized Experiment to Test the Effects of Message Frames on Social Stigma and Support for  | 2018 | 4057 | 2 | 10 | – |
| ncs7k | Cancel Culture for Friends, Consequence Culture for Enemies: The Effects of Ideological Congrue | 2022 | 2006 | 2 | 4 | – |
| ndhyr | Patient Responses to Medical Error Disclosure: Does Compensation Matter? | 2020 | 2106 | 5 | 16 | – |
| nhgxf | Emotional Reactions to Terrorism and Candidate Evaluations | 2017 | 607 | 10 | 3 | – |
| nj5dx | How Social Class and the Framing of Income Inequality Affect Solidarity Within &amp; Across Gro | 2018 | 1814 | 11 | 2 | – |
| nk9jd | Can We Reduce Affective Polarization in the Mass Public? | 2017 | 2805 | 5 | 2 | – |
| nprqu | The Effects of Exposure to Women Candidates on Adolescents’ Political Attitudes | 2022 | 798 | 3 | 4 | – |
| nst3w | How Candidate Race Conditions Voter Responses to Negative Ads | 2020 | 1201 | 7 | 6 | – |
| pb2rr | Black–White Relations in the Wake of Hispanic Growth: Generosity and Identification | 2017 | 780 | 5 | 2 | – |
| pjneh | Optimizing Surveys: Studying Gender and Health Among LGBT Americans | 2024 | 2403 | 6 | 32 | – |
| pq5wm | Big Trouble from Not-so-Little China: The Culture of Honor and Aggressive Opposition to China's | 2020 | 312 | 3 | 2 | – |
| prf7d | Educational Attainment and Stigmatization in Prisoner Reentry | 2021 | 1995 | 1 | 2 | – |
| pxb6n | Taking Race at Face Value | 2020 | 237 | 4 | 15 | – |
| py9kw | Reframing Women’s Issues: How Intersectional Identity Frames Affect Women’s Political Attitudes | 2020 | 824 | 8 | 8 | – |
| py9q3 | Attitudes toward the Employment of Mothers and Fathers | 2020 | 2523 | 14 | 7 | – |
| q8ra3 | Human Rights Shaming, Compliance, and Nationalist Backlash | 2020 | 1907 | 6 | 5 | – |
| q9w6s | Candidate Asian-ness and Descriptive Representativeness | 2022 | 3179 | 6 | 5 | – |
| qkhdg | Understanding Ideal Descriptive Representation | 2023 | 1964 | 2 | 6 | – (ideal, not perceived) |
| qmfy4 | Why Hillary Rodham Became Hillary Clinton: Consequences of Non-Traditional Last Name Choice in  | 2020 | 2588 | 6 | 6 | – |
| qzd3f | A Conditional Commitment? Partisan Identity and Support for Democracy in the United States | 2021 | 4014 | 1 | 2 | – |
| r5hwx | Race, Religion, and American Support for Humanitarian Intervention | 2018 | 3427 | 4 | 5 | – |
| r9v2d | The Intersection of Religion and Politics: A Two-Way Street | 2020 | 1511 | 6 | 2 | – |
| rdmus | Terrorism Suspect Religious Identity and Public Support for Controversial Detention and Interro | 2020 | 1118 | 2 | 5 | – |
| rpw4u | Cross-National Replication of Questions Design Experiments | 2017 | 1024 | 2 | 2 | – |
| rs65g | Do Better Labels Lead to Better Choices? Evidence from Energy-Efficiency Labels | 2020 | 2434 | 1 | 4 | – |
| s2rd5 | Public Attitudes about Political Equality | 2020 | 2006 | 1 | 5 | – |
| s43kb | How Conflict Orientation Influences Emotional and Political Responses to Incivility | 2017 | 3088 | 10 | 4 | – |
| savkp | Emotion and Response to Physician-Provided Genetic Weight Management Messages | 2020 | 548 | 6 | 6 | – |
| sd7cf | Framing in Noisy Informational Environments | 2020 | 2069 | 2 | 12 | – |
| sdq2z | Do liberals and conservatives differ in attitudes towards new housing development? A conjoint e | 2017 | 3015 | 2 | 3 | – |
| sffyb | Saving for retirement vs. Saving for a retirement with others: Motivating saving by framing ret | 2017 | 1304 | 13 | 2 | – |
| sh4px | Self-Affirmation and Affect: Effects on Implementation Intentions | 2020 | 1161 | 4 | 2 | – |
| sjrpn | Determinants of Belief in Conspiracy Theories | 2020 | 1996 | 6 | 1 | – |
| t8xq7 | American Responses to the Syrian Refugee Crisis | 2018 | 2058 | 1 | 8 | – |
| t936a | Fairness and Favorability Assessments of Differential Parental Investment in the U.S. | 2020 | 2006 | 8 | 2 | – |
| tcg8p | Do notifications affect consumers willingness to incur power outages? Evidence from Public Safe | 2023 | 2065 | 1 | 3 | – |
| tuyjc | How Group Identity Shapes Opioid Treatment Policy Opinion | 2020 | 3107 | 4 | 12 | – |
| usywt | Distributive Justice in American Healthcare | 2022 | 2012 | 3 | 3 | – |
| ux8qt | Can an Attribution Frame Decrease the Impact of a Consideration on Presidential Approval? | 2020 | 2360 | 5 | 4 | – |
| v3bfk | Optimizing Schools? Public Perceptions of Algorithmic versus Status Quo Prioritization in K-12  | 2023 | 4341 | 4 | 12 | – |
| v5u8r | The Politics of Skin Color: Skin Color as a Politicized Identity for African Americans | 2020 | 1043 | 6 | 5 | – |
| v6kqy | The Tesla effect: Increasing Republican support for electric vehicle adoption through engagemen | 2024 | 2458 | 6 | 4 | – |
| v6nhw | Burden Sharing and Collective Action: A Study of Opinion on Opioid Treatment Funding | 2019 | 2004 | 2 | 4 | – |
| vemrp | Accidental Environmentalists: Examining the Effect of Income on Positive Social Evaluations of  | 2018 | 2594 | 7 | 4 | – |
| vhycz | Collective Memory and Autobiographical Memory: Bridging the Divide | 2020 | 2068 | 2 | 6 | – |
| vnm9y | Political Cue Taking on Social Media Among Teens | 2022 | 799 | 3 | 4 | – |
| w72cz | Can masking of video data reduce perceived invasion of privacy? | 2020 | 2086 | 4 | 4 | – |
| w7mnc | Consuming Values: Estimating Consumer Demand for Corporate Social Responsibility | 2023 | 2556 | 5 | 5 | – (told truth first) |
| waq4m | Xenophobic Rhetoric and Its Political Effects on Latinos | 2020 | 1203 | 5 | 3 | – |
| wmsah | Equivalency Framing of Societal Problems and Policy Solutions | 2021 | 3518 | 4 | 16 | – |
| wn3y9 | Untangling a Dislike for the Opposing Party from a Dislike of Parties | 2017 | 2117 | 1 | 6 | – |
| x2ztf | Two-Sided Collective Action: An Experimental Study of Grocery Consumers’ Behavior | 2023 | 4125 | 3 | 8 | – |
| xc4yq | Terrorist Threat: Overreactions, Underreactions, and Realistic Reaction | 2020 | 591 | 12 | 3 | – |
| xtvu5 | Effects of Misinformation News Coverage on Media Trust | 2021 | 2118 | 11 | 2 | – (no truth) |
| xy8jw | The Emotional Substrates of Support for Authoritarian Populists | 2017 | 711 | 7 | 3 | – |
| xykr7 | Parental Incarceration and School Discipline: Examining the Effect of Parental Incarceration on | 2017 | 206 | 2 | 5 | – |
| xym9d | Does Harsh Language Referring to Immigrants Translate into Harsher Preferences for Immigration  | 2020 | 2248 | 3 | 6 | – |
| y9nb7 | The Effects of Exposure to Women Candidates on Political Attitudes | 2022 | 1000 | 4 | 4 | – |
| yc2qb | Educational Rankings and Adolescent Perceptions of College Cost | 2022 | 796 | 2 | 2 | – |
| ye2ej | The Wages of Parenthood: At the Intersection of Sexual Orientation and Child Caregiving | 2017 | 924 | 11 | 11 | – |
| yg958 | Do Messages That Encourage the Use of They/Them Pronouns Influence Public Opinion? | 2023 | 1600 | 5 | 4 | – |
| yh2ef | Attitudes, Rhetoric, and Acceptance of Political Compromise | 2020 | 1191 | 4 | 4 | – |
| yjvpn | The De-gendering and Dehumanization of Transgender People | 2024 | 914 | 5 | 6 | – |
| yn4gf | The Social Construction of Partisanship: Misperceptions About Party Composition and Partisan Id | 2018 | 2216 | 2 | 3 | – (estimates not retained) |
| yp736 | Politics and purity: The effect of elite partisan cues on pathogen perceptions | 2023 | 1947 | 6 | 3 | – |
| yuazs | Priming, Projection, or Both? Reevaluating the Classic Priming Hypothesis | 2020 | 2085 | 3 | 3 | – |
| yv2ta | Opting into Work-Family Policies: Comparing the Effects of Material and Cultural Concerns | 2017 | 1961 | 4 | 20 | – |
| z358z | Randomized Drug Trials without Consent? The Public's Perspective | 2017 | 2096 | 5 | 4 | – |
| z6gts | An Experiment in the Measurement of Social and Economic Ideology | 2020 | 546 | 2 | 1 | – |
| zaqkm | Causal Attributions, Treatability, and Mental Illness Stigma: An Experimental Study | 2024 | 1607 | 3 | 40 | – |
| zb5nv | The Flexible Correction Model and Party Labels | 2020 | 1183 | 4 | 6 | – |
| zmtbw | Does Political Incivility Polarize? Considering the Role of Intergroup Dynamics | 2023 | 2273 | 5 | 5 | – |
| zrwjp | The Barriers of Buying Happier Time | 2017 | 1272 | 2 | 2 | – |
| zsekp | Informing the Public or Information Overload? The influence of school accountability data forma | 2020 | 1099 | 3 | 4 | – |
| ztwqy | Understanding the Expense Prediction Bias | 2017 | 1285 | 11 | 3 | – |
| zv3wc | Portrayals of Serious Mental Illness: Precursor to Violence or Treatable Health Condition? | 2017 | 2841 | 3 | 8 | – |
| zx5b8 | Do the benefits of receiving affectionate touch generalize beyond satisfied couples? | 2021 | 1140 | 7 | 4 | – |

## Appendix B — Psych-101: all 76 experiment files

| experiment file | participants | verdict |
|---|---|---|
| badham2017deficits/exp1.csv | 85 | – (experimental choice/RT task) |
| bahrami2020four/exp.csv | 869 | – (experimental choice/RT task) |
| collsiöö2023MCPL/exp1.csv | 70 | – (experimental choice/RT task) |
| collsiöö2023MCPL/exp2.csv | 74 | – (experimental choice/RT task) |
| collsiöö2023MCPL/exp3.csv | 88 | – (experimental choice/RT task) |
| cox2017information/exp1.csv | 424 | – (experimental choice/RT task) |
| enkavi2019adaptivenback/exp1.csv | 470 | – (experimental choice/RT task) |
| enkavi2019digitspan/exp1.csv | 472 | – (experimental choice/RT task) |
| enkavi2019gonogo/exp1.csv | 463 | – (experimental choice/RT task) |
| enkavi2019recentprobes/exp1.csv | 471 | – (experimental choice/RT task) |
| feng2021dynamics/exp1.csv | 26 | – (experimental choice/RT task) |
| flesch2018comparing/exp1.csv | 320 | – (experimental choice/RT task) |
| frey2017cct/exp1.csv | 1368 | – (experimental choice/RT task) |
| frey2017risk/exp1.csv | 1331 | – (experimental choice/RT task) |
| garcia2023experiential/exp1.csv | 87 | – (experimental choice/RT task) |
| garcia2023experiential/exp2.csv | 87 | – (experimental choice/RT task) |
| garcia2023experiential/exp3.csv | 86 | – (experimental choice/RT task) |
| garcia2023experiential/exp4.csv | 86 | – (experimental choice/RT task) |
| gershman2018deconstructing/exp1.csv | 40 | – (experimental choice/RT task) |
| gershman2018deconstructing/exp2.csv | 40 | – (experimental choice/RT task) |
| gershman2020reward/exp1.csv | 74 | – (experimental choice/RT task) |
| hebart2023things/exp1.csv | 11122 | – (experimental choice/RT task) |
| hilbig2014generalized/exp1.csv | 73 | – (experimental choice/RT task) |
| jansen2021dunningkruger/exp1.csv | 3192 | C (grammar MC with truth + self/other estimates) |
| kool2016when/exp1.csv | 179 | – (experimental choice/RT task) |
| kool2016when/exp2.csv | 188 | – (experimental choice/RT task) |
| kool2017cost/exp1.csv | 93 | – (experimental choice/RT task) |
| kool2017cost/exp2.csv | 88 | – (experimental choice/RT task) |
| krueger2022identifying/exp1.csv | 1755 | – (experimental choice/RT task) |
| kumar2023disentangling/exp1.csv | 707 | – (experimental choice/RT task) |
| lefebvre2017behavioural/exp1.csv | 44 | – (experimental choice/RT task) |
| lefebvre2017behavioural/exp2.csv | 33 | – (experimental choice/RT task) |
| levering2020revisiting/exp1.csv | 126 | – (experimental choice/RT task) |
| levering2020revisiting/exp2.csv | 102 | – (experimental choice/RT task) |
| ludwig2023human/exp0.csv | 59 | – (experimental choice/RT task) |
| ludwig2023human/exp1.csv | 19 | – (experimental choice/RT task) |
| ludwig2023human/exp2.csv | 18 | – (experimental choice/RT task) |
| peterson2021using/exp1.csv | 13735 | – (experimental choice/RT task) |
| plonsky2018when/exp1.csv | 216 | – (experimental choice/RT task) |
| popov2023intent/exp1.csv | 43 | – (experimental choice/RT task) |
| popov2023intent/exp2.csv | 42 | – (experimental choice/RT task) |
| popov2023intent/exp3.csv | 47 | – (experimental choice/RT task) |
| ruggeri2022globalizability/exp1.csv | 11937 | – (intertemporal choice; 61-country sample but no country field) |
| sadeghiyeh2020temporal/exp1.csv | 78 | – (experimental choice/RT task) |
| schulz2020finding/exp1.csv | 110 | – (experimental choice/RT task) |
| schulz2020finding/exp2.csv | 72 | – (experimental choice/RT task) |
| schulz2020finding/exp3.csv | 112 | – (experimental choice/RT task) |
| schulz2020finding/exp4.csv | 99 | – (experimental choice/RT task) |
| schulz2020finding/exp5.csv | 141 | – (experimental choice/RT task) |
| somerville2017charting/exp1.csv | 78 | – (experimental choice/RT task) |
| speekenbrink2008learning/exp1.csv | 23 | – (experimental choice/RT task) |
| steingroever2015data/exp1.csv | 410 | – (experimental choice/RT task) |
| steingroever2015data/exp2.csv | 13 | – (experimental choice/RT task) |
| steingroever2015data/exp3.csv | 88 | – (experimental choice/RT task) |
| tomov2020discovery/exp2.csv | 219 | – (experimental choice/RT task) |
| tomov2020discovery/exp4.csv | 67 | – (experimental choice/RT task) |
| tomov2020discovery/exp5.csv | 346 | – (experimental choice/RT task) |
| tomov2020discovery/exp7.csv | 157 | – (experimental choice/RT task) |
| tomov2021multitask/exp1.csv | 196 | – (experimental choice/RT task) |
| tomov2021multitask/exp3.csv | 184 | – (experimental choice/RT task) |
| waltz2020differential/exp1.csv | 36 | – (experimental choice/RT task) |
| wilson2014humans/exp1.csv | 27 | – (experimental choice/RT task) |
| wilson2014humans/exp2.csv | 7 | – (experimental choice/RT task) |
| wilson2014humans/exp3.csv | 68 | – (experimental choice/RT task) |
| wilson2014humans/exp4.csv | 80 | – (experimental choice/RT task) |
| wilson2014humans/exp5.csv | 39 | – (experimental choice/RT task) |
| wise2019acomputational/exp1.csv | 57 | – (experimental choice/RT task) |
| wu2018generalisation/exp1.csv | 78 | – (experimental choice/RT task) |
| wu2023chunking/exp1.csv | 132 | – (experimental choice/RT task) |
| wu2023chunking/exp2.csv | 106 | – (experimental choice/RT task) |
| wulff2018description/exp1.csv | 1981 | – (experimental choice/RT task) |
| wulff2018sampling/exp1.csv | 3942 | – (experimental choice/RT task) |
| xiong2023neural/exp1.csv | 30 | – (experimental choice/RT task) |
| zhu2020bayesian/exp1.csv | 55 | A? (weather probability estimates, England) |
| zhu2020bayesian/exp2.csv | 73 | A? (weather probability estimates) |
| zorowitz2023data/exp1.csv | 139 | – (experimental choice/RT task) |
