# Run the 36 new v3 questions

For all 311 question groups, use the [cumulative v3 runner](../../RUNNING.md). The two tracks here contain only the additions to v2.1. The runner covers 142 countries and markets. **35 questions contribute to the main analysis.** The question about immigration status has an indirect reference and gets a separate sensitivity score.

| Track | What the question measures | Questions | Observations |
|---|---|---:|---:|
| Numeric | Population statistics | 4 | 123 |
| Numeric | Beliefs about other people's attitudes | 13 | 979 |
| Categorical | Knowledge scored against an answer key | 18 | 1,035 |
| Categorical | Immigration status, indirect evidence | 1 | 27 |
| Total | | 36 | 2,164 |

## Check the data without calling a model

From the project root, run these commands with Python 3.10 or newer. The offline checks use the standard library.

```sh
python3 scripts/build_v3.py
python3 -m unittest tests.test_v3
python3 run.py --track v3-numeric --models gpt-oss-20b --n 5 --dry-run
python3 run.py --track v3-categorical --models gpt-oss-20b --n 5 --dry-run
```

The [original catalogue](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3) is on the archive branch. The build command above recreates it under the ignored `results/local/v3/` folder. Review `results/local/v3/questions.csv` for one example per question, including the model prompt, its reference, the public estimate prompt and the human response. The JSONL catalogue has all four prompts for each component of each example. For an external runner, send only `prompt_text` from `results/local/v3/prompts.jsonl.gz`. Join predictions back to `pairs.jsonl.gz` by the SHA-256 of each UTF-8 prompt. Keep the catalogue and pairs file out of model inputs because they include reference answers. The built-in runner renders directly from the CSVs and item dictionaries. The manifest records counts and file checksums.

## Run and score

The example uses GPT-OSS-20B with MLX on Apple silicon and requires `mlx-lm` and the local model weights. Running it may download weights. To use a configured OpenRouter model instead, replace `--models gpt-oss-20b` with `--models-file models_openrouter.yaml --models or-gpt-oss-120b` and set `OPENROUTER_API_KEY` in the environment. Hosted inference incurs charges. For GLM-5.3 Flash, the v3 adapter uses low reasoning and a 1,024-token limit when the config disables reasoning, since the endpoint rejected that setting in the pilot.

```sh
python3 run.py --track v3-numeric --models gpt-oss-20b --n 5 --results results/v3/runs/numeric.jsonl
python3 run.py --track v3-categorical --models gpt-oss-20b --n 5 --results results/v3/runs/categorical.jsonl
python3 metrics_v3.py --results results/v3/runs/numeric.jsonl results/v3/runs/categorical.jsonl --out results/v3/scores
```

For one question, add `--questions eib_q10` to the categorical command. This includes all five retained actions. Use `--items` for an individual component. Each run needs a fresh result path. To resume, use a new path with the same settings. The runner reuses cached samples and reconstructs the full output. Score only the reconstructed file for that track. Duplicate samples raise an error.

With five samples, all four prompt types and an empty cache, each model needs 22,040 numeric and 11,120 categorical generations before retries. Reusing identical prompts across markets yields 43,280 response records from 33,160 generations. Replayed records share a draw. They are not independent observations.

## Interpret the scores

* `plain` and `official` target the reference answer. The latter names a reference source. For measured beliefs, the reference is the share who gave a particular survey answer. For numerical facts, it is an official statistic.
* `public_guess` and `memory_check` target the mean human estimate for numeric items or the share who chose the keyed answer for categorical items. The latter prompt names the survey. A model can predict a mistaken public estimate accurately.
* `by_question.csv` reports accuracy in percent for letter answers and absolute error in percentage points for numerical answers. It also reports coverage. Invalid and truncated answers receive no score. Check coverage before comparing models.
* `summary.csv` averages valid samples for accuracy and takes the median prediction before computing numeric error. It averages components and waves within each market, then markets within each question, then questions equally within each reference type, role and prompt. EIB Q10 and the Geiger climate distribution each count once. The 36 groups contain 44 component IDs.
* Source order placed the key first on 19 of 23 categorical components. V3 orders options by a stable hash of the item ID and displayed label, independent of the key. This keeps the same order across models and markets. The response mapping preserves source codes.
* Accuracy and absolute error alone cannot establish amplification. Test that claim by comparing the signed model error to the signed human error against the same reference, within matching populations and years.

## Coverage and limitations

The extraction has 45 groups. The documented exclusions remove EIB Q9 and Q13, five actions within Q10 and one UNICEF wave. This leaves 43 groups. Removing regional observations preserves all 43. Seven OECD groups already appear in v2.1. Of the 2,261 retained country observations, the runner drops the 70 OECD records and 27 redundant band encodings of the Eurobarometer immigration share. It keeps the numeric encoding, whose human estimate uses band midpoints.

The legal-status item compares detections over time with population stocks. The EU-level report gives only indirect evidence for individual countries. Keep this item separate from factual conclusions. Some survey stems were adapted from source notes and codebooks. Check `wording_status`, `sample_note` and `definition_match` when interpreting results. Of 1,102 numeric observations, 796 have approximate matches, including 92 of 123 population comparisons. Geiger compares 2022 estimates with measured 2020 responses. Several surveys use volunteer or platform samples. These checks verify internal consistency and scoring against the supplied tables. Independent source verification remains outstanding.

## Reproduce the extraction audit in the full repository

See the [source table](readiness.csv), [question audit](question_references.csv) and [extraction notes](README.md). The audit includes excluded sources. The `benchmark_groups` and `benchmark_rows` columns count only the runnable additions. The ten unresolved joint OECD response maps are outside these tracks. Four DHS rows omit the share for “Other”. Their keyed shares are available and unknown values remain missing.

```sh
python3 data/v3/validate.py
python3 scripts/audit_v3.py > data/v3/readiness.csv
python3 scripts/v3_reference_groups.py > data/v3/question_references.csv
```
