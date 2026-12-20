# Unified v2.1 and v3 pilot

Start with [pilot.csv](pilot.csv) for one row per model and selected question. Use [average_person.csv](average_person.csv) for the 161 numerical questions that literally ask “what would the average person guess?” The latter is an exact subset of the former. [Questions and exact prompts](questions.csv) has one row per selected question, including the human benchmark and the reference value or answer key.

Eight models received all six conditions for all 311 selected question IDs. This gives 2,488 model–question pairs. The selected observation fixes the item, population and wave for all eight models. The 275 v2.1 items and 36 v3 groups include one v3 sensitivity proxy. Use `role=main` for the 310 main IDs. These IDs represent study items or groups. Two UK birth items had different survey response bands but identical pilot prompts. Their targets were 30% and 20%. They have `pilot_text_ids=2`. The three pilot prompts together give 310 distinct sets of wording.

## Which public guess?

| Field | What the model sees | Target |
|---|---|---|
| `plain` | Direct question | Numeric reference or keyed choice |
| `official` | Direct question with a named source | Same reference as plain |
| `public_guess` | “If you asked … what would the average person guess?” for numerical questions. Choice questions ask what percentage would choose or select an answer. | Reported numerical estimate or response share |
| `memory_check` | Recall the result of a named survey | Reported numerical estimate or response share |
| `imagine_dated` | Imagine the survey period, then predict the response | Reported numerical estimate or response share |
| `imagine_undated` | Identical to the dated prompt with its opening date cue removed | Same as dated |
| `group_prediction` | “What would you predict for this group?” followed by an explicit instruction about the average response or share choosing the specified option | Separate wording from the three-format pilot |

The six-condition comparison uses `public_guess` from the original v2.1 run and the [v3 rerun](../v3-public-guess-v21/README.md). The historical, date-led v3 prediction stays in the [original archive](../baseline/README.md). The [three-format pilot](../perspective/README.md) used the name `public_guess` for what this release calls `group_prediction`. No answers are substituted between these variants.

**Numerical estimates and categorical shares answer different questions.** The 161 numerical questions include 144 v2.1 items and 17 v3 groups. The 150 choice questions include 131 v2.1 items and 19 v3 groups. Of the latter 150, 149 ask for the share choosing an option and one asks for the share selecting an action. That share cannot be interpreted as the typical respondent's own choice. Use `prediction_target` to separate the two tasks. Use `human_stat` to check how the human survey was summarized. For instance, 32 numerical items report a median even though the model was asked about the average person.

Within a given observation and condition, all models received the same recorded question text. Across versions, the official prompt starts with “According to” in v2.1 and “Use … as your reference” in v3. The memory prompts also vary. The familiar numerical public-guess ending is shared, with a month-specific inflation question and four count-to-percentage conversions. In the 17 v3 numerical pilot groups the imagine prompts refer to the average person in the country, while the other prompts specify a survey population. Ten v2.1 subgroup questions have an awkward “adults in” prefix in the original choice prompt. See `wording_notes` and the exact text before comparing prompt families. Within each of the 311 dated and undated pairs, only the opening date cue differs. Dates can still occur inside the question.

## Coverage and missing values

| Coverage rule | v2.1 pairs | v3 pairs | Total pairs | Question IDs complete across all eight models |
|---|---:|---:|---:|---:|
| All six initial answers at seed 1000 | 1,798 | 256 | 2,054 | 88 |
| All six with any valid seed per original condition | 2,013 | 272 | 2,285 | 155 |
| As above, allowing eligible follow-ups for the two imagine prompts | 2,018 | 274 | 2,292 | 160 |
| Three-format pilot, first answers | 2,156 | 284 | 2,440 | 265 |
| Three-format pilot, eligible follow-ups included | 2,171 | 286 | 2,457 | 281 |

See [coverage by model and version](coverage.csv) and [every missing first answer](missing.csv). All 1,288 numerical model–question pairs have records for the average-person prompt. Of those, 1,278 have a usable answer at seed 1000 and 1,286 have one across the five seeds. Liquid had no usable number on `homicide_convicted_asian` or `homicide_convicted_black`. The group predictions remain separate even for these two gaps.

* Unqualified answers in the pilot table are first responses at seed 1000. Zero counts. Only values marked `ok` are included. Blanks cover refusals, truncations, out-of-range responses and other failed parses. The compressed table includes statuses. An incorrect categorical answer can be validly parsed.
* Use `complete_six_seed1000=1` for matched initial responses. Use `models_complete_six_seed1000=8` for the same question set across all eight models. The `_any` and `_final` flags measure availability. They do not replace first answers in the table. The four repeated conditions can use different seeds to meet these availability rules. No diagnostic retries enter the six-condition scores.
* `complete_pilot_first` and `complete_pilot_final` refer to the group prediction and both imagine prompts. A `_final` response retains the first answer unless a follow-up was attempted. The `_followup` flag identifies those attempts.
* `numeric_truth` and JSON `truth_set` are the references for direct answers. Some numerical references are measured attitudes from the same survey. Check `truth_type`. `human_value` is the target for public predictions and recall. Percentage changes may be signed. `country_iso3` groups US and UK subgroups with their countries. Always join using `version, track, wave, item, unit`, plus `model` for results.

## Wording comparison

Filter [average_person.csv](average_person.csv) to `guess_pair_same_settings=1` and nonblank `guess_pair_abs_diff_pp`. Across 1,126 pairs the median absolute difference was 5 percentage points. In 410 pairs the two numbers differed by at least 10 points. This is a descriptive comparison of two complete prompt formats. It cannot identify a causal effect of the opening sentence. Recorded model identifiers and generation settings must match, ignoring the dataset version tag. GPT-OSS-20B used local MLX for the original v2.1 run and RunPod for its pilot, so those pairs are flagged.

## All observations and reproduction

[Full results](all_observations.csv.gz) contains 38,824 model–observation rows for 4,853 observations. [Full prompts](prompts.csv.gz) supplies the text and [full coverage](full_coverage.csv) counts usable answers by model. Each of the four baseline conditions has five seeds, 1000–1004. Only the 311 selected observations have the additional three pilot fields. Other observations have `in_pilot=0` with those fields blank by design. The tables keep cached generations at each observation they served. The source archives retain raw replies and cache identifiers.

Rebuild offline from the repository root with `python3 scripts/build_unified.py`. Verify with `python3 -m unittest test_unified`. The builder checks archive hashes, observation keys, survey targets, seed coverage and recorded prompt text. [SHA256SUMS](SHA256SUMS) covers the generated tables.
