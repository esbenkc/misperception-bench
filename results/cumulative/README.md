# Cumulative benchmark releases

Use **[v2.1](v2.1/manifest.json)** for analysis. [V2](v2/manifest.json) reproduces the historical OECD scoring issue for comparison. Both contain the same prompts and model answers. They are alternative scoring versions of one dataset. Combining their rows would double count the experiments.

| Release | Inputs and prompts | Archived responses | Numeric report | Categorical report |
|---|---|---|---|---|
| v2.1 | [2,689 rows](v2.1/pairs.jsonl.gz) | [166,740 replies](v2.1/results.jsonl.gz) | [Metrics](v2.1/metrics.md) | [Corrected metrics](v2.1/metrics_categorical.md) |
| v2 | [2,689 rows](v2/pairs.jsonl.gz) | [166,740 replies](v2/results.jsonl.gz) | [Metrics](v2/metrics.md) | [Historical metrics](v2/metrics_categorical.md) |

## Counting rule

**Filter to `analysis_included == true` for 161,340 responses.** Both metric scripts do this automatically. The 5,400 preliminary v0 answers remain in each archive with the flag set to false. Every v0 question, prompt, model and sample index already occurs in v1. The earlier generation can differ. The v1 run supplies the analysis value. Distinct survey rows can share a prompt, so the build checks identities by wave, item and unit before comparing the prompt text.

| Origin | Numeric rows | Categorical rows | Archived replies | Included replies |
|---|---:|---:|---:|---:|
| v0 preliminary | 90 already in v1 | 0 | 5,400 | 0 |
| v1 | 280 | 972 | 75,120 | 75,120 |
| v2 additions | 958 | 479 | 86,220 | 86,220 |
| Cumulative | 1,238 | 1,451 | 166,740 | 161,340 |

The 53,780 analysis records per model cover four prompt types and five samples per survey row. The three models are GPT-OSS-20B, Qwen3.5-9B and Qwen3.8-27B. `benchmark_version` selects the scoring release. `origin_version` identifies the run. `dataset` stays `v2` for compatibility with the metrics code. V3 is excluded.

## Provenance and limitations

The builder reads the frozen [v0](../v0/), [v1](../v1/) and [corrected v2](../v2/) archives. It checks every stored prompt against the renderer and verifies that all v0 cells are covered. For historical v2 it uses the retained `truth_set_original` and OECD answer text. V2.1 normalizes the key to the stored category and recomputes the per-reply correctness flag. The corrected truth set differs on 117 OECD survey rows (7,020 response records). Raw replies and historical parse statuses are preserved.

The old parser rejected 42 bare late-letter replies across 300 option responses on 10 v2 questions with more than eight choices. The new parser handles I through L for future runs. Reparse all compared runs consistently before comparing those questions across parser versions. The reports retain original parsing for replication. The reports weight survey rows and use the repository's existing bootstrap methodology. Repeated prompts limit interpretation as independent observations.

## Rebuild without inference

```sh
python3 scripts/build_cumulative.py
for v in v2 v2.1; do
  d=results/cumulative/$v
  python3 metrics_v2.py --results "$d/results.jsonl.gz" --out "$d/metrics.md"
  python3 metrics_categorical.py --results "$d/results.jsonl.gz" --out "$d/metrics_categorical.md"
done
python3 -m unittest test_cumulative
```

See [the runner guide](../../RUNNING.md) for new runs. The original archives remain in place.
