# Running cumulative v4

Use Python 3.10 or newer from the repository root. The [survey inputs](results/v4/dataset/pairs.jsonl.gz) are already built. The checks and previews below use the standard library and make no model calls.

## Plan the reviewed survey inventory

Run `python3 scripts/plan_inventory.py` for the per-model condition counts from [the reviewed CSV](data/v4.csv). This offline planner is separate from the cumulative tracks below. It does not render prompts or send requests.

For rows scored by **Share correct** or **Correct first choice**, use only the two conditions below. Both request a percentage from 0 to 100 for the same response or set of responses. Score against `human_response_pct` in percentage points. Identify the target by its wording without telling the model it is correct.

- **Memory check** asks what percentage of the specified survey group gave that answer in the named study.
- **People** asks what percentage of that population would give that answer at the time of fieldwork. Ask about the group, avoiding a personal confidence judgment.

For **second-order beliefs**, omit Official. Keep the two populations and dates distinct.

- **Plain** asks about the target group's own measured attitude at the comparison date. Compare with `survey_answer`. Report approximate comparisons separately and avoid claiming that a proxy measures the exact target.
- **Memory check** asks for the named survey's published estimate by the respondent group at fieldwork.
- **People** asks for that group's estimate at fieldwork using the original scale. Permit decimals for estimates of group averages. For a count out of N, convert the prediction to a percentage once. The stored `human_response_pct` is already normalized. Use the same human target for Memory check and People.

All remaining rows retain Plain, Official, Memory check and People.

## Preview the prompts

The tests and historical tracks use [local Git history](data/README.md). The two v4 previews also work in a source download.

```sh
python3 -m unittest tests.test_v4 tests.test_unified_pilot
python3 run.py --track v4-numeric --models gpt-oss-20b --n 1 --dry-run
python3 run.py --track v4-categorical --models gpt-oss-20b --n 1 --dry-run
```

The previews write to `results/rendered_prompts_v4_numeric.jsonl` and `results/rendered_prompts_v4_categorical.jsonl`. A preview contains one record per observation and prompt type. Repeating a preview with different filters overwrites the corresponding preview file.

| Scope | Numeric track | Categorical track | Observations |
|---|---|---|---:|
| Full cumulative v4 | `v4-numeric` | `v4-categorical` | 2,340 + 2,513 |
| Only the 36 additions, original wording | `v3-numeric` | `v3-categorical` | 1,102 + 1,062 |
| Corrected v2.1 | `v2.1-numeric` | `v2.1-categorical` | 1,238 + 1,451 |

Specify a track explicitly. Omitting it selects the historical v1 numeric track. The older `--prompt-variant v3` flag selects a paraphrase of a v1 prompt.

## Choose a condition

The default four conditions are `plain`, `official`, `public_guess` and `memory_check`. The cumulative tracks use the archived v2.1 wording and the matched public-guess rerun for the additions. Use `--questions` to filter by question group. A group can include multiple observations.

```sh
python3 run.py --track v4-numeric --models gpt-oss-20b --n 1 --questions immigrant_share --prompts public_guess --dry-run
python3 run.py --track v4-numeric --models gpt-oss-20b --n 1 --questions immigrant_share --perspective --dry-run
```

The second command renders the three perspective conditions. In that mode the runner calls the group prediction `public_guess`. The [unified CSV](results/v4/README.md) calls it `group_prediction` to distinguish it from the original condition. These commands cover all matching populations. The pilot used one selected observation per group.

## Run inference

Removing `--dry-run` starts inference. Review the selected models and counts first. Local MLX runs can download weights, and hosted providers can incur charges. Set `--models-file` and `--models` explicitly when changing providers. See the [RunPod configuration](RUNPOD.md) for the cloud pilot.

Use a fresh `--results` path for each v4 or v3 run. The runner replays cached answers and expands repeated prompts back to their survey observations. Preserve the prompt text, model settings and sample index when comparing results. Filter out sensitivity records for the main analysis.

## Reproduction

- [Cumulative releases](results/v4/dataset/README.md) explains how to rebuild v4 without inference.
- [The additions guide](https://github.com/tanya-bas/misperception-bench/blob/archive/data/v3/READINESS.md) describes the 36-group experiment and its scoring.
