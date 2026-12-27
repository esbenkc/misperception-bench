# V4.1 survey pilot

[Inventory](../../data/v4.1.html) · [CSV](../../data/v4.1.csv) · [Model prompts](prompts.csv) · [Incremental requests](tasks.json)

V4.1 contains 4,014 records across 267 question IDs and 27 studies. The V4 inputs, published prompts, original runs and follow-ups are unchanged. Run `python3 scripts/build_v41.py` from the repository root with Python and Node installed. The build uses the same serializer as the HTML download.

## Approved rerun

Use [approved/results.csv](approved/results.csv) for the 339 record and prompt combinations in [approved/tasks.json](approved/tasks.json). Each row replaces the earlier result for the same model, record, prompt and repeat, including missing answers. The new Predict rows have no predecessor. Keep all other results. To join a task to its record, use the first entry in `records` before any colon. A suffix identifies a band in a single joint prediction.

| Study | Question IDs | Records | Conditions | Tasks per repeat |
|---|---:|---:|---|---:|
| More in Common | 27 | 51 | Plain, Memory, People | 153 |
| Ipsos Ageing | 2 | 64 | Plain, Official | 128 |
| KCL | 2 | 2 | People, Predict | 4 |
| Eurobarometer 519 | 1 | 27 | People, Predict | 54 |

The date cue uses 2022 for History Wars and 2023 for Promising Revelations. The latter is a prompt convention because the fieldwork included January 2024. Plain specifies the US population. Ipsos factual conditions include ages 65 and 75 at the respective thresholds. OECD and ESRI retain their previous results.

The batch covers eight models with five repeats each except Liquid, which has one. See [summary.json](approved/summary.json) for coverage. `attempt` identifies the answer used. A format recovery is indicated by `recovered`. Strictly valid answers take precedence. If both attempts fail strict validation, the scorer checks the first and then the follow-up for an unambiguous answer. Missing scores remain blank. For band People, `value` is the selected letter. Predict stores one array of shares in option order. Use `metric` to distinguish option distances from percentage-point errors.

Build with `python3 scripts/approved_v41.py`. Run each model with `python3 scripts/run_v41.py MODEL --folder results/v4.1/approved`. Score the verified local checkpoints with `python3 scripts/score_approved_v41.py`. The offline review uses the published CSV directly and replaces edited conditions only after verifying completeness. Run `python3 scripts/review_v41.py` to rebuild it.

## Original published results

Use `prompts.csv`, `results.csv` and `summary.json` for the first attempts. The [follow-up results](followup/results.csv) and [recovery summary](followup/summary.json) use the V4 layout. Join on model, record, prompt and repeat. Replace an invalid first response with its follow-up for the final analysis. Count a still-invalid answer as missing. The first answer is included even when it failed parsing. Blank first_finish means the new worker did not capture a finish reason.

Summary groups use the median absolute error and number of usable records for each question type, model and prompt. Group 1 uses repeat 1. Group 5 uses the median prediction across valid repeats for models scheduled for five samples. For UK Predict, the nine absolute errors are averaged within each repeat and then across valid repeats. These summaries weight records equally, so countries with the same question are separate records.

## Matching records and results

Use `record` in prompts.csv and the results file. Existing records retain their V4 IDs with gaps for the eleven exclusions. IDs 3087–4025 cover the climate additions. The order of prompts.csv matches the inventory CSV. Multiple countries, survey groups, options and waves can share a question ID.

A task in tasks.json contains the actual initial prompt, condition and ordered list of records. For an allocation, a single response maps to four or five categories. Its array appears verbatim on every corresponding result. Use normalized_pct for the individual category. Do not count these as independent calls. Ground truth figures and human means may total 99 or 101 due to published rounding. They retain their published values.

Two editorial changes remove `[READ LIST]` in seven Annenberg items (21 prompts) and redundant write-in instructions in five KCL questions (73 prompts). The London item retains the 0–100 model response range and all zero answers despite the printed 1–100 survey cue. All answer choices remain intact. These use existing results without rerunning. For exact text sent on all rows with origin `v4`, use [the original prompts](../v4/rerun/prompts.csv) by record and condition.

