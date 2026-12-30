# Frontier models on V5

Three models ran on all 22,194 V5 tasks (`results/v5/tasks.json`, sha256 in `tasks.sha256`), repeat 1: `opus-5.5` (`claude-opus-5.5`), `astra-6.3` (`gpt-6.3-astra`) and `carbon-4` (`gemini-4-carbon`). A fourth model, `argon-4` (`gemini-4-argon`), is partial: 18,198 of 18,198 non-Stance tasks and 420 of 3,996 Stance tasks (a random sample of 400, seed 1001, ids in `argon-4-stance-sample.json`, plus 20 from a cost test). Counts are in [summary.json](summary.json), written from the files.

| Key | Lines | Unique tasks | Duplicate lines | Valid | Memory | People | Plain | Predict | Stance | Cost in file |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| `opus-5.5` | 22,194 | 22,194 | 0 | 95.0% | 100.0% | 100.0% | 100.0% | 98.1% | 74.9% | $73.78 |
| `astra-6.3` | 22,614 | 22,194 | 420 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | $32.52 |
| `carbon-4` | 22,194 | 22,194 | 0 | 61.4% | 86.4% | 57.1% | 79.7% | 79.9% | 0.7% | $127.34 |
| `argon-4` | 18,618 | 18,618 | 0 | 99.6% of 18,198 non-Stance | 99.3% | 99.6% | 99.5% | 99.9% | 1.5% of 400 (sample) | $18.02 |

_Valid_ means the answer parses under `scripts/v5/worker.py` (`selected`), after the one guess follow-up. The parser and prompts are unchanged.

**Duplicates.** `astra-6.3.jsonl` has 420 duplicate lines: a second runner asked finished tasks again. 267 of them hold a different answer from the first line, so they are a second sample. Every count and analysis uses unique (task, repeat) pairs and the first line for a pair.

**No answer letter.** Most invalid answers are on Stance prompts, where the model must give its own position. `opus-5.5` gives no letter on 25.1% of them and `carbon-4` on 99.3%. In the analysis as a result (`analysis/v5/code/v5.json`, key `stance_refusal`). Not coded by hand. `argon-4` gives no answer letter on 394 of a random sample of 400 Stance tasks (98.5%, 95% Wilson interval 96.8 to 99.3); the 400 are not a full run.

**Format.** One JSON object per line with `task`, `repeat`, `answer`, `values`, `first`, `followup`, `cost`, `finish`, `usage`.

**Routes.** `opus-5.5`: Anthropic API, effort `low`. `astra-6.3`: OpenRouter (`minimal`) for the first part, then the OpenAI API (`low`); `usage.route` says which. `carbon-4`: Google API, `thinkingLevel: low`. Runners: `scripts/run.py`, `scripts/run_direct.py`.
