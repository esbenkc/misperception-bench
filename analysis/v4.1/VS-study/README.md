# VS: Study: some surveys are hard beyond their type

**Claim.** The survey itself (its wording, year, topic) changes the error, beyond model, prompt, type and country.

**How we test.** Drop-one ΔR² for study; per-study mean residual from the model without study.

**Caveat.** A study effect can hide answer format or year; there is no year column yet. 95% cluster bootstrap over questions; the same draws for every model, so shared questions are in the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