The scorer verifies prompt text allowing only those exceptions, scale and targets before reusing a V4 result, using the follow-up where applicable. It writes local intermediate files results.csv.gz and results.json after all batches arrive. Run `python3 scripts/export_v41.py` to split them into the published files and verify the round trip. Each record, model, condition and repeat has one result. The origin field distinguishes unchanged V4 results from the new run. A nonempty followup contains the exact second instruction. Invalid responses retain the raw text and have no numerical score. One number is required, with signed changes allowed for Japan. Allocations require a numeric array with values in [0, 100] totaling 100. No renormalization is applied.

## Study-period references

Where a study supplies its own comparison figure or scoring key, `fieldwork_match=study_reported` accepts it as the study-period benchmark. This applies to the eight YouGov chart references, explicit Ipsos comparisons, ESRI figures in Table A and Appendix II, KCL report comparisons and other identified study keys. The underlying measurement date may differ from fieldwork. The source notes retain definition caveats and distinguish publication-year labels from measured dates. This convention does not create recent statistics, replace independent proxies, or assign factual answers to attitude questions.

## New questions

| Survey | IDs | Records | Scope |
|---|---:|---:|---|
| Meta/Yale | 2 | 214 | 2023 only, adult Facebook users |
| UNICEF | 1 | 55 | 2022–23 participants who had heard of climate change |
| Dechezleprêtre et al. | 9 | 180 | Control group only, excluding five full rankings |
| EIB | 14 | 490 | Nine individual questions and five scored options from Q10 |
| Total | 26 | 939 | Memory, People and Predict |

