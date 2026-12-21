# misperception-bench

**Lost in Average** studies whether language models reproduce common errors about society and how accurately they predict what other people believe.

| I want to… | Start here | Coverage |
|---|---|---|
| Analyze the pilot | [Pilot CSV](results/unified/pilot.csv) · [Column guide](results/README.md) | 311 question groups × 8 models, 7 prompt conditions |
| Work with the full benchmark | [Cumulative v3 inputs](results/cumulative/v3/pairs.jsonl.gz) · [Manifest](results/cumulative/v3/manifest.json) | 4,853 observations from 35 survey series or releases |
| Inspect records held out of inference | [Supplement](results/cumulative/v3/supplement.jsonl.gz) · [Inclusion rules](results/cumulative/README.md) | 6,361 records with reasons for exclusion |
| Find responses across all populations | [Original four-prompt results](results/baseline/README.md) · [Public-guess rerun](results/v3-public-guess-v21/README.md) | Multiple samples across the two source releases |

**Cumulative v3 already includes v2.1.** It combines the 275 earlier question groups with 36 additions. Of the 4,853 observations, 4,826 enter the main analysis and 27 use an immigration-status proxy for sensitivity analysis. The pilot selects one observation per group. Multiple groups can share a survey question.

## Research questions

These are hypotheses for analysis. The [survey sources](data/README.md) and [results guide](results/README.md) describe what each comparison can measure.

1. **Homogenization.** Do models predict less variation across countries than surveys show, especially for lower-resource countries? This comparison requires repeated observations across countries.
2. **Inheritance.** Are model estimates closer to the reference than human estimates are? Do they reproduce or amplify the public's errors? For percentage estimates, the study also tests compression toward 50% on the log-odds scale.
3. **Knowing versus saying.** Do models separate their direct and source-cued answers from predictions of public beliefs? Does that separation differ between frontier and smaller models?

## Working with the repository

Run the offline checks from the repository root with Python 3.10 or newer.

```sh
python3 -m unittest discover
```

- [Run cumulative v3](RUNNING.md) for prompt previews, track names and inference options.
- [Survey sources](data/README.md) documents the original tables. [Cumulative releases](results/cumulative/README.md) explains the observation identifiers and scoring rules.
- [Pilot and result archives](results/README.md) explains how to interpret prompts, responses, follow-ups and missing values.
- [Historical runs](docs/legacy-running.md) and the [RunPod pilot](RUNPOD.md) preserve the earlier workflows.

## License

[MIT](LICENSE)
