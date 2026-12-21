# Cumulative benchmark releases

## Cumulative v4

Use **[v4](manifest.json)** for the full survey inventory. The files below are disjoint. Together they cover the paired survey tables in this repository. Candidate studies and unverified leads have no eligible pairs of their own. The [historical results](../raw_runs/baseline/README.md) and [pilot](../pilot.csv) remain separate from these survey inputs.

| Coverage | Survey series or releases | Question groups | Place IDs | Question × place | Records |
|---|---:|---:|---:|---:|---:|
| v2.1 inherited | 25 | 275 | 180 | 2,356 | 2,689 |
| v3 additions | 10 | 36 | 142 | 1,765 | 2,164 |
| [Cumulative runnable v4](pairs.jsonl.gz) | 35 | 311 | 201 | 4,121 | 4,853 |
| [Supplement](supplement.jsonl.gz) | 7 | 26 | 856 | 3,998 | 6,361 |
| All paired data | 37 | 314 | 999 | 8,029 | 11,214 |

The supplement overlaps the runnable release on 23 question groups and 90 question–place pairs. It keeps source exclusions (2,000), additional regional tables (4,264), earlier OECD waves (70) and a second encoding of the immigration bands (27). Source exclusions take precedence over geography. The three extra groups are a contested election claim and EIB questions 9 and 13. Supplement rows retain source-specific fields and have no benchmark prompts.

### Counting and scoring

- Use `survey_id` for series or releases. The 33 benchmark source IDs split into five inflation surveys and two More in Common studies where data were pooled, and the two Ipsos 2024 extracts combine into one survey. KCL reports and DHS rounds each stay within their respective series. There are 72 distinct wave IDs.
- Count distinct `question_group` values. These are benchmark targets, and several can share one questionnaire stem. For coverage, count distinct pairs of `question_group` and `place_id`. The place is a geographic code, including survey-defined regions. US and UK demographic groups map to the parent geography. A group result never becomes a national estimate.
- Identify a record by source ID, track, wave, item ID and unit ID. Runnable rows have `benchmark_version` set to `v4`. Use `source_version` (v2.1 or v3) to match the pilot CSV’s `version` and the historical runs. `origin_version` identifies the earlier release. For model results also match the actual prompt hash, model, settings and sample. Do not append v2.1 or the historical v3 addition files again.
- Filter to `analysis_role == "main"` for 4,826 observations. The other 27 runnable records use a proxy for immigration status. The 107 statistical groups, 54 survey-measured groups and 149 keyed groups use different kinds of evidence. Review `definition_match` for numerical items and the source notes for scoring limitations.
- Numeric human results and references use `h_value` and `t_value`. Categorical results use `pct_correct` and the accepted options in `truth_set`. A recorded answer key alone does not establish factual certainty.

### Rebuild and check offline

Use a full Git clone to reproduce the historical inputs from [the frozen survey sources](../../../data/README.md). Running the published v4 tracks requires only the checked-out files.

```sh
python3 scripts/build_v4.py
python3 -m unittest tests.test_v4
python3 run.py --track v4-numeric --models gpt-oss-20b --n 1 --dry-run
python3 run.py --track v4-categorical --models gpt-oss-20b --n 1 --dry-run
```

These tracks use the archived v2.1 prompts and the [matched public-guess rerun](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v3-public-guess-v21) for the additions. The offline builder regenerates the additions and matched prompts in temporary storage and checks their contents against the archived digests. It requires neither a network connection nor a checkout of the archive branch. Add `--perspective` for the separate three-condition pilot wording. Only send prompt text to a model. Existing `v3-numeric` and `v3-categorical` commands still select the additions for reproducibility.

## Historical v2.1 and v2

Use **[v2.1](../raw_runs/cumulative/v2.1/manifest.json)** for the prior analysis. [V2](../raw_runs/cumulative/v2/manifest.json) reproduces the historical OECD scoring issue for comparison. Both contain the same prompts and model answers. They are alternative scoring versions of one dataset. Combining their rows would double count the experiments.

| Release | Inputs and prompts | Archived responses | Numeric report | Categorical report |
|---|---|---|---|---|
| v2.1 | [2,689 rows](../raw_runs/cumulative/v2.1/pairs.jsonl.gz) | [166,740 replies](../raw_runs/cumulative/v2.1/results.jsonl.gz) | [Metrics](../raw_runs/cumulative/v2.1/metrics.md) | [Corrected metrics](../raw_runs/cumulative/v2.1/metrics_categorical.md) |
| v2 | [2,689 rows](../raw_runs/cumulative/v2/pairs.jsonl.gz) | [166,740 replies](../raw_runs/cumulative/v2/results.jsonl.gz) | [Metrics](../raw_runs/cumulative/v2/metrics.md) | [Historical metrics](../raw_runs/cumulative/v2/metrics_categorical.md) |

### Counting rule

**Filter to `analysis_included == true` for 161,340 responses.** Both metric scripts do this automatically. The 5,400 preliminary v0 answers remain in each archive with the flag set to false. Every v0 question, prompt, model and sample index already occurs in v1. The earlier generation can differ. The v1 run supplies the analysis value. Distinct survey rows can share a prompt, so the build checks identities by wave, item and unit before comparing the prompt text.

| Origin | Numeric rows | Categorical rows | Archived replies | Included replies |
|---|---:|---:|---:|---:|
| v0 preliminary | 90 already in v1 | 0 | 5,400 | 0 |
| v1 | 280 | 972 | 75,120 | 75,120 |
| v2 additions | 958 | 479 | 86,220 | 86,220 |
| Cumulative | 1,238 | 1,451 | 166,740 | 161,340 |

The 53,780 analysis records per model cover four prompt types and five samples per survey row. The three models are GPT-OSS-20B, Qwen3.5-9B and Qwen3.8-27B. `benchmark_version` selects the scoring release. `origin_version` identifies the run. `dataset` stays `v2` for compatibility with the metrics code. The historical archives predate the v3 additions.

### Provenance and limitations

The builder reads the frozen [v0](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v0), [v1](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v1) and [corrected v2](https://github.com/tanya-bas/misperception-bench/tree/archive/results/v2) archives. It checks every stored prompt against the renderer and verifies that all v0 cells are covered. For historical v2 it uses the retained `truth_set_original` and OECD answer text. V2.1 normalizes the key to the stored category and recomputes the per-reply correctness flag. The corrected truth set differs on 117 OECD survey rows (7,020 response records). Raw replies and historical parse statuses are preserved.

The old parser rejected 42 bare late-letter replies across 300 option responses on 10 v2 questions with more than eight choices. The new parser handles I through L for future runs. Reparse all compared runs consistently before comparing those questions across parser versions. The reports retain original parsing for replication. The reports weight survey rows and use the repository's existing bootstrap methodology. Repeated prompts limit interpretation as independent observations.

### Rebuild historical v2 and v2.1 without inference

Run this block from a separate checkout of the [archive branch](https://github.com/tanya-bas/misperception-bench/tree/archive/results/). The source runs for these historical releases are preserved there.

```sh
python3 scripts/build_cumulative.py
for v in v2 v2.1; do
  d=results/cumulative/$v
  python3 metrics_v2.py --results "$d/results.jsonl.gz" --out "$d/metrics.md"
  python3 metrics_categorical.py --results "$d/results.jsonl.gz" --out "$d/metrics_categorical.md"
done
python3 -m unittest tests.test_cumulative
```

See [the runner guide](../../../RUNNING.md) for new runs. The original runs are on the archive branch.