The original [paired data](../v4/dataset/pairs.jsonl.gz) contain response distributions, scoring keys and survey sources. For multi-select items the target is the percentage selecting the option, including distractors. For the two Dechezleprêtre options scored by non-selection the selection share equals 100 minus the published share correct. The [EIB questionnaire transcription](https://github.com/tanya-bas/misperception-bench/blob/archive/data/v3/eib_climate_2023_knowledge/items.yaml) supplies all ten choices and the none option. For other new items the target is the share giving a keyed response. A study scoring key describes that study's scoring convention.

## Corrections

- Removed [eleven derived KCL records](../../data/exclusions/kcl_derived_v41.csv). UK ethnicity and immigration reasons use joint allocations for 64 directly elicited estimates in 14 groups, with four conditions per group.
- KCL homicide Group A receives the five census shares in Memory and People. Group B and the direct factual prompts remain unchanged.
- Eurobarometer 519 includes the legal-residence and non-EU birth definition in People and Memory. Its factual prompts still ask about the available birthplace proxy. The published band midpoint comparison remains approximate.
- The [More in Common report](https://www.faithperceptiongap.us/s/MoreinCommon-Promising-Revelations.pdf#page=25) prints a bracketed placeholder. The prompt paraphrases party membership without assigning a party. The inventory preserves the published statement.
- [Geiger et al.](https://pure.plymouth.ac.uk/ws/portalfiles/portal/55123387/Geiger_et_al_2025_-_pluralistic_ignorance.pdf#page=9) now includes the underlying question and all five alternatives in each prompt. Predictions remain per option with 2020 comparison and 2022 perception dates.
- The Bank of Japan prompts request one signed percentage. The other Japanese inflation survey is unchanged.
- For all 55 US renewable electricity records, Plain, Memory and People explicitly ask about support for the requirement. The original survey question remains unchanged. The 66% comparison covers registered voters in December 2020, while the question refers to Americans generally.
- Minor spelling and grammar differences remain as recorded. They do not trigger reruns.
- ESRI record 625 specifies residents of Ireland born outside Ireland in all four model prompts. The survey wording and published benchmarks remain unchanged.

## UK inflation prediction

For record 433 only, Predict asks for nine shares in one array. The [survey percentages](bands/targets.csv) come from the [archived Bank of England transcription](https://github.com/tanya-bas/misperception-bench/blob/archive/data/v2/inflation_perceived_2025/transcription/boe_ias_q1a_2025-11.csv). The results use predict_A through predict_I for the nine components of the same predict prompt. Average their absolute errors within a repeat to give this question one score. Keep invalid arrays unscored. People and Memory still use the 4.69% human median. Plain and Official still use 3.2% CPI.

## Running and scoring

The additional run uses 3,285 requests per repeat across four batches, 3,115 in tasks.json, 165 in [electricity/tasks.json](electricity/tasks.json), one in [bands/tasks.json](bands/tasks.json) and four in [ireland/tasks.json](ireland/tasks.json). There are five repeats per model except Liquid, which has one. This gives 118,260 initial requests and 125,748 newly scored component slots. With 334,872 reused slots the total is 460,620. Each failed parse triggers one educated-guess follow-up. Transport failures retry separately.

Run `python3 scripts/run_v41.py MODEL` with a configured OpenRouter key for a hosted model. Repeat with `--folder results/v4.1/electricity` for the second batch and `--folder results/v4.1/bands` for the third and `--folder results/v4.1/ireland` for the fourth. GLM requires reasoning on the available endpoint, so GLM and GPT-OSS-120B use low effort. DeepSeek has reasoning disabled. The five local models use [the pinned files](../../models_gguf.json) and the existing llama.cpp installation. Place tasks.json, models_gguf.json, run_v41.py and pod_v41.py in a dedicated worker directory and run `python3 pod_v41.py MODEL ...` there. Use separate worker directories for the four batches. Copy each model's JSONL and SHA256 files next to the corresponding tasks.json. The SHA256 binds the run to the task file. Exact serving settings for the coauthor's previous run were not included in the merged results, so identical decoding across releases cannot be assumed.

Run `python3 scripts/score_v41.py --partial` for an interim report or `python3 scripts/score_v41.py` to require complete coverage. Use `python3 -m unittest tests.test_v41` to check the prompt changes.

## Offline review

Run `python3 scripts/review_v41.py` after export or from the published files to build `results/v4.1/review.html`. Use `--partial` for the latest interim scores or `--output PATH` to save elsewhere. The review groups 4,014 records under 267 questions. Choose a variant to see the individual prompt and model results. Approval decisions stay in local browser storage and can be exported. The CSV button exports the survey inventory. Use the published CSVs above for model results.

## Rescoring saved responses

The [recovery CSV](recovery/results.csv) contains only newly usable entries. The original first-attempt and follow-up files and their summaries keep their strict scores. Use the [recovery summary](recovery/summary.json) for coverage after parsing. Run `python3 scripts/recover_v41.py --combined PATH.csv` with a new destination to reproduce the recovery files and export one full CSV. The final HTML review uses these updated scores. Partial reviews use strict scores.

For each previously missing entry, try the first answer unless the worker marked it truncated, then try the follow-up. The attempt column identifies which answer supplied the score. Never replace a valid score or choose an answer based on the benchmark target. Match by model, record, prompt and repeat.

The parser accepts numeric formatting, explicit single estimates, and complete arrays or fully labeled mappings. Counts out of ten are multiplied by ten. Inflation can be negative or above 100%. Response shares must be in range. Joint answers must have all components and sum to 100. An invalid allocation leaves multiple unscored entries. No additional inference was performed.

## Percentage-band design

The [approved batch](approved/tasks.json) replaces People and adds Predict for both KCL birth questions and all 27 Eurobarometer 519 countries. The main prompts and results retain the text and responses from the previous run. The batch uses stable record IDs and stores [human targets](approved/band_targets.json) separately.

People selects one letter from the substantive options. KCL uses the number of options between the response and the human median, with zero for an exact match. This avoids inventing numerical values for the open ends. Eurobarometer uses absolute percentage-point error between the selected midpoint and the human mean of band midpoints, including the inventory convention of 75 for the top band. Keep the two metrics separate.

Predict returns one distribution per row including “Don't know”. Score each valid repeat by mean absolute percentage-point error across all options. Preserve published rounding in the human shares. The [KCL chart on page 14](https://www.kcl.ac.uk/policy-institute/assets/undocumented-claims.pdf#page=14) gives the split samples. Eurobarometer shares come from the inventory's QB3 data.

These 58 tasks are included in the approved batch. Each Predict array counts as one request.
