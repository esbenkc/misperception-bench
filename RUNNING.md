# Running cumulative v3

Use Python 3.10 or newer from the repository root. The [survey inputs](results/cumulative/v3/pairs.jsonl.gz) are already built. The checks and previews below use the standard library and make no model calls.

## Preview the prompts

```sh
python3 -m unittest tests.test_cumulative_v3 tests.test_unified_pilot
python3 run.py --track v3-cumulative-numeric --models gpt-oss-20b --n 1 --dry-run
python3 run.py --track v3-cumulative-categorical --models gpt-oss-20b --n 1 --dry-run
```

The previews write to `results/rendered_prompts_v3_cumulative_numeric.jsonl` and `results/rendered_prompts_v3_cumulative_categorical.jsonl`. A preview contains one record per observation and prompt type. Repeating a preview with different filters overwrites the corresponding preview file.

| Scope | Numeric track | Categorical track | Observations |
|---|---|---|---:|
| Full cumulative v3 | `v3-cumulative-numeric` | `v3-cumulative-categorical` | 2,340 + 2,513 |
| Only the 36 additions, original wording | `v3-numeric` | `v3-categorical` | 1,102 + 1,062 |
| Corrected v2.1 | `v2.1-numeric` | `v2.1-categorical` | 1,238 + 1,451 |

Specify a track explicitly. Omitting it selects the historical v1 numeric track. The older `--prompt-variant v3` flag selects a paraphrase of a v1 prompt.

## Choose a condition

The default four conditions are `plain`, `official`, `public_guess` and `memory_check`. The cumulative tracks use the archived v2.1 wording and the matched public-guess rerun for the additions. Use `--questions` to filter by question group. A group can include multiple observations.

```sh
python3 run.py --track v3-cumulative-numeric --models gpt-oss-20b --n 1 --questions immigrant_share --prompts public_guess --dry-run
python3 run.py --track v3-cumulative-numeric --models gpt-oss-20b --n 1 --questions immigrant_share --perspective --dry-run
```

The second command renders the three perspective conditions. In that mode the runner calls the group prediction `public_guess`. The [unified CSV](results/README.md) calls it `group_prediction` to distinguish it from the original condition. These commands cover all matching populations. The pilot used one selected observation per group.

## Run inference

Removing `--dry-run` starts inference. Review the selected models and counts first. Local MLX runs can download weights, and hosted providers can incur charges. Set `--models-file` and `--models` explicitly when changing providers. See the [local setup](docs/legacy-running.md#setup-once) and [RunPod configuration](RUNPOD.md) before using those environments.

Use a fresh `--results` path for each v3 run. The runner replays cached answers and expands repeated prompts back to their survey observations. Preserve the prompt text, model settings and sample index when comparing results. Filter out sensitivity records for the main analysis.

## Reproduction

- [Cumulative releases](results/cumulative/README.md) explains how to rebuild v3 without inference.
- [Historical inference notes](docs/legacy-running.md) cover v0 through v2.1, including distributions and scoring.
- [The additions guide](data/v3/READINESS.md) describes the 36-group experiment and its scoring.
