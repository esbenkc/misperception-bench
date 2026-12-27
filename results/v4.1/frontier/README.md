# Frontier models on V4 and V4.1 (partial)

Three frontier models via OpenRouter: `anthropic/claude-opus-5.5` (`opus-5.5`), `openai/gpt-6.3-astra` (`astra-6.3`) and `google/gemini-4-argon` (`argon-4`). None of them can switch reasoning off, so all three run with `reasoning: {effort: minimal}`. The eight earlier models ran with reasoning off or low. Mean reasoning tokens per call in the 200-call pilot: Opus 125, Astra 21, Gemini 0.

**Status: partial.** The run stopped at 08:10-08:18 PST on 2026-12-27, when the OpenRouter account ran out of credits (HTTP 402). Exact counts per model, repeat and batch are in [summary.json](summary.json).

| Folder | What | Coverage per model |
|---|---|---|
| `v4-prompts/<model>.jsonl` | V4 prompts (10,013 jobs per repeat). `custom_id` = `model:record:prompt:repeat`, with `answer`, `score` and OpenRouter `usage` (cost from `usage.cost`). | repeat 0: about 2,060-2,090 of 10,013; a few repeat 1-4 rows |
| `v4-prompts/pilot/` | 200-call price pilot | 200 |
| `v41-prompts/<batch>/` | V4.1 delta in the `run_v41.py` layout (`tasks.json` + one JSONL per model, repeat 1), adding `finish_reason` and `reasoning_tokens`. `max_tokens` is 1,024, since the 128 cap in `run_v41.py` would cut Opus off. No answer ended on `length`. | bands 1/1, ireland 4/4, electricity 165/165, main about 470-530 of 3,115 |
| `scripts/` | `run_frontier.py` + `run_all.sh` (V4 prompts), `run_v41_frontier.py` (wraps `infer()` and `parse()` from `scripts/run_v41.py`), `skip-reps1-4.json`, `hold-records.json` | |

**How the analysis uses it.** A V4 answer is used only where the V4.1 prompt is unchanged (`skip-reps1-4.json` lists the record:prompt pairs whose V4.1 prompt changed or was removed). The 95 records in `hold-records.json` were flagged in `review.json` at 6b5e20b (Bands, Age threshold, Follow-up) and were not run on V4.1 prompts. The approved rerun (`results/v4.1/approved/`, 339 tasks) has not been run for the frontier models yet.

Cost so far (sum of `usage.cost`): pilot $1.06, V4 prompts $12.14, V4.1 delta $4.03.
