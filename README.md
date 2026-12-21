# misperception-bench

**Lost in Average** studies whether language models reproduce common errors about society and how accurately they predict what other people believe.

| I want to… | Start here | Coverage |
|---|---|---|
| Analyze the pilot | [Pilot CSV](results/v4/pilot.csv) · [Column guide](results/v4/README.md) | 311 question groups × 8 models, 7 prompt conditions |
| Work with the full benchmark | [Cumulative v4 inputs](results/v4/dataset/pairs.jsonl.gz) · [Manifest](results/v4/dataset/manifest.json) | 4,853 observations from 35 survey series or releases |
| Inspect records held out of inference | [Supplement](results/v4/dataset/supplement.jsonl.gz) · [Inclusion rules](results/v4/dataset/README.md) | 6,361 records with reasons for exclusion |
| Find responses across all populations | [Corrected four-prompt results](results/v4/raw_runs/baseline/README.md) · [Historical comparison](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3-public-guess-v21) | Multiple samples across the two source releases |

**v4 is the full benchmark.** It combines 275 question groups from v2.1 with 36 from v3. Of the 4,853 observations, 4,826 enter the main analysis and 27 use an immigration-status proxy for sensitivity analysis. The pilot selects one observation per group. Multiple groups can share a survey question.

Earlier experiments, the original v3 additions, the public-guess rerun and preliminary reports are preserved on the [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive/results/). The active [results folder](results/v4/) contains cumulative v4, the unified pilot and its supporting runs.

## Research questions

These are hypotheses for analysis. The [survey sources](data/README.md) and [results guide](results/v4/README.md) describe what each comparison can measure.

1. **Homogenization.** Do models predict less variation across countries than surveys show, especially for lower-resource countries? This comparison requires repeated observations across countries.
2. **Inheritance.** Are model estimates closer to the reference than human estimates are? Do they reproduce or amplify the public's errors? For percentage estimates, the study also tests compression toward 50% on the log-odds scale.
3. **Knowing versus saying.** Do models separate their direct and source-cued answers from predictions of public beliefs? Does that separation differ between frontier and smaller models?

## Working with the repository

Run the offline checks from the repository root with Python 3.10 or newer.

```sh
python3 -m unittest discover
```

- [Run cumulative v4](RUNNING.md) for prompt previews, track names and inference options.
- [Survey sources](data/README.md) links to the original tables and explains how to reproduce v4. [Cumulative releases](results/v4/dataset/README.md) explains the observation identifiers and scoring rules.
- [Pilot and result archives](results/v4/README.md) explains how to interpret prompts, responses, follow-ups and missing values.
- [RunPod pilot](RUNPOD.md) covers the cloud setup used for the pilot.

## License

[MIT](LICENSE)
