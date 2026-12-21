# What would people guess?

This run covers the 36 v3 additions. The [cumulative release](../cumulative/README.md) incorporates the prompts from this rerun alongside the original v2.1 prompts. This run uses the hypothetical wording of the original v2.1 public-guess condition. The earlier [four-prompt results](../baseline/README.md) and the [one-observation pilot](../perspective/README.md) remain separate. Only `public_guess` changes. The other original prompts, survey data and scoring targets are unchanged.

## Results

Across eight models, 77,960 distinct generations produced 86,560 records. Of those records, 84,944 contained a usable percentage under the new wording and 77,143 had usable numbers under both wordings. The table shows mean absolute error in percentage points against the human survey responses. Lower values indicate closer estimates.

| Model | Main questions scored | Original v3 | v2.1 wording | Questions with lower error |
|---|---:|---:|---:|---:|
| DeepSeek V4.1 Flash | 35 | 14.59 | 12.93 | 16 |
| GLM-5.3 Flash | 35 | 12.68 | 12.80 | 17 |
| GPT-OSS-120B | 35 | 17.72 | 15.38 | 20 |
| GPT-OSS-20B | 35 | 16.51 | 16.24 | 15 |
| Liquid LFM2.5-24B-A2B | 35 | 30.06 | 36.52 | 13 |
| Nemotron 3.5 Bolt E4B | 31 | 46.23 | 31.35 | 24 |
| Qwen4-35B-A3B | 35 | 20.57 | 17.79 | 22 |
| SEA-LION v5 9B | 35 | 15.29 | 16.76 | 19 |

Nemotron had no usable first responses under the original wording for four questions about curfews, handshakes, household expenses and household tasks. Its comparison therefore includes nine of the 13 questions about other people's beliefs. The rerun covered all 36 groups for every model.

The three OpenRouter models each had higher average error on the 13 questions about other people's beliefs under the new wording. Their average error fell on the 18 knowledge questions, where they predicted the share of respondents choosing the correct answer. See the [breakdown by question type](paired_references.csv).

## What changed

* Numerical questions ask what the average person in the surveyed population would guess. For counts out of ten the model is asked to convert to a percentage.
* Choice questions ask what percentage of respondents would choose the specified answer. Multiple-selection items ask for the share who would select the named action.
* No opening fieldwork date or survey name is supplied. The earlier immigration question described the survey's response bands, while this version asks for a direct estimate. The recorded comparison value is still the estimated mean of response-band midpoints. Report the wording comparison as a change in framing, since it also changes details such as these instructions.

See [one example per question group](examples.csv) and [all 2,164 prompt records](prompts.jsonl.gz). The original question IDs, measured populations, survey waves and targets are preserved. The 36 groups comprise 35 main questions and one immigration-status proxy.

## Counting and scoring

Each model gets five seeds (1000 through 1004) per observation. The 2,164 observations map to 1,949 distinct prompt texts. For example, two waves in the same country can become identical after removing the year. For a repeated prompt at a given seed, the output is reused and marked with `replayed_from_cache`. This yields 9,745 distinct calls and 10,820 records per model.

The primary comparison uses the share choosing the keyed answer for choice questions and the recorded human estimate for numerical questions. Within each observation, keep only seeds with a parsed answer under both wordings. Take each wording's median over those seeds, then the absolute error in percentage points. Average components and waves within country, countries within question and finally questions equally. Positive improvement means the hypothetical wording was closer to the human value. Errors measure agreement with the historical survey. They do not measure current opinion.

## Reading the results

* [By model](paired_models.csv) reports the mean absolute error for each wording and how many main questions moved closer to the survey response, moved farther away or tied within 0.000000001 percentage points. The last three counts give each question one vote regardless of country coverage. The `parsed_all` and `paired_all` columns count usable new answers and usable pairs across all 36 groups, including the proxy.
* [By reference type](paired_references.csv) separates the 18 knowledge questions, four numerical questions with official statistics and 13 questions about other people's beliefs. Each score compares predictions with the human survey responses. The reference type describes the underlying study question.
* [By question](paired_questions.csv) shows how many seeds and markets contribute to each score. [By observation](paired_observations.csv) shows the survey target and both medians. A blank median means the two wordings had no usable seed in common.

These are paired comparisons within each model. The sets of usable observations can differ across models. Only the first response is scored here. The separate educated-guess follow-ups are excluded.

## Reproduction

From the repository root, rebuild prompts and inspect the callable grid offline.

```sh
python3 scripts/v3_public_guess.py prompts
python3 scripts/v3_public_guess.py hosted
python3 scripts/v3_public_guess.py primary
python3 scripts/v3_public_guess.py gpt
python3 scripts/v3_public_guess.py nemotron
python3 scripts/v3_public_guess.py qwen4
```

Paid runs require the separate `--start` flag. The GPU workers use the original model manifest and inference engine. Checkpoint files are kept outside the published datasets. Run `python3 scripts/compare_v3_public_guess.py` on completed, checksum-verified partitions in `verified/<partition>/` to produce matched tables by observation, question and model. The script verifies the input keys, prompts, original model settings, seeds and survey targets against the historical archives.
