# Public beliefs across v2.1 and v3

For the current seven-condition table and recovery counts, see the [unified pilot guide](../../README.md). This folder documents the earlier experiments. Its [pilot.csv](pilot.csv) contains selected inputs and prompts.

## Combined results

[combined_questions.csv](combined_questions.csv) joins the original four prompts to the standardized public guess and two new imagine prompts for each of 311 selected observations and eight models. Each row matches the model, dataset, track, item, wave and population. The table has 2,200 v2.1 rows and 288 v3 rows. No new inference is required to build it.

| Column group | Interpretation |
|---|---|
| `original_plain_0` through `_4` | Five direct answers to the underlying question |
| `original_official_0` through `_4` | Five answers with the reference source named |
| `original_public_guess_0` through `_4` | Five predictions using the corrected public-guess wording |
| `original_memory_check_0` through `_4` | Five responses about the reported survey result |
| `pilot_public_guess_*` | Standardized public guess |
| `pilot_imagine_dated_*` | Imagine the survey period |
| `pilot_imagine_undated_*` | Same imagine prompt with the date cue removed |

Use the three `pilot_*_first` fields for a matched comparison of prompt wording. The `_final` fields retain the first answer unless an eligible follow-up replaced it. These are two views of the same trial. Blanks mark unparsed or missing values. The original direct and official answers can be categorical labels. Compare them against the relevant answer key, while `human_pct` is the survey target for predictions of public responses.

Only the [original source records](../baseline/README.md) cover the other countries, subgroups and waves. To rebuild this combined table, first regenerate the pilot tables as described below, then run `python3 scripts/verify_baseline.py`.

### Did every model get all six questions?

The [six-prompt audit](six_prompt_coverage.csv) covers every model and selected question. It counts `plain`, `official` and `memory_check` from the original run, then `public_guess`, `imagine_dated` and `imagine_undated` from the newer pilot. The combined file also includes the corrected baseline public guess.

* All 2,488 model–question pairs have records for all six types. The first three columns of response counts range from zero to five. The three pilot indicators per stage are zero or one. Counts measure the availability of parsed answers, regardless of accuracy. A model prediction of 0% counts as an answer.
* `complete_first` requires at least one parsed answer for each original type and all three initial pilot answers. This holds for 2,266 pairs. `complete_final` uses eligible pilot follow-ups and holds for 2,278 pairs.
* `missing_final` lists remaining gaps. The unified pilot CSV records subsequent recoveries in `retry_used`.

## Eight-model results

All eight models completed 933 pilot records each. The [coverage table](coverage.csv) counts questions with three usable answers and gives the count for each format. The [35 missing answers](missing_answers.csv) remain missing. Zero is a valid prediction.

| Dataset | Questions | Requested | Usable first answers | Usable after follow-up |
|---|---:|---:|---:|---:|
| v2.1 | 275 | 6,600 | 6,547 | 6,568 |
| v3 additions | 36 | 864 | 859 | 861 |
| Combined | 311 | 7,464 | 7,406 | 7,429 |

The [question-level file](by_question.csv) has two rows per model and question. Filter `stage` to `first` for the original answers or `final` to include eligible follow-ups. The [summary](summary.csv) uses each model's own complete questions. For a comparison across all eight models, use [matched first answers](latest_matched_pilot.csv). This comparison includes 233 v2.1 items and 31 v3 groups with all three answers for every model, after setting aside the proxy. Lower mean absolute error indicates closer agreement with the recorded human responses. Errors are in percentage points.

The [earlier three-model comparison](preliminary.md) uses a larger set of matched questions. Its estimates apply only to that subset of models.

## Prompt design

The comparison uses the same model, question, market or subgroup, survey wave and seed across three conditions. The [pilot table](pilot.csv) contains the prompts and human benchmarks for review. Only the text of a single prompt goes to a model. The reference values stay out of inference requests.

| Condition | What the model sees |
|---|---|
| public_guess | The same opening for all questions, followed by the survey question, the requested percentage and the output format |
| imagine_dated | A cue to imagine the survey period, followed by a hypothetical question about people's answers |
| imagine_undated | Exactly the same question as imagine_dated with the opening date cue removed |

The shared opening is “If you asked {population} the following question, what would you predict for this group?” Numeric tasks ask what percentage the average respondent would give. Choice tasks ask what share would choose a specified response or set of responses. The original inflation items allow signed rates. Where a survey uses a count out of ten, the prompt specifies conversion to a percentage.

## Design

* The full catalogue covers 2,689 v2.1 and 2,164 v3 observations. The pilot selects one observation per v2.1 item ID and v3 question group by lowest SHA-256 of the original memory prompt, independently of answers. This matches the earlier diagnostic selection rule. Every model uses seed 1000 for each question and condition.
* The pilot has 275 v2.1 items and 36 v3 groups. Each model produces 933 records from 930 distinct first prompts. Two UK birth questions use the same stem with different historical response bands. Both human values remain available. Their three shared predictions are marked as replays and should be clustered together in an uncertainty analysis.
* The dated cue uses the recorded fieldwork start month. For the Gallup climate willingness survey, the source provides only 2021–2022. A date that defines the event, such as an election year, stays in both questions. The undated prediction is compared to historical survey responses and cannot establish present-day beliefs.
* One v3 legal-status proxy is separated from the 310 main question IDs. Some human values are medians, trimmed means or band midpoints. Preserve the human_stat field when interpreting comparisons. A shared prompt structure does not remove differences in survey populations or answer formats.
* The two imagine conditions isolate the date cue. The comparison with public_guess also changes framing and sometimes the specificity of the respondent group. Never pool earlier public_guess wording with this pilot.

## Recovery and analysis

One educated estimate is requested after a missing or unusable percentage under the existing guess-1 policy. Any valid percentage, including zero, ends the exchange. No first prompt adds an abstention instruction. If there was no visible answer, the worker records a fresh estimate with the additional instruction. Blocked or ambiguous replies that need review are kept separate.

The detached workers write to `/workspace/misperception/runs/perspective-1` on their respective Pods. Each model publishes a checksum manifest, settings and compressed output. The worker checkpoint stays local. In these three-condition outputs, `retry_used` means the final value came from a successful follow-up. The unified pilot additionally includes the later token-limit recoveries. Completed local copies belong under `verified/<model>/`.

Run `python scripts/build_perspective.py` to regenerate the prompt files and `python scripts/score_perspective.py` to validate and score local results. The scorer reports absolute error against human responses in percentage points and the absolute shift between dated and undated predictions. It uses the intersection of all three usable responses within each model, version, track and stage. First and final samples can have different coverage. Keep the two stages separate.

For a full offline prompt check, use `python run.py --track v2.1-numeric --perspective --models gpt-oss-20b --n 1 --dry-run`. The other tracks are `v2.1-categorical`, `v3-numeric` and `v3-categorical`. The `--perspective` flag selects this shared protocol. The original four-condition pilot remains reproducible without it.

To verify the eight archived runs and rebuild the tables from the repository root, use Python with NumPy installed.

```sh
python3 scripts/score_perspective.py
python3 scripts/preliminary_perspective.py
```

The second script computes 95% intervals for the difference in absolute error (undated minus dated) using 10,000 paired resamples of distinct undated prompt texts. Positive values favor the dated cue. The intervals describe variation across sampled questions for these models and observations. Each condition uses one generation.
