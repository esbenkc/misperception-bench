# Frontier models on V4 and V4.1

Four models: `opus-5.5`, `astra-6.3`, `argon-4` and `carbon-4`. All four runs are complete. Counts, cost, route and mean reasoning tokens per model and repeat are in [summary.json](summary.json), written from the run files by `scripts/assemble.py`. Status at 2026-12-29.

| Key | Model | V4 prompts, lines per repeat (0 to 4) | V4.1 prompts, rows / tasks per batch |
|---|---|---|---|
| `opus-5.5` | `claude-opus-5.5` | 0: 10,013, 1: 8,976, 2: 8,976, 3: 8,976, 4: 8,976 | main 3,061/3,115, electricity 165/165, bands 1/1, ireland 4/4, approved 339/339 |
| `astra-6.3` | `gpt-6.3-astra` | 0: 10,013, 1: 8,976, 2: 8,976, 3: 8,976, 4: 8,976 | main 3,061/3,115, electricity 165/165, bands 1/1, ireland 4/4, approved 339/339 |
| `argon-4` | `gemini-4-argon` | 0: 10,013, 1: 9,028, 2: 8,976, 3: 8,976, 4: 8,976 | main 3,061/3,115, electricity 165/165, bands 1/1, ireland 4/4, approved 339/339 |
| `carbon-4` | `gemini-4-carbon` | 0: 10,013, 1: 8,976, 2: 8,976, 3: 8,976, 4: 8,976 | main 3,061/3,115, electricity 165/165, bands 1/1, ireland 4/4, approved 339/339 |

Jobs per repeat on V4 prompts: 10,013 in repeat 0 and 8,976 in repeats 1 to 4. `scripts/skip-reps1-4.json` lists the pairs left out, because their V4.1 prompt differs.

Every model has every (record, prompt, repeat) pair. `argon-4` repeat 1 has 9,028 lines for 8,976 pairs (52 duplicate lines). The analysis counts unique pairs and uses the first line for a pair.

The `main` batch has 3,115 tasks. 54 of them touch held records and were not run, because the `approved` batch asks those again.

**Routes and reasoning.** None of the models can switch reasoning off. Three routes follow:
- OpenRouter, `reasoning: {effort: minimal}`: all of `argon-4`, part of `opus-5.5` and `astra-6.3`, in `<model>.jsonl` and in rows without `usage.route = direct`. `summary.json` gives the count per route and repeat.
- Direct provider API, effort `low` (the direct APIs have no `minimal`): the rest of `opus-5.5` and `astra-6.3`, marked `usage.route = direct`.
- `carbon-4` ran only on Google's API, with `thinkingLevel: low` (`minimal` is rejected), temperature 1.0.

**Carbon often answers in prose.** On the V4 prompts, 39,317 of 45,917 Carbon answers are a bare number. The rest are sentences. They do not parse under the strict rule and are left out. So Carbon's missing answers are not random.

**Layout.** `v4-prompts/`: one or more JSONL files per model and repeat. Each line has `custom_id` (`model:record:prompt:repeat`), `answer`, `score` and `usage`. `v41-prompts/<batch>/` uses the `run_v41.py` layout: `tasks.json` plus one JSONL per model, repeat 1, with `finish_reason` and `reasoning_tokens` added; `max_tokens` is 1,024.

`scripts/` holds the runners. `run_frontier*.py` and `pilot.py` read the V4 prompt folder from a local `predict2642/` directory that is not in this repo.

**How the analysis uses it.** A V4 answer is used only where the V4.1 prompt is unchanged. The `approved` batch (e93bf9d, 339 tasks) replaces earlier answers for the same record and prompt. Code: `analysis/v4.1/code/build.py`. Draft tables and figures: `analysis/v4.1/acl-draft/`. The V5 frontier runs are in `results/v5/frontier/`.

The spend log for the whole study, including the V5 runs, shows $567.70. Direct calls are priced from tokens at list price.
