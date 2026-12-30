# VS: Some surveys are hard beyond their type

**Claim.** The survey itself (its wording, year, topic) changes the error, beyond model, prompt, type and country.

**How we test.** For each study, drop-one ΔR² is computed. The per-study mean residual from the model without study is also reported.

**Caveat.** A study's effect may hide its answer format or year. There is no year column yet. 95% cluster bootstrap over questions; the same bootstrap draws for every model, so the questions models share are inside the interval.

**Data and code.** `result.json` holds the numbers behind this card (sliced from `../code/out/data.json`). Rebuild with `python3 analysis/v4.1/code/build.py` from the repo root.

_Numbers: `result.json`, sliced from `../code/out/data.json` as built on 2026-12-29 (v4.1 prompts and scores as in `results/v4.1`, approved rerun included, 12 models, repeat 1; H1 pools repeats). The current verdict and its numbers are in `../acl-draft/ranking.md`._
