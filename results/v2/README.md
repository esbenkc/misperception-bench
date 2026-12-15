# v2 results

Three local models on the thirteen v2 sources (branch data-v2.1, harness commit 82e39ee, data as of c8322ee).
Runs: 2026-12-14 to 2026-12-15, numeric and categorical tracks, 5 samples per cell, four prompt types,
no distributions recorded, one model loaded at a time.

| model | v2-numeric cells | v2-categorical cells |
|---|---|---|
| qwen3.5-9b | 19,160 | 9,580 |
| gpt-oss-20b | 19,160 | 9,580 |
| qwen3.8-27b | 19,160 | 9,580 |

`results.jsonl.gz` is the merged file, 86,220 rows, exactly one per cell. The per-run files contained
replayed cached rows after the two pauses (battery); the merge deduplicated on the full cell identity
(model, track, source, wave, item, unit, estimator, target, prompt type, variant, sample), not on the
prompt hash, because distinct cells can share a prompt (one Annenberg item across waves; a KCL group row
and its national row).

Outputs: `metrics.md` (numeric, `metrics_v2.py`), `metrics_categorical.md` (`metrics_categorical.py`),
`pairs_<source>.md` (per-source tables, `scripts/pairs_table_v2.py`), `run_chain.log` (timestamps; the
long gaps on 2026-11-25/26 and 2026-12-14/15 are the machine sleeping or throttled on battery, not model
speed). Latencies on mains power: about 0.11 s per call for the 9B, 0.4-0.45 s for the other two.

Replaces the 2026-12-08 checkpoint (partial per-model files), which is superseded by the merged file.
