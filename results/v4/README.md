# v4 pilot results and survey data

Use [pilot.csv](pilot.csv) for the **eight-model pilot**. Its 2,488 rows cover 311 selected survey observations, one per question group, paired with each model. There are 30 columns. The [full benchmark](dataset/README.md) has 4,853 observations and retains the other countries, populations and survey waves.

## Reading a row

| Columns | Meaning |
|---|---|
| `question_id`, `version` | Benchmark question group and source release. In v4, the CSV keeps the original run labels (v2.1 or v3). |
| `human_question` | Available wording from survey materials. Some entries are partial or use chart labels. Wording is blank for 19 groups. |
| `country`, `population` | Geographic context and sampled population. A population can be a subgroup. |
| `question_type`, `human_response_type` | Subject and original human response format. A numeric calculation can be scored as a share correct. |
| `study`, `survey_year` | Survey attribution and timing. Reference statistics may have a different vintage. |
| `human_result_pct`, `human_statistic` | Reported human summary and how it was computed. Use both columns when comparing estimates. |
| `ground_truth`, `ground_truth_source` | Reference value or accepted answer and its evidence. This can be a statistic, a survey measurement, a key or a proxy. |
| `model` | Model identifier. The pair of `question_id` and `model` uniquely identifies a pilot row. |
| Seven pairs of `*_prompt` and `*_response` | Logged prompt or conversation and the selected parsed answer. A numeric zero is a valid response. A blank means no usable value. |
| `retry_used` | Pipe-separated conditions with a recovered answer, including retries of the original prompt with a higher token limit. Blank means no selected answer came from a retry. |
| `followup_used` | Pipe-separated conditions whose selected response came from a follow-up. An empty field means none. |

### Seven conditions

| Prefix | Task | Blank responses |
|---|---|---:|
| `plain` | Answer directly. | 28 |
| `official` | Answer with a named reference source. | 40 |
| `public_guess` | Predict an average guess or the share choosing a specified response. | 5 |
| `memory_check` | Recall the named survey's reported result. | 12 |
| `imagine_dated` | Predict the response from the specified time period. | 2 |
| `imagine_undated` | Predict the response without the opening date cue. | 1 |
| `group_prediction` | Predict a response for the group using the shared introduction. | 6 |
| **Total** | **17,416 prompt slots** | **94** |

Use `retry_used` for the broad recovery flag. It identifies **503 answers across 398 rows**, including 69 recovered by rerunning the original prompt with more tokens. The remaining 434 used a follow-up or a fresh request for an estimate across 360 rows. Of those prompts, 427 are JSON arrays of messages and seven are plain text with additional instructions. Use the flag to identify them. A follow-up can result from a refusal, a format issue or a cutoff.

### Choosing the comparison value

Use the reference for direct and official answers. For public predictions, check whether the question asks for an average estimate or a response share. For recall, check the statistic named in the prompt.

**French inflation is a special case.** For `perceived_inflation_12m`, the unified pilot records the ECB winsorized mean of 3.8%. The [selected observation](raw_runs/perspective/pilot.csv) and the memory prompt use the median of 2.1%. The official inflation reference is 0.7%. The [source table](https://github.com/tanya-bas/misperception-bench/blob/archive/data/v2/inflation_perceived_2025/pairs.csv) retains both survey statistics. The other 310 pilot groups have matching human values across the two CSVs.

The immigration-status question `immigrants_more_legal_or_illegal` has an indirect reference. Keep it separate for sensitivity analysis.

## Finding the original files

The [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive/results/) preserves the original result folders and preliminary reports at commit `285d12c`. Its `results/v3/` contains just the 36 additions. On this branch [dataset/](dataset/) includes all 311 groups. The active baseline includes the 86,560 corrected public-guess records in place of the superseded records. The historical comparison and previously tracked retry logs remain on the archive branch.

| Need | Location |
|---|---|
| Current inputs and survey coverage | [Cumulative v4](dataset/) and [counting rules](dataset/README.md) |
| Corrected four conditions, five samples per model and observation | [Baseline archives](raw_runs/baseline/README.md) · [Observation coverage](raw_runs/baseline/by_observation.csv) |
| Historical wording comparison for the 36 additions | [Rerun and paired comparisons](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3-public-guess-v21) |
| Three perspective conditions and earlier results | [Perspective experiment](raw_runs/perspective/README.md) · [Selected survey inputs](raw_runs/perspective/pilot.csv) |
| Earlier inputs for the 36 groups alone | [v3 additions](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3) · [Dated and undated prompts](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3-perspective) |
| Older releases and scoring | [v0](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v0) · [v1](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v1) · [v2](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v2) · [Cumulative v2 and v2.1](dataset/README.md#historical-v21-and-v2) |

These archives overlap. Appending them to the pilot would double-count observations. The earlier experiments have their own recovery and coverage counts. Run `python3 -m unittest tests.test_unified_pilot` from the repository root to check the current CSV offline.
