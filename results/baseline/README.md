# Original four-prompt benchmark

For a single table with all prompt types on the selected survey observations, use [combined results by question](../perspective/combined_questions.csv).

The [observation audit](by_observation.csv) lists all 38,824 model–observation pairs. Every prompt was attempted five times. Columns ending in `_parsed` count how many of those five original responses yielded a value, including valid zero answers. The [six-prompt audit](../perspective/six_prompt_coverage.csv) covers the smaller selection with the additional prompts.

Use [coverage.csv](coverage.csv) to find the result file for each model, version, track and prompt. Each observation has five samples per prompt. The [three-format public-belief pilot](../perspective/README.md) uses one selected observation per question and one sample. Its standardized public-guess wording differs from the earlier prompts. Keep the experiments separate when scoring.

| Prompt | What the model is asked to do |
|---|---|
| `plain` | Answer the underlying question directly. |
| `official` | Answer the same question with the reference source named. |
| `public_guess` | Predict how the surveyed population would respond. |
| `memory_check` | Recall the reported response from a named survey. |

For example, the Argentina immigration item asks for the immigrant share directly, then cites the World Bank in the source-cued condition. The other two prompts ask for the average person's guess and the average guess reported by Ipsos in 2024. The exact text for each observation is stored in `prompt_text`.

| Dataset | Observations | Records per model | Records for eight models |
|---|---:|---:|---:|
| [v2.1](../cumulative/v2.1/pairs.jsonl.gz) | 2,689 | 53,780 | 430,240 |
| [v3 additions](../v3/pairs.jsonl.gz) | 2,164 | 43,280 | 346,240 |
| Combined | 4,853 | 97,060 | 776,480 |

Records count all scheduled cells, including cached answers, unparsed replies and v3 sensitivity observations. The `parsed` column counts non-null parsed values across all records. The `included` column counts rows eligible under the dataset's inclusion rule. Apply both filters before computing accuracy. Keep the v3 immigration-status proxy separate from the main analysis.

## Locating the files

* `primary` contains SEA-LION and Liquid. `nemotron` and `qwen4` each contain one model. `hosted` contains GPT-OSS-120B, DeepSeek V4.1 Flash and GLM-5.3 Flash.
* GPT-OSS-20B uses the existing [v2.1 MLX archive](../cumulative/v2.1/results.jsonl.gz) and the [v3 GGUF run](v3/gpt/). For v2.1, select `model_id == "gpt-oss-20b"` and `analysis_included == true`. The archive also preserves two historical Qwen models and superseded v0 responses. Those records are outside the eight-model comparison.
* Join each version's observations on `track`, `wave`, `item_id` and `unit_id`. Add `model_id`, `prompt_type` and `sample_idx` for a unique result. Matches on prompt text alone can merge distinct observations.

## Separate follow-ups

[Retries](retries/) contains finalized diagnostic runs only. Each directory contains the recorded attempts as compressed JSON Lines, a summary, configuration or archive metadata, and checksums. Join attempts to the original generation by model and `cache_key` within the corresponding version. A cached answer can serve multiple observations. Keep repeated attempts in file order.

* `quality-1` tests a longer generation or a stricter output format for eligible failures.
* `guess-1` asks for an educated estimate when an eligible answer lacks a usable number. Its `archive-mlx-to-gguf` folder is a separate cross-runtime check for GPT-OSS-20B. Liquid's v2.1 follow-ups are included. Its additional v3 guess follow-ups were still running when this snapshot was taken. Its original results and three-format pilot are complete.

From the repository root, run `python3 scripts/verify_baseline.py` to verify file digests, check every observation and sample for duplicate or missing results, and regenerate the coverage table. This needs no model access.
